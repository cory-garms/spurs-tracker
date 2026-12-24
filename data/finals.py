"""Postgame ingestion. The NBA live feed has periods before Stats has ratings."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd

import config
from client.nba_client import NBAClient
from data.fetcher import Fetcher, _parse_minutes
from data.schedule import LOCAL_TZ
from data.schema import GAMES_SCHEMA, PLAYER_GAME_LOG_SCHEMA, enforce_schema

log = logging.getLogger(__name__)
RATINGS = {"pace": "pace", "ortg": "off_rating", "drtg": "def_rating", "nrtg": "net_rating"}
FIELDS = {
    "pts": "points", "reb": "reboundsTotal", "oreb": "reboundsOffensive",
    "dreb": "reboundsDefensive", "ast": "assists", "stl": "steals", "blk": "blocks",
    "tov": "turnovers", "pf": "foulsPersonal", "fgm": "fieldGoalsMade",
    "fga": "fieldGoalsAttempted", "fg3m": "threePointersMade",
    "fg3a": "threePointersAttempted", "ftm": "freeThrowsMade",
    "fta": "freeThrowsAttempted", "plus_minus": "plusMinusPoints",
}


def details_path(season: int) -> Path:
    return config.CACHE_DIR / f"finals_{config.TEAM_ABBR}_{season}.json"


def load_details(season: int) -> dict:
    path = details_path(season)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def team_finals(schedule: pd.DataFrame, team: str, season: int) -> pd.DataFrame:
    return schedule.loc[
        schedule.game_id.str.startswith(f"002{season % 100:02}") & (schedule.status == 3)
        & ((schedule.home_abbr == team) | (schedule.away_abbr == team))
    ].sort_values("tipoff_utc")


def _live_players(side: dict) -> list[dict]:
    players = []
    for p in side["players"]:
        if str(p["played"]) != "1":
            continue
        stats = p["statistics"]
        row = {k: int(stats[v]) for k, v in FIELDS.items()}
        players.append(dict(row, player_id=int(p["personId"]), player_name=p["name"],
                            min=round(pd.Timedelta(stats["minutes"]).total_seconds() / 60, 2)))
    return players


def verify_players(players: pd.DataFrame, points: int, periods: int) -> None:
    required = [*FIELDS, "player_name", "player_id", "min"]
    if len(players) < 5 or players[required].isna().any().any() or players.player_id.duplicated().any():
        raise ValueError("Missing or duplicate players")
    if (players.pts.sum() != points or (players.pts != 2 * players.fgm + players.fg3m + players.ftm).any()
            or (players.reb != players.oreb + players.dreb).any()
            or abs(players["min"].sum() - (240 + 25 * (periods - 4))) > .25):
        raise ValueError("Player points, rebounds or minutes do not reconcile")


def parse_final(match, game: dict, team: str) -> tuple[dict, pd.DataFrame]:
    if (match.status != 3 or game["gameStatus"] != 3 or game["gameId"] != match.game_id
            or match.home_score == match.away_score or min(match.home_score, match.away_score) <= 0):
        raise ValueError(f"Unconfirmed final {match.game_id}")
    periods = int(game["period"])
    if periods < 4:
        raise ValueError("Game ended before regulation")
    details = {"periods": {}}
    for key, abbr, score in (("homeTeam", match.home_abbr, match.home_score),
                             ("awayTeam", match.away_abbr, match.away_score)):
        side = game[key]
        if side["teamTricode"] != abbr or side["score"] != score:
            raise ValueError("Schedule and NBA live score disagree")
        lines = [q["score"] for q in side["periods"]]
        if sum(lines) != score or [q["period"] for q in side["periods"]] != list(range(1, periods + 1)):
            raise ValueError("Period totals do not match the final")
        details["periods"][abbr] = lines
        rows = _live_players(side)
        verify_players(pd.DataFrame(rows), score, periods)
        if abbr == team:
            ours = pd.DataFrame(rows)
        else:
            details["opponent"] = rows
    return details, ours


def _box(client, match, details, ours, team, season):
    home = match.home_abbr == team
    opp = match.away_abbr if home else match.home_abbr
    tid, oid = config.TEAMS[team]["id"], config.TEAMS[opp]["id"]
    gid = match.game_id
    pts, against = (match.home_score, match.away_score) if home else (match.away_score, match.home_score)
    periods = len(details["periods"][team])
    # Prefer official corrections. A verified live final is sufficient when Stats lags.
    try:
        trad, teams = client.get_boxscore_traditional(gid)
        if teams.set_index("team_id").pts.to_dict() != {tid: pts, oid: against}:
            raise ValueError("Traditional scores pending")
        trad = trad.rename(columns={"to": "tov"}).copy()
        trad["min"] = trad["min"].map(_parse_minutes)
        trad = trad[trad["min"] > 0]
        corrected = trad[trad.team_id == tid].copy()
        other = trad[trad.team_id == oid]
        verify_players(corrected, pts, periods)
        verify_players(other, against, periods)
        ours = corrected
        details["opponent"] = other[["player_id", "player_name", "min", *FIELDS]].to_dict("records")
    except (ValueError, TypeError, KeyError, AttributeError, OSError) as e:
        log.warning("%s using verified live final: %s", gid, e)
    date = pd.Timestamp(match.tipoff_utc).tz_convert(LOCAL_TZ).date().isoformat()
    game = dict(game_id=gid, game_date=date, season=config.season_str(season),
                home_away="H" if home else "A", opponent_id=oid, opponent_abbr=opp,
                result="W" if pts > against else "L", pts=pts, opp_pts=against,
                margin=pts-against, status="Final")
    ours = ours.copy()
    ours["game_id"], ours["game_date"], ours["season"] = gid, date, game["season"]
    for col, made, att in (("fg", "fgm", "fga"), ("fg3", "fg3m", "fg3a"), ("ft", "ftm", "fta")):
        ours[col + "_pct"] = ours[made].div(ours[att].where(ours[att] > 0)).fillna(0).round(3)
    denom = 2 * (ours.fga + .44 * ours.fta)
    ours["ts_pct"] = ours.pts.div(denom.where(denom > 0)).fillna(0).round(3)
    ours["usg_pct"] = float("nan")
    try:
        adv, teams = client.get_boxscore_advanced(gid, periods=periods)
        ratings = teams.set_index("team_id").loc[tid]
        usage = ours.player_id.map(adv[adv.team_id == tid].set_index("player_id").usg_pct)
        if "ts_pct" in adv:
            reported = ours.player_id.map(adv[adv.team_id == tid].set_index("player_id").ts_pct)
            if (reported.sub(ours.ts_pct).abs() > .001).any():
                raise ValueError("Advanced shooting data conflicts with the box score")
        if (set(teams.team_id) != {tid, oid} or ratings[list(RATINGS.values())].isna().any()
                or min(ratings.pace, ratings.off_rating, ratings.def_rating) <= 0
                or not usage.between(0, 1).all() or usage.sum() == 0):
            raise ValueError("Incomplete advanced stats")
        game.update({k: ratings[v] for k, v in RATINGS.items()})
        ours["usg_pct"] = usage
    except (ValueError, TypeError, KeyError, AttributeError, OSError) as e:
        log.warning("%s advanced data pending: %s", gid, e)
    return game, ours


def audit(schedule, games, players, details, team, season):
    finals = team_finals(schedule, team, season)
    ids = set(finals.game_id)
    if (not ids or finals.game_id.duplicated().any() or games.game_id.duplicated().any()
            or ids != set(games.game_id) or ids != set(players.game_id) or ids != set(details)):
        raise ValueError("Missing, extra or duplicate regular-season finals")
    indexed = games.set_index("game_id")
    for m in finals.itertuples():
        gid = m.game_id
        g, box = indexed.loc[gid], details[gid]
        home = m.home_abbr == team
        opp = m.away_abbr if home else m.home_abbr
        pts, against = (m.home_score, m.away_score) if home else (m.away_score, m.home_score)
        if (g.pts != pts or g.opp_pts != against or g.opponent_abbr != opp or g.margin != pts-against
                or pts == against or g.result != ("W" if pts > against else "L") or g.status != "Final"
                or g.home_away != ("H" if home else "A") or g.game_date != pd.Timestamp(m.tipoff_utc).tz_convert(LOCAL_TZ).date().isoformat()):
            raise ValueError(f"Game log disagrees with schedule for {gid}")
        periods = box["periods"]
        n = len(periods[team])
        if n < 4 or n != len(periods[opp]) or sum(periods[team]) != pts or sum(periods[opp]) != against:
            raise ValueError(f"Bad quarter totals for {gid}")
        ours = players[players.game_id == gid]
        theirs = pd.DataFrame(box["opponent"])
        verify_players(ours, pts, n)
        verify_players(theirs, against, n)
        if ours.plus_minus.sum() != 5 * (pts-against) or theirs.plus_minus.sum() != 5 * (against-pts):
            raise ValueError(f"Player plus/minus disagrees with score for {gid}")


def refresh_finals(schedule, season, client: NBAClient, reconcile=False):
    """Assemble all changes in memory. Only write after the full season reconciles."""
    team = config.TEAM_ABBR
    f = Fetcher(config.TEAMS[team]["id"], season, client=client)
    games, players = f.load("games"), f.load("player_game_log")
    details = load_details(season)
    finals = team_finals(schedule, team, season)
    recent = set(finals.game_id.tail(2)) if reconcile else set()
    for m in finals.itertuples():
        gid = m.game_id
        old = games[games.game_id == gid]
        complete = not old.empty and old[list(RATINGS)].notna().all().all()
        if complete and gid in details and gid not in recent:
            continue
        box, ours = parse_final(m, client.get_live_boxscore(gid), team)
        if not complete or gid in recent:
            row, logs = _box(client, m, box, ours, team, season)
            if complete and "nrtg" not in row:
                log.warning("Retaining complete ratings for %s", gid)
                continue
            current = enforce_schema(pd.DataFrame([row]), GAMES_SCHEMA)
            logs = enforce_schema(logs, PLAYER_GAME_LOG_SCHEMA)
            games = pd.concat([games[games.game_id != gid], current], ignore_index=True)
            players = pd.concat([players[players.game_id != gid], logs], ignore_index=True)
        details[gid] = box
    games = enforce_schema(games.sort_values("game_date", kind="stable").reset_index(drop=True), GAMES_SCHEMA)
    players = enforce_schema(players.sort_values("game_date", kind="stable").reset_index(drop=True), PLAYER_GAME_LOG_SCHEMA)
    audit(schedule, games, players, details, team, season)
    for name, df in (("games", games), ("player_game_log", players)):
        if not df.equals(f.load(name)):
            df.to_parquet(f._cache(name), index=False)
    details_path(season).write_text(json.dumps(details, ensure_ascii=False, allow_nan=False, separators=(",", ":")), encoding="utf-8")
    return games, players
