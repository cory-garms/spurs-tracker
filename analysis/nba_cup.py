"""Cup-only results and player production, independent of season analytics."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

import config
from analysis.performers import game_performers, game_score
from data.nba_cup import cup_schedule, stage
from data.schedule import LOCAL_TZ


def _game(row: dict, team: str) -> dict:
    home = row["home_abbr"] == team
    involved = team in (row["home_abbr"], row["away_abbr"])
    hs, away_score = int(row["home_score"]), int(row["away_score"])
    final = int(row["status"]) == 3 and min(hs, away_score) > 0 and hs != away_score
    tip = pd.Timestamp(row["tipoff_utc"]).tz_convert(LOCAL_TZ)
    us, them = (hs, away_score) if home else (away_score, hs)
    winner = (row["home_abbr"] if hs > away_score else row["away_abbr"]) if final else None
    return {
        "game_id": row["game_id"], "stage": stage(row),
        "stage_label": row.get("game_sublabel") or "Championship",
        "home": row["home_abbr"], "away": row["away_abbr"],
        "home_score": hs if final else None, "away_score": away_score if final else None,
        "status": "Final" if final else ("In progress" if row["status"] == 2 else
                                             "Result pending" if row["status"] == 3 else "Scheduled"),
        "winner": winner, "opponent": (row["away_abbr"] if home else row["home_abbr"]) if involved else None,
        "result": ("W" if winner == team else "L") if final and involved else None,
        "pts": us if final and involved else None, "opp_pts": them if final and involved else None,
        "is_neutral": bool(row.get("is_neutral", False)),
        "is_home": home, "counts_toward_season": not str(row["game_id"]).startswith("006"),
        "tipoff_utc": str(row["tipoff_utc"]), "tipoff_local": tip.isoformat(),
        "date": f"{tip:%b} {tip.day}", "date_iso": tip.strftime("%Y-%m-%d"),
        "when": f"{tip:%A}, {tip:%b} {tip.day} · {tip:%-I:%M %p} CT",
        "arena": row.get("arena", ""), "city": row.get("city", ""), "tv": row.get("tv", ""),
        "source_url": f'https://www.nba.com/game/{row["game_id"]}',
    }


def build_cup_data(schedule: pd.DataFrame, player_logs: pd.DataFrame, season: int,
                   team: str = "SAS", final_logs: pd.DataFrame | None = None,
                   checked_at: str | None = None, now: datetime | None = None) -> dict:
    """Use verified schedule finals; include only complete, reconciled player boxscores."""
    team = team.upper()
    cup = cup_schedule(schedule, season)
    all_games = [_game(row, team) for row in cup.to_dict("records")]
    route = [g for g in all_games if team in (g["home"], g["away"])]
    finals = [g for g in route if g["status"] == "Final"]
    championship = next((g for g in all_games if g["stage"] == "championship"), None)
    regular_ids = {g["game_id"] for g in finals if g["counts_toward_season"]}
    final_ids = {g["game_id"] for g in finals if not g["counts_toward_season"]}
    fragments = []
    if not player_logs.empty:
        fragments.append(player_logs[player_logs.game_id.isin(regular_ids)].copy())
    if final_logs is not None and not final_logs.empty:
        fragments.append(final_logs[final_logs.game_id.isin(final_ids)].copy())
    played = pd.concat(fragments, ignore_index=True) if fragments else pd.DataFrame()
    if not played.empty:
        played = played[played["min"] > 0].drop_duplicates(["game_id", "player_id"], keep="last").copy()
    complete_ids = set()
    for game in finals:
        box = played[played.game_id == game["game_id"]] if not played.empty else played
        required = ["pts", "reb", "ast", "stl", "blk", "fgm", "fga", "ftm", "fta", "tov", "pf"]
        if not box.empty and box[required].notna().all().all() and int(box.pts.sum()) == game["pts"]:
            complete_ids.add(game["game_id"])
    if not played.empty:
        played = played[played.game_id.isin(complete_ids)].copy()
    leaders = []
    if not played.empty:
        played["game_score"] = game_score(played)
        aggregated = played.groupby(["player_id", "player_name"]).agg(
            games=("game_id", "nunique"), minutes=("min", "mean"), pts=("pts", "mean"),
            reb=("reb", "mean"), ast=("ast", "mean"), stl=("stl", "mean"), blk=("blk", "mean"),
            game_score=("game_score", "mean"),
        ).round(1).reset_index().sort_values(
            ["game_score", "minutes", "player_name"], ascending=[False, False, True])
        leaders = aggregated.to_dict("records")
    minimum = min(3, len(complete_ids))
    eligible = [r for r in leaders if r["games"] >= minimum]
    stat_leaders = {}
    for stat in ("pts", "reb", "ast", "blk"):
        if eligible:
            stat_leaders[stat] = sorted(eligible, key=lambda r: (-r[stat], -r["games"], r["player_name"]))[0]
    for game in route:
        game["honors"] = game_performers(played, game["game_id"]) if game["game_id"] in complete_ids else {}
    def record(games: list[dict]) -> dict:
        done = [g for g in games if g["status"] == "Final"]
        wins = sum(g["result"] == "W" for g in done)
        return {"wins": wins, "losses": len(done) - wins, "games": len(done),
                "record": f"{wins}-{len(done) - wins}"}
    current_time = now or datetime.now(timezone.utc)
    stale = True
    if checked_at:
        stamp = pd.Timestamp(checked_at)
        if stamp.tzinfo is not None:
            stale = (pd.Timestamp(current_time) - stamp).total_seconds() > 36 * 3600
    return {
        "team": team, "season": config.season_str(season), "cup_year": season,
        "checked_at": checked_at, "is_stale": stale,
        "record": record(route), "group_record": record([g for g in route if g["stage"] == "group"]),
        "knockout_record": record([g for g in route if g["stage"] != "group"]),
        "point_diff": sum(g["pts"] - g["opp_pts"] for g in finals),
        "points_per_game": round(sum(g["pts"] for g in finals) / len(finals), 1) if finals else None,
        "opp_points_per_game": round(sum(g["opp_pts"] for g in finals) / len(finals), 1) if finals else None,
        "route": route, "championship": championship,
        "bracket": {round_: [g for g in all_games if g["stage"] == round_]
                    for round_ in ("quarterfinal", "semifinal", "championship")},
        "players": leaders, "stat_leaders": stat_leaders, "leader_min_games": minimum,
        "boxscore_games": len(complete_ids), "missing_boxscores": [g["game_id"] for g in finals
                                                                        if g["game_id"] not in complete_ids],
        "includes_championship_stats": bool(final_ids & complete_ids),
    }
