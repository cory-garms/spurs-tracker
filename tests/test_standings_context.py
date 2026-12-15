"""Standing labels must not overstate tied or incomplete cached records."""

import pandas as pd

import config
from analysis.standings import standings_context


def league():
    return pd.DataFrame([{"team_abbr": abbr, "conference": info["conf"],
                          "wins": 21 if abbr == "SAS" else 10,
                          "losses": 5 if abbr == "SAS" else 10}
                         for abbr, info in config.TEAMS.items()])


def test_sole_conference_and_league_leader():
    context = standings_context(league(), "SAS", {"wins": 21, "losses": 5})
    assert context["label"] == "#1 in West · NBA-best record"
    assert context["conference_rank_by_win_pct"] == context["league_rank_by_win_pct"] == 1


def test_ties_do_not_claim_an_outright_lead():
    rows = league()
    rows.loc[rows.team_abbr == "LAL", ["wins", "losses"]] = [21, 5]
    context = standings_context(rows, "SAS", {"wins": 21, "losses": 5})
    assert context["label"] == "Tied for best record in West · Tied for NBA-best record"
    assert context["conference_tied"] and context["league_tied"]


def test_nonleader_label_states_the_ranking_basis():
    rows = league()
    rows.loc[rows.team_abbr == "MIN", ["wins", "losses"]] = [22, 4]
    context = standings_context(rows, "SAS", {"wins": 21, "losses": 5})
    assert context["label"] == "#2 in West by win %"


def test_missing_or_stale_snapshots_cannot_claim_first_place():
    assert standings_context(league().iloc[:-1], "SAS", {"wins": 21, "losses": 5}) == {}
    assert standings_context(league(), "SAS", {"wins": 20, "losses": 5}) == {}
    rows = league()
    rows.loc[0, "wins"] = pd.NA
    assert standings_context(rows, "SAS", {"wins": 21, "losses": 5}) == {}
