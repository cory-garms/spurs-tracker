"""NBA Cup schedule selection and isolated championship boxscore caches."""

from __future__ import annotations

import json
import logging

import pandas as pd

import config
from client.nba_client import NBAClient
from data.fetcher import _parse_minutes
from data.schema import GAMES_SCHEMA, PLAYER_GAME_LOG_SCHEMA, enforce_schema
from data.schedule import LOCAL_TZ

log = logging.getLogger(__name__)


def cup_schedule(schedule: pd.DataFrame, season: int) -> pd.DataFrame:
    """Select this season's tournament by official event metadata, never by date."""
    if schedule.empty:
        return schedule.copy()
    ids = schedule["game_id"].astype(str)
    year = f"{season % 100:02d}"
    labels = schedule.get("game_label", pd.Series("", index=schedule.index)).fillna("")
    subtypes = schedule.get("game_subtype", pd.Series("", index=schedule.index)).fillna("")
    mask = ids.str.startswith((f"002{year}", f"006{year}")) & (
        labels.str.contains("NBA Cup", case=False) | subtypes.str.startswith("in-season")
        | ids.str.startswith(f"006{year}")
    )
    return schedule.loc[mask].drop_duplicates("game_id", keep="last").sort_values("tipoff_utc").copy()


def stage(row: dict) -> str:
    if str(row["game_id"]).startswith("006"):
        return "championship"
    label = str(row.get("game_sublabel", "")).lower()
    for key in ("quarterfinal", "semifinal", "group"):
        if key in label:
            return key
    return "group" if row.get("game_subtype") == "in-season" else "knockout"


def schedule_checked_at(season: int) -> str | None:
    path = config.CACHE_DIR / f"league_schedule_{season}_meta.json"
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("checked_at")
    except (OSError, ValueError):
        return None


def _paths(team: str, season: int):
    tid = config.TEAMS[team.upper()]["id"]
    return (config.CACHE_DIR / f"cup_final_games_{tid}_{season}.parquet",
            config.CACHE_DIR / f"cup_final_player_game_log_{tid}_{season}.parquet")


def validate_final_tables(games: pd.DataFrame, players: pd.DataFrame) -> None:
    """Reject partial or non-championship data before writing or using a snapshot."""
    if len(games) != 1 or players.empty:
        raise ValueError("Championship snapshot needs one final and a complete player boxscore")
    game = games.iloc[0]
    if not str(game.game_id).startswith("006") or game.status != "Final":
        raise ValueError("Championship cache contains a non-final or regular-season game")
    if game.pts <= 0 or game.opp_pts <= 0 or game.pts == game.opp_pts:
        raise ValueError("Championship scores are not final")
    if set(players.game_id) != {game.game_id} or players.duplicated(["game_id", "player_id"]).any():
        raise ValueError("Championship player keys do not match the final")
    required = ["player_id", "player_name", "min", "pts", "reb", "ast", "blk", "stl",
                "fgm", "fga", "ftm", "fta", "tov", "pf"]
    if players[required].isna().any().any() or (players["min"] <= 0).any():
        raise ValueError("Championship player statistics are incomplete")
    if int(players.pts.sum()) != int(game.pts):
        raise ValueError("Championship player points do not reconcile")


def load_final_boxscore(team: str, season: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    paths = _paths(team, season)
    if not all(path.exists() for path in paths):
        return pd.DataFrame(), pd.DataFrame()
    try:
        games, players = (pd.read_parquet(path) for path in paths)
        validate_final_tables(games, players)
        if str(games.iloc[0].game_id)[3:5] != f"{season % 100:02d}":
            raise ValueError("Championship cache belongs to another season")
        return games, players
    except (OSError, ValueError, KeyError, TypeError) as exc:
        log.warning("Ignoring invalid Cup final snapshot: %s", exc)
        return pd.DataFrame(), pd.DataFrame()


def refresh_final_boxscore(schedule: pd.DataFrame, team: str, season: int,
                           client: NBAClient | None = None) -> bool:
    """Fetch only a completed championship. Failed retries preserve the last valid cache."""
    team = team.upper()
    cup = cup_schedule(schedule, season)
    if cup.empty:
        return False
    finals = cup[cup.game_id.str.startswith("006") & (cup.status == 3)
                 & ((cup.home_abbr == team) | (cup.away_abbr == team))]
    if finals.empty:
        return False
    match = finals.iloc[-1]
    tid = config.TEAMS[team]["id"]
    home = match.home_abbr == team
    opp = match.away_abbr if home else match.home_abbr
    our_score, their_score = ((match.home_score, match.away_score) if home else
                             (match.away_score, match.home_score))
    try:
        if min(our_score, their_score) <= 0 or our_score == their_score:
            raise ValueError("Schedule final score is incomplete")
        client = client or NBAClient()
        traditional, teams = client.get_boxscore_traditional(match.game_id)
        expected = {tid: int(our_score), config.TEAMS[opp]["id"]: int(their_score)}
        if teams.empty or teams.team_id.duplicated().any() or dict(zip(teams.team_id, teams.pts)) != expected:
            raise ValueError("Traditional boxscore does not match the official final score")
        ours = traditional[traditional.team_id == tid].copy()
        ours["min"] = ours["min"].map(_parse_minutes)
        ours = ours[ours["min"] > 0].copy()
        if ours.empty or int(ours.pts.sum()) != our_score or ours.player_id.duplicated().any():
            raise ValueError("Traditional player boxscore is incomplete")
        advanced_players, advanced_teams = pd.DataFrame(), pd.DataFrame()
        try:
            advanced_players, advanced_teams = client.get_boxscore_advanced(match.game_id)
        except Exception as exc:
            log.warning("Cup final advanced stats unavailable: %s", exc)
        game_date = pd.Timestamp(match.tipoff_utc).tz_convert(LOCAL_TZ).strftime("%Y-%m-%d")
        players = ours.rename(columns={"to": "tov"}).copy()
        players["game_id"], players["game_date"], players["season"] = match.game_id, game_date, config.season_str(season)
        denominator = 2 * (players.fga + .44 * players.fta)
        players["ts_pct"] = players.pts.div(denominator.where(denominator > 0)).fillna(0.)
        players["usg_pct"] = float("nan")
        if not advanced_players.empty:
            advanced = advanced_players[advanced_players.team_id == tid].drop_duplicates("player_id").set_index("player_id")
            players["usg_pct"] = players.player_id.map(advanced.usg_pct)
        players = enforce_schema(players, PLAYER_GAME_LOG_SCHEMA)
        ratings = {}
        if not advanced_teams.empty:
            advanced = advanced_teams[advanced_teams.team_id == tid]
            if not advanced.empty and advanced.iloc[0].get("pace", 0) > 0:
                ratings = advanced.iloc[0].to_dict()
        games = enforce_schema(pd.DataFrame([{
            "game_id": match.game_id, "game_date": game_date, "season": config.season_str(season),
            "home_away": "N" if match.get("is_neutral", False) else ("H" if home else "A"),
            "opponent_id": config.TEAMS[opp]["id"], "opponent_abbr": opp,
            "result": "W" if our_score > their_score else "L", "pts": our_score,
            "opp_pts": their_score, "margin": our_score - their_score, "status": "Final",
            "pace": ratings.get("pace"), "ortg": ratings.get("off_rating"),
            "drtg": ratings.get("def_rating"), "nrtg": ratings.get("net_rating"),
        }]), GAMES_SCHEMA)
        validate_final_tables(games, players)
        staged_paths = []
        for frame, path in zip((games, players), _paths(team, season)):
            path.parent.mkdir(parents=True, exist_ok=True)
            staged = path.with_suffix(".parquet.tmp")
            frame.to_parquet(staged, index=False)
            staged_paths.append((staged, path))
        for staged, path in staged_paths:
            staged.replace(path)
        return True
    except Exception as exc:
        log.warning("Cup final boxscore not ready; keeping existing snapshot: %s", exc)
        return False
