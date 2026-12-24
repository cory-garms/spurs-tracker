"""Exercise a delayed final, a correction and rejection before any cache write."""
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import pandas as pd
import pytest

import config
from data import fetcher, finals
from data.schema import GAMES_SCHEMA, PLAYER_GAME_LOG_SCHEMA, enforce_schema
from postgame import due, watch_list

TIP = "2026-12-25T17:00:00Z"


def test_matinee_window_and_overtime():
    start = datetime(2026, 12, 25, 17, tzinfo=timezone.utc)
    for minutes in (-30, 99, 100, 155, 267, 360, 361):
        assert due([TIP], start + timedelta(minutes=minutes)) == (100 <= minutes <= 360)
    assert not due([], start)


def side(team, points, first):
    return dict(teamTricode=team, score=points,
                periods=[dict(period=i, score=points // 4) for i in range(1, 5)],
                players=[dict(played="1", personId=i, name=f"Player {i}",
                              statistics={**dict.fromkeys(finals.FIELDS.values(), 0),
                                          "points": points // 5, "plusMinusPoints": 20 if team == "SAS" else -20, "minutes": "PT48M00.00S",
                                          "fieldGoalsMade": points // 10, "fieldGoalsAttempted": 15})
                         for i in range(first, first + 5)])


def test_final_lifecycle(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(fetcher, "CACHE_DIR", tmp_path)
    db = fetcher.Fetcher(config.TEAMS["SAS"]["id"], 2026)
    for name, schema in (("games", GAMES_SCHEMA), ("player_game_log", PLAYER_GAME_LOG_SCHEMA)):
        enforce_schema(pd.DataFrame(), schema).to_parquet(db._cache(name))
    gid = "0022600001"
    fixture = dict(game_id=gid, tipoff_utc=TIP, status=3, home_abbr="SAS",
                   home_score=100, away_abbr="NYK", away_score=80)
    schedule = pd.DataFrame([fixture, dict(fixture, game_id="0062600001")])
    live = dict(gameId=gid, gameStatus=2, period=4, homeTeam=side("SAS", 100, 1), awayTeam=side("NYK", 80, 6))

    def pending(*args, **kwargs):
        raise OSError("Stats delayed")

    client = SimpleNamespace(get_live_boxscore=lambda _: live, get_boxscore_traditional=pending,
                             get_boxscore_advanced=pending)
    with pytest.raises(ValueError, match="Unconfirmed"):
        finals.refresh_finals(schedule, 2026, client)
    live["gameStatus"] = 3
    live["awayTeam"]["periods"][0]["score"] = 19
    with pytest.raises(ValueError, match="Period totals"):
        finals.refresh_finals(schedule, 2026, client)
    assert db.load("games").empty
    live["awayTeam"]["periods"][0]["score"] = 20
    g, p = finals.refresh_finals(schedule, 2026, client)
    assert g.game_id.tolist() == [gid] and g.nrtg.isna().all() and p.usg_pct.isna().all()
    assert watch_list(schedule, g) == [TIP]
    client.get_boxscore_advanced = lambda *a, **kw: (
        pd.DataFrame([dict(team_id=db.team_id, player_id=i, usg_pct=.2) for i in range(1, 6)]),
        pd.DataFrame([dict(team_id=config.TEAMS[t]["id"], pace=100, net_rating=20,
                           off_rating=100, def_rating=80) for t in ["SAS", "NYK"]]))
    g, p = finals.refresh_finals(schedule, 2026, client)
    assert g.nrtg.tolist() == [20] and p.usg_pct.tolist() == [.2] * 5
    assert not watch_list(schedule, g)
    live["homeTeam"]["players"][0]["statistics"]["points"] += 1
    with pytest.raises(ValueError, match="Player points"):
        finals.refresh_finals(schedule, 2026, client, reconcile=True)
    assert db.load("player_game_log").pts.sum() == 100
