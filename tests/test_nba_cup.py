"""Cup records, boxscore isolation, tournament states and static page coverage."""

from datetime import datetime, timezone
from unittest.mock import Mock

import pandas as pd
import pytest

import config
from analysis.nba_cup import build_cup_data
from analysis.performers import season_game_honors
from analysis.standings import season_record
from data.nba_cup import cup_schedule, load_final_boxscore, refresh_final_boxscore
from data.validator import validate_table
from viz.nba_cup_viz import build_cup_page

NOW = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
CHECKED = "2026-12-10T10:00:00+00:00"
FINAL = "0062600001"
SAS, BOS = 1610612759, 1610612738


@pytest.fixture
def schedule():
    def row(gid, date, stage, points=100, against=90, status=3):
        return dict(game_id=gid, tipoff_utc=f"{date}T01:00:00Z", status=status,
                    home_abbr="BOS", away_abbr="SAS", home_score=against, away_score=points,
                    arena="Hinkle Fieldhouse" if gid == FINAL else "Arena", city="Indianapolis",
                    tv="Prime Video", is_neutral=gid == FINAL, game_label="Emirates NBA Cup",
                    game_sublabel=stage, game_subtype="in-season" if "Group" in stage else "in-season-knockout")
    return pd.DataFrame([
        row("0022600033", "2026-11-07", "West Group C"),
        row("0022601203", "2026-12-05", "West Quarterfinal"),
        row("0022601230", "2026-12-09", "West Semifinal"),
        row(FINAL, "2026-12-12", "Championship", 0, 0, 1),
    ])


def log(gid, points=100, minutes=30., name="Victor Wembanyama", pid=1):
    return dict(game_id=gid, game_date="2026-12-08", player_id=pid, player_name=name,
                min=minutes, pts=points, reb=10, oreb=2, dreb=8, ast=5, stl=1, blk=3,
                tov=2, pf=2, fgm=35, fga=50, ftm=20, fta=22, fg3m=10, fg3a=15,
                fg_pct=.7, fg3_pct=2/3, ft_pct=20/22, plus_minus=10)


@pytest.fixture
def logs(schedule):
    return pd.DataFrame([log(gid) for gid in schedule.game_id if gid != FINAL] + [
        log("0022600033", 0, 0., "DNP", 2), log("0022600999", 200, 40., "Non-Cup Player", 3),
        log(FINAL, 999, 40., "Wrong season-cache final", 4),
    ])


def model(schedule, logs, **kwargs):
    return build_cup_data(schedule, logs, 2026, checked_at=CHECKED, now=NOW, **kwargs)


def finish(schedule, pts=115, against=101):
    schedule = schedule.copy(deep=True)
    schedule.loc[schedule.game_id == FINAL, ["status", "away_score", "home_score"]] = [3, pts, against]
    return schedule


def test_cup_selection_requires_metadata_and_correct_season(schedule):
    unrelated = schedule.iloc[[0]].copy()
    unrelated["game_id"], unrelated["game_label"], unrelated["game_subtype"] = "0022600999", "", ""
    preseason = schedule.iloc[[0]].copy()
    preseason["game_id"] = "0012600001"
    combined = pd.concat([schedule, unrelated, preseason])
    assert len(cup_schedule(combined, 2026)) == 4
    assert cup_schedule(combined, 2027).empty


def test_cup_averages_exclude_dnps_regular_games_and_final_in_season_cache(schedule, logs):
    data = model(schedule, logs)
    assert data["record"]["record"] == "3-0"
    assert data["group_record"]["record"] == "1-0" and data["knockout_record"]["record"] == "2-0"
    assert data["point_diff"] == 30 and data["boxscore_games"] == 3
    assert len(data["players"]) == 1 and data["players"][0]["games"] == 3
    assert data["players"][0]["pts"] == 100.
    assert data["championship"]["winner"] is None and data["championship"]["away_score"] is None
    assert not data["includes_championship_stats"] and not data["is_stale"]


def test_in_progress_or_unverified_result_cannot_advance_a_team(schedule, logs):
    schedule.loc[schedule.game_id == FINAL, ["status", "away_score", "home_score"]] = [2, 90, 80]
    data = model(schedule, logs)
    assert data["record"]["games"] == 3 and data["championship"]["winner"] is None
    assert data["championship"]["status"] == "In progress"
    for score in (0, 90):
        schedule.loc[schedule.game_id == FINAL, ["status", "away_score", "home_score"]] = [3, score, score]
        data = model(schedule, logs)
        assert data["championship"]["status"] == "Result pending"
        assert data["record"]["games"] == 3


def test_result_only_final_updates_cup_record_without_inventing_player_stats(schedule, logs):
    data = model(finish(schedule), logs)
    assert data["record"]["record"] == "4-0" and data["boxscore_games"] == 3
    assert data["missing_boxscores"] == [FINAL]
    assert data["players"][0]["games"] == 3 and data["route"][-1]["honors"] == {}


def test_final_stats_never_change_season_record_honors_or_player_logs(schedule, logs):
    season_games = pd.DataFrame([dict(game_id=gid, status="Final", game_date="2026-12-08",
                                    home_away="A", result="W", pts=100, opp_pts=90, margin=10, nrtg=10.)
                                for gid in schedule.game_id if gid != FINAL])
    before_games, before_logs = season_games.copy(deep=True), logs.copy(deep=True)
    record_before = season_record(season_games)
    honors_before = season_game_honors(season_games, logs)
    data = model(finish(schedule), logs, final_logs=pd.DataFrame([log(FINAL, 115)]))
    assert data["record"]["record"] == "4-0" and data["includes_championship_stats"]
    assert data["players"][0]["games"] == 4 and data["players"][0]["pts"] == 103.8
    assert data["route"][-1]["honors"]["player_of_the_game"]["player_name"] == "Victor Wembanyama"
    pd.testing.assert_frame_equal(season_games, before_games)
    pd.testing.assert_frame_equal(logs, before_logs)
    assert season_record(season_games) == record_before
    assert season_game_honors(season_games, logs) == honors_before


def test_partial_boxes_are_excluded_and_duplicates_do_not_inflate_averages(schedule, logs):
    duplicate = pd.concat([logs, logs.iloc[[0]]], ignore_index=True)
    assert model(schedule, duplicate)["players"] == model(schedule, logs)["players"]
    logs.loc[logs.game_id == "0022601203", "pts"] = 99
    data = model(schedule, logs)
    assert data["missing_boxscores"] == ["0022601203"]
    assert data["boxscore_games"] == 2 and data["players"][0]["games"] == 2


def test_old_or_unknown_schedule_freshness_is_disclosed(schedule, logs):
    assert build_cup_data(schedule, logs, 2026, checked_at=None, now=NOW)["is_stale"]
    assert build_cup_data(schedule, logs, 2026, checked_at="2026-12-01T12:00:00Z", now=NOW)["is_stale"]


def final_client():
    client = Mock()
    player = log(FINAL, 115)
    player["team_id"], player["to"] = SAS, player.pop("tov")
    client.get_boxscore_traditional.return_value = (
        pd.DataFrame([player]), pd.DataFrame([dict(team_id=SAS, pts=115), dict(team_id=BOS, pts=101)]))
    client.get_boxscore_advanced.return_value = (pd.DataFrame(), pd.DataFrame())
    return client


def test_scheduled_championship_makes_no_boxscore_request(schedule, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    client = final_client()
    assert not refresh_final_boxscore(schedule, "SAS", 2026, client)
    client.get_boxscore_traditional.assert_not_called()
    assert not list(tmp_path.iterdir())


def test_championship_ingestion_is_separate_idempotent_and_preserves_null_advanced_stats(schedule, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    client = final_client()
    for _ in range(2):
        assert refresh_final_boxscore(finish(schedule), "SAS", 2026, client)
    games, players = load_final_boxscore("SAS", 2026)
    assert len(games) == 1 and len(players) == 1
    assert games.iloc[0].home_away == "N" and games.iloc[0].nrtg is pd.NA
    assert players.iloc[0].game_id == FINAL and players.iloc[0].pts == 115
    assert all(path.name.startswith("cup_final_") for path in tmp_path.iterdir())
    assert all(validate_table(path)["status"] == "PASS" for path in tmp_path.glob("*.parquet"))
    client.get_boxscore_traditional.side_effect = ValueError("not ready")
    assert not refresh_final_boxscore(finish(schedule), "SAS", 2026, client)
    cached_games, cached_players = load_final_boxscore("SAS", 2026)
    pd.testing.assert_frame_equal(games, cached_games)
    pd.testing.assert_frame_equal(players, cached_players)


def test_incomplete_final_boxes_cannot_replace_a_valid_cache(schedule, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    client = final_client()
    assert refresh_final_boxscore(finish(schedule), "SAS", 2026, client)
    before = {path.name: path.read_bytes() for path in tmp_path.iterdir()}
    client.get_boxscore_traditional.return_value[0].loc[0, "pts"] = 100
    assert not refresh_final_boxscore(finish(schedule), "SAS", 2026, client)
    assert before == {path.name: path.read_bytes() for path in tmp_path.iterdir()}


def test_cup_page_handles_final_missing_stats_and_next_season(schedule, logs, tmp_path):
    data = model(finish(schedule), logs)
    html = build_cup_page(data, output_path=tmp_path / "cup.html").read_text()
    assert "Spurs are the 2026 NBA Cup champions" in html
    assert "still lack a reconciled player boxscore" in html
    assert "Championship statistics are not included" in html
    assert "4-0" in html and "0–0" not in html
    empty = build_cup_data(schedule, logs, 2027, checked_at=CHECKED, now=NOW)
    path = build_cup_page(empty, 2027, output_path=tmp_path / "next.html")
    html = path.read_text()
    assert "No Cup games" in html and "Spurs vs. Celtics" not in html
    assert "December 11" not in html and "nba_cup.json" not in html


def test_cup_page_uses_art_neutral_final_bracket_and_source_links(schedule, logs, tmp_path):
    html = build_cup_page(model(schedule, logs), output_path=tmp_path / "cup.html").read_text()
    for text in ("La Copa", "Spurs vs. Celtics", "7:00 PM CT", "Hinkle Fieldhouse", "Prime Video",
                 "Neutral site", "img/loteria/copa.webp", "Cup performers", "Game Score", "data/nba_cup.json"):
        assert text in html
    assert 'href="matchup.html"' in html and f'https://www.nba.com/game/{FINAL}' in html
    assert "BOS advances" not in html and "0–0" not in html
