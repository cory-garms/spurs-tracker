"""GitHub Pages postgame checks. The frequent time gate needs only the standard library."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import os

import config

SEASON, TEAM = config.SEASON, config.TEAM_ABBR
WATCH = config.CACHE_DIR / f"tips_{TEAM}_{SEASON}.json"


def due(tips, now):
    """Allow for matinees, DST, overtime and slow box scores."""
    return any(100 <= (now - datetime.fromisoformat(t.replace("Z", "+00:00"))).total_seconds() / 60 <= 360
               for t in tips)


def watch_list(schedule, games):
    pending = games.loc[games.nrtg.isna(), "game_id"]
    ours = (schedule.home_abbr == TEAM) | (schedule.away_abbr == TEAM)
    watch = schedule[ours & ((schedule.status != 3) | schedule.game_id.isin(pending))]
    return list(watch.tipoff_utc)


def refresh(poll=False):
    from client.nba_client import NBAClient
    from data.finals import refresh_finals, team_finals
    from data.fetcher import Fetcher
    from data.league import refresh_records, fetch_team_players
    from data.nba_cup import refresh_final_boxscore, load_final_boxscore
    from data.roster import fetch_roster
    from data.schedule import fetch_schedule, next_game, now_utc

    client = NBAClient(timeout=6)
    team_id = config.TEAMS[TEAM]["id"]
    schedule = fetch_schedule(SEASON, force_refresh=True, strict=True)
    before = Fetcher(team_id, SEASON).load("games")
    if poll and set(team_finals(schedule, TEAM, SEASON).game_id) == set(before.game_id) and not before.nrtg.isna().any():
        return False
    games, _ = refresh_finals(schedule, SEASON, client, reconcile=not poll)
    # A poll with no new result or ratings should leave production untouched.
    if poll and games.equals(before):
        return False

    refresh_records(schedule, SEASON, client)
    if load_final_boxscore(TEAM, SEASON)[0].empty:
        refresh_final_boxscore(schedule, TEAM, SEASON, client)
    nxt = next_game(schedule, TEAM, now_utc())
    if nxt:
        try:
            fetch_team_players(config.TEAMS[nxt["opponent"]]["id"], SEASON, client, force_refresh=True)
        except (KeyError, ValueError, OSError) as exc:
            logging.warning("Opponent stats pending: %s", exc)
    if not poll:
        try:
            fetch_roster(team_id, SEASON, client, force_refresh=True)
        except (KeyError, ValueError, OSError) as exc:
            logging.warning("Keeping previous roster: %s", exc)
    return True


def verify():
    from data.fetcher import Fetcher
    from data.finals import audit, load_details
    from data.schedule import load_schedule
    from analysis.standings import season_record
    from viz import theme

    f = Fetcher(config.TEAMS[TEAM]["id"], SEASON)
    schedule, games = load_schedule(SEASON), f.load("games")
    audit(schedule, games, f.load("player_game_log"), load_details(SEASON), TEAM, SEASON)
    root = config.OUTPUT_DIR
    summary = json.loads((root / "data/summary.json").read_text())
    if summary["record"] != season_record(games) or not summary["standing"]:
        raise ValueError("Published record or standings out of sync")
    for file in ["index.html", *(page for page, _ in theme.PAGES.values())]:
        if not (root / file).stat().st_size:
            raise ValueError(f"Empty page {file}")
    WATCH.write_text(json.dumps(watch_list(schedule, games), indent=2) + "\n")
    print(f"Verified {len(games)} regular-season finals and published record.")


def output(name, value):
    result = f"{name}={str(value).lower()}"
    print(result)
    if "GITHUB_OUTPUT" in os.environ:
        with Path(os.environ["GITHUB_OUTPUT"]).open("a") as stream:
            print(result, file=stream)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "poll", "refresh", "verify"))
    mode = parser.parse_args().mode
    if mode == "check":
        output("due", due(json.loads(WATCH.read_text()), datetime.now(timezone.utc)))
    elif mode == "verify":
        verify()
    else:
        output("build", refresh(poll=mode == "poll"))
