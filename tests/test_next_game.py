"""Tests for the Next Game preview: schedule lookups, tale of the tape and projection."""

from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace

import pandas as pd
import pytest

from analysis.matchup_preview import players_to_watch, projection, tale_of_the_tape
from data.schedule import head_to_head, next_game, recent_results
from data import schedule as schedule_module


def _sched_row(gid, tip, status, home, away, hs=0, as_=0):
    return {"game_id": gid, "tipoff_utc": tip, "status": status, "home_abbr": home, "away_abbr": away,
            "home_score": hs, "away_score": as_, "arena": "Frost Bank Center", "city": "San Antonio", "tv": "TV"}


@pytest.fixture
def schedule():
    return pd.DataFrame([
        _sched_row("1", "2026-10-21T01:30:00Z", 3, "SAS", "OKC", 104, 116),
        _sched_row("2", "2026-10-25T00:00:00Z", 3, "DAL", "SAS", 106, 122),
        _sched_row("3", "2026-10-26T00:00:00Z", 3, "SAC", "SAS", 100, 110),
        _sched_row("4", "2026-10-28T00:00:00Z", 1, "SAS", "SAC"),
        _sched_row("5", "2026-10-29T01:00:00Z", 1, "UTA", "SAS"),
    ])


def test_next_game_is_first_unfinished(schedule):
    g = next_game(schedule, "SAS", datetime(2026, 10, 26, 12, tzinfo=timezone.utc))
    assert g["opponent"] == "SAC" and g["is_home"] is True
    assert g["when"] == "Tuesday, Oct 27 · 7:00 PM CT"  # 00:00 UTC -> 7 PM Central


def test_recent_results_from_team_perspective(schedule):
    res = recent_results(schedule, "SAS")
    assert [r["result"] for r in res] == ["W", "W", "L"]           # most recent first
    assert res[1] == {"result": "W", "score": "122-106", "opponent": "DAL", "venue": "@", "date": "Oct 24"}


def test_head_to_head_only_completed_meetings(schedule):
    h2h = head_to_head(schedule, "SAS", "SAC")
    assert len(h2h) == 1 and h2h[0]["score"] == "110-100"


@pytest.fixture
def standings():
    return pd.DataFrame([
        {"team_abbr": "SAS", "wins": 8, "losses": 2, "nrtg": 6.0, "ortg": 116.0, "drtg": 110.0, "pace": 100.0},
        {"team_abbr": "SAC", "wins": 2, "losses": 8, "nrtg": -6.0, "ortg": 108.0, "drtg": 114.0, "pace": 100.0},
        {"team_abbr": "OKC", "wins": 9, "losses": 1, "nrtg": 12.0, "ortg": 118.0, "drtg": 106.0, "pace": 100.0},
    ])


def test_tale_of_the_tape_edges_respect_direction(standings):
    rows = {r["label"]: r for r in tale_of_the_tape(standings, "SAS", "SAC")}
    assert rows["Offensive rating"]["edge"] == "SAS"
    assert rows["Defensive rating"]["edge"] == "SAS"      # lower is better
    assert rows["Defensive rating"]["team_rank"] == 2      # OKC's 106 is best
    assert rows["Pace"]["edge"] is None                    # style, not quality


def test_projection_shrinks_early_ratings_and_adds_home_court(standings):
    home = projection(standings, "SAS", "SAC", is_home=True)
    away = projection(standings, "SAS", "SAC", is_home=False)
    # 10 games each: nets shrink by half (+3 vs -3) -> 6 pts at pace 100, +/- 2 home court
    assert home["margin"] == pytest.approx(8.0)
    assert away["margin"] == pytest.approx(4.0)
    assert 0.5 < away["win_prob"] < home["win_prob"] < 1


def test_neutral_projection_has_no_designated_home_advantage(standings):
    home = projection(standings, "SAS", "SAC", is_home=True, is_neutral=True)
    away = projection(standings, "SAS", "SAC", is_home=False, is_neutral=True)
    assert home == away
    assert home["margin"] == pytest.approx(6.0)


def test_schedule_includes_cup_final_and_preserves_its_venue(tmp_path, monkeypatch):
    def game(gid, tip, home, away, status=1, neutral=False):
        return {"gameId": gid, "gameDateTimeUTC": tip, "gameStatus": status,
                "homeTeam": {"teamTricode": home}, "awayTeam": {"teamTricode": away},
                "arenaName": "Hinkle Fieldhouse", "arenaCity": "Indianapolis",
                "isNeutral": neutral, "gameLabel": "Emirates NBA Cup",
                "gameSubLabel": "Championship" if neutral else "West Semifinal"}
    games = [
        game("0012600001", "2026-10-01T01:00:00Z", "SAS", "BOS", 3),
        game("0022601230", "2026-12-09T02:30:00Z", "MEM", "SAS", 3),
        game("0062600001", "2026-12-12T01:00:00Z", "BOS", "SAS", neutral=True),
        game("0022600400", "2026-12-17T01:00:00Z", "TOR", "SAS"),
        game("0042600001", "2027-04-20T01:00:00Z", "SAS", "BOS"),
    ]
    response = SimpleNamespace(raise_for_status=lambda: None,
                               json=lambda: {"leagueSchedule": {"gameDates": [{"games": games}]}})
    monkeypatch.setattr(schedule_module, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(schedule_module.requests, "get", lambda *args, **kwargs: response)
    schedule = schedule_module.fetch_schedule(2026, force_refresh=True)
    assert set(schedule.game_id) == {"0022601230", "0062600001", "0022600400"}
    nxt = next_game(schedule, "SAS", datetime(2026, 12, 9, 12, tzinfo=timezone.utc))
    assert nxt["game_id"] == "0062600001" and nxt["opponent"] == "BOS"
    assert nxt["is_neutral"] is True and nxt["is_cup_final"] is True
    assert nxt["event_label"] == "NBA Cup Final"
    assert nxt["when"] == "Friday, Dec 11 · 7:00 PM CT"
    assert nxt["arena"] == "Hinkle Fieldhouse"
    schedule.loc[schedule.game_id == "0062600001", "status"] = 3
    assert next_game(schedule, "SAS")["game_id"] == "0022600400"


def test_players_to_watch_ranked_by_game_score():
    players = pd.DataFrame([
        {"player_name": "Scorer", "gp": 3, "pts": 29, "reb": 3, "oreb": 0, "dreb": 3, "ast": 3, "stl": 1, "blk": 0,
         "tov": 3, "pf": 2, "fgm": 10, "fga": 24, "ftm": 6, "fta": 7},
        {"player_name": "Big", "gp": 3, "pts": 19, "reb": 17, "oreb": 5, "dreb": 12, "ast": 7, "stl": 1, "blk": 0,
         "tov": 3, "pf": 3, "fgm": 8, "fga": 13, "ftm": 3, "fta": 4},
    ])
    assert players_to_watch(players)[0]["player_name"] == "Big"
    assert players_to_watch(players, n=1, excluded_players=["Big"])[0]["player_name"] == "Scorer"
    assert players_to_watch(players, excluded_players=["Big", "Scorer"]) == []
