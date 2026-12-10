from unittest.mock import Mock

import pandas as pd

from data.fetcher import Fetcher
from data.schema import GAMES_SCHEMA, PLAYER_GAME_LOG_SCHEMA, enforce_schema


def setup_fetcher(tmp_path, monkeypatch, result):
    monkeypatch.setattr('data.fetcher.CACHE_DIR', tmp_path)
    client = Mock()
    client.get_team_game_log.return_value = pd.DataFrame([dict(
        game_id='0022600063', game_date='NOV 25, 2026', matchup='SAS @ POR',
        wl=result, pts=111,
    )])
    fetcher = Fetcher(1610612759, 2026, client=client)
    return fetcher, client


def test_unfinished_game_does_not_enter_final_cache(tmp_path, monkeypatch):
    fetcher, client = setup_fetcher(tmp_path, monkeypatch, None)
    games, players = fetcher._fetch_boxscore_data()
    assert games.empty and players.empty
    client.get_boxscore_traditional.assert_not_called()


def test_championship_returned_by_regular_season_api_cannot_enter_season_cache(tmp_path, monkeypatch):
    fetcher, client = setup_fetcher(tmp_path, monkeypatch, 'W')
    client.get_team_game_log.return_value.loc[0, 'game_id'] = '0062600001'
    games, players = fetcher._fetch_boxscore_data()
    assert games.empty and players.empty
    client.get_boxscore_traditional.assert_not_called()
    client.get_boxscore_advanced.assert_not_called()


def test_missing_boxscore_does_not_create_zero_opponent_score(tmp_path, monkeypatch):
    fetcher, client = setup_fetcher(tmp_path, monkeypatch, 'L')
    client.get_boxscore_advanced.return_value = (pd.DataFrame(), pd.DataFrame())
    client.get_boxscore_traditional.side_effect = ValueError('Not ready')
    games, players = fetcher._fetch_boxscore_data()
    assert games.empty and players.empty


def test_provisional_result_retried_and_preserved_when_feed_not_ready(tmp_path, monkeypatch):
    fetcher, client = setup_fetcher(tmp_path, monkeypatch, 'L')
    row = dict(game_id='0022600063', game_date='2026-11-25', result='L',
               pts=111, opp_pts=116, margin=-5, status='Final')
    enforce_schema(pd.DataFrame([row]), GAMES_SCHEMA).to_parquet(fetcher._cache('games'), index=False)
    enforce_schema(pd.DataFrame(), PLAYER_GAME_LOG_SCHEMA).to_parquet(fetcher._cache('player_game_log'), index=False)
    client.get_boxscore_advanced.return_value = (pd.DataFrame(), pd.DataFrame())
    client.get_boxscore_traditional.side_effect = ValueError('Not ready')
    games, _ = fetcher._fetch_boxscore_data()
    client.get_boxscore_traditional.assert_called_once_with('0022600063')
    assert len(games) == 1
    assert games.iloc[0]['opp_pts'] == 116
    assert games.iloc[0]['result'] == 'L'
