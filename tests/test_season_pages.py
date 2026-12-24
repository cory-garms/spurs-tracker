"""Production link graph and checks against the configured regular season."""

from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, unquote

import pandas as pd

import config
from analysis.guards import averages, splits
from data.fetcher import Fetcher
from data.league import load_league_standings
from data.schedule import load_schedule
from viz.calendario import fixtures
from viz.carrera import gap, standings_table
from viz.season_ui import recap_path


class Links(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.base = page.as_uri()
        self.ids, self.links = set(), []
        self.feed(page.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if "id" in fields:
            self.ids.add(fields["id"])
        if tag == "base":
            self.base = urljoin(self.base, fields["href"])
        elif tag in ("a", "link", "image", "img", "script"):
            ref = fields.get("href") or fields.get("src")
            if ref:
                self.links.append(urlsplit(urljoin(self.base, ref)))


def test_current_site_links():
    from pathlib import Path
    root = config.OUTPUT_DIR
    pages = {file: Links(file) for file in root.rglob("*.html") if "_SAS_" not in file.name}
    for page, parsed in pages.items():
        for link in parsed.links:
            if link.scheme != "file":
                continue
            path = Path(unquote(link.path))
            if path.is_dir():
                path /= "index.html"
            assert path.is_relative_to(root) and path.is_file(), (page, path)
            if link.fragment:
                assert link.fragment in pages[path].ids, (page, link)


def test_calendar_and_recap_coverage():
    schedule = load_schedule()
    games = Fetcher(config.TEAMS["SAS"]["id"], config.SEASON).load("games")
    dates = [f for month in fixtures(schedule).values() for f in month]
    assert sum(not f["cup"] for f in dates) == 82
    assert sum(f["next"] for f in dates) == int(any(not f["done"] for f in dates))
    links = {f["link"] for f in dates if f["done"] and not f["cup"]}
    assert len(links) == len(games)
    root = config.OUTPUT_DIR
    calendar = (root / "calendario.html").read_text()
    honors = (root / "dashboard.html").read_text()
    for g in games.sort_values("game_date").itertuples():
        path = recap_path(g.game_date, g.opponent_abbr)
        assert path in links and path in calendar and path in honors
        page = (root / path / "index.html").read_text()
        assert f'rel="canonical" href="{config.SITE_URL}/{path}"' in page
        assert f'/img/og/games/{g.game_id}.png?v=' in page
        assert f"{g.pts}–{g.opp_pts}" in page and page.count('class="box"') == 2
    assert path in (root / "index.html").read_text()


def test_guard_splits_exclude_dnp_and_pool_attempts():
    games = pd.DataFrame([dict(game_id=k, game_date=k, status="Final") for k in ("a","b")])
    players = pd.DataFrame([dict(game_id=k, player_name=name, min=mins, pts=2*m, ast=1, reb=1,
                                 tov=1, fta=0, fgm=m, fga=a, fg3m=0, fg3a=0)
                            for k, name, mins, m, a in [
                                ("a", "Stephon Castle", 24, 1, 1), ("a", "Dylan Harper", 0, 0, 0),
                                ("b", "Stephon Castle", 20, 1, 3)]])
    groups = splits(games, players)
    assert set(groups) == {"C"}
    assert averages(groups["C"])["two"] == "50.0%"


def test_race_uses_full_season_and_excludes_cup_final():
    schedule = load_schedule()
    rows = standings_table(load_league_standings(), schedule)
    assert len(rows) == len(config.TEAMS) == 30
    for r in rows:
        assert r["wins"] + r["losses"] + r["left"] == 82
        if r["left"]:
            assert 0 <= r["sos"] <= 1
    assert gap(dict(wins=26,losses=6),dict(wins=23,losses=6)) == 1.5
