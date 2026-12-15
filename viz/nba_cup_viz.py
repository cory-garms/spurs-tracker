"""La Copa: the Spurs' NBA Cup run, built from the cached tournament model."""

from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd

import config
from data.schedule import LOCAL_TZ
from viz import theme as t
from viz.avatars import avatar_html, player_link


def _name(abbr: str) -> str:
    return config.TEAMS.get(abbr, {}).get("name", abbr).split()[-1]


def _css() -> str:
    return f"""<style>
    .cup-page {{ font-size: 1rem; line-height: 1.6; }}
    .cup-page h2 {{ font-family: {t.FONT_HEADING}; font-size: clamp(1.8rem, 3vw, 2.4rem); line-height: 1.15; }}
    .cup-page h3 {{ font-family: {t.FONT_HEADING}; font-size: 1.4rem; }}
    .cup-page p {{ margin-top: .65rem; }}
    .cup-page a {{ color: {t.COURT_WHITE}; text-underline-offset: .2em; }}
    .cup-note {{ color: {t.TEXT_MUTED}; font-size: .95rem; }}
    .cup-kicker {{ color: {t.FIESTA_ORANGE}; text-transform: uppercase; letter-spacing: .14em; font: 700 .9rem/1.5 {t.FONT_MONO}; }}
    .cup-hero {{ display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(240px, 1fr); gap: 2rem;
      align-items: center; padding: clamp(1.25rem, 4vw, 3rem); background: {t.SILVER_SLATE};
      border: 1px solid {t.COURT_LINE}; border-top: 4px solid {t.FIESTA_TEAL}; border-radius: 8px; }}
    .cup-hero h2 {{ font-size: clamp(2.5rem, 6vw, 4.8rem); margin: .5rem 0 1rem; }}
    .cup-when {{ font-family: {t.FONT_HEADING}; font-size: clamp(1.4rem, 3vw, 1.85rem); }}
    .cup-artwork {{ position: relative; width: 100%; max-width: 360px; margin: auto; transform: rotate(1.5deg); }}
    .cup-artwork img {{ display: block; width: 100%; height: auto; aspect-ratio: 1; object-fit: contain;
      box-shadow: 10px 10px 0 {t.LOTERIA_INK}; }}
    .cup-artwork figcaption {{ position: absolute; left: 25%; right: 25%; top: 93%; transform: translateY(-50%); text-align: center;
      color: {t.LOTERIA_INK}; font: clamp(1rem, 2.5vw, 1.65rem)/1.2 {t.FONT_WESTERN}; }}
    .cup-actions {{ display: flex; flex-wrap: wrap; gap: .75rem; margin-top: 1.5rem; }}
    .cup-actions a {{ border: 1px solid {t.FIESTA_TEAL}; border-radius: 4px; padding: .55rem 1rem; text-decoration: none; }}
    .cup-actions a:first-child {{ background: {t.FIESTA_TEAL}; color: {t.LOTERIA_INK}; font-weight: 700; }}
    .cup-section {{ margin-top: 2rem; padding: clamp(1rem, 3vw, 1.75rem); border: 1px solid {t.COURT_LINE};
      border-radius: 8px; background: {t.SILVER_SLATE}; }}
    .cup-metrics {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1px;
      margin-top: 1rem; border: 1px solid {t.COURT_LINE}; background: {t.COURT_LINE}; border-radius: 6px; overflow: hidden; }}
    .cup-metric {{ background: {t.SILVER_SLATE}; padding: 1rem; }}
    .cup-metric .value {{ display: block; color: {t.FIESTA_TEAL}; font: 700 clamp(2rem, 5vw, 3rem)/1.1 {t.FONT_HEADING}; }}
    .cup-metric .label {{ color: {t.SPURS_SILVER}; font-size: .9rem; }}
    .cup-route {{ list-style: none; margin-top: 1.25rem; padding: 0; }}
    .cup-route li {{ display: grid; grid-template-columns: minmax(125px, 1fr) minmax(0, 2fr) auto; gap: 1rem;
      align-items: center; padding: 1rem 0; border-top: 1px solid {t.COURT_LINE}; }}
    .cup-route .stage {{ display: block; color: {t.TEXT_MUTED}; font-size: .9rem; }}
    .cup-route .opponent {{ font-family: {t.FONT_HEADING}; font-size: 1.65rem; }}
    .cup-result {{ font: 700 1.25rem {t.FONT_MONO}; white-space: nowrap; }}
    .cup-result.W {{ color: {t.FIESTA_TEAL}; }}
    .cup-result.L {{ color: {t.FIESTA_FUSCHIA}; }}
    .cup-route .scheduled {{ border-left: 3px solid {t.FIESTA_ORANGE}; padding-left: 1rem; }}
    .cup-route .details {{ text-align: right; }}
    .cup-route .details a {{ display: block; font-size: .9rem; margin-top: .3rem; }}
    .cup-bracket {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; margin-top: 1.25rem; }}
    .cup-round {{ min-width: 0; }}
    .cup-round h3 {{ color: {t.FIESTA_ORANGE}; margin-bottom: .75rem; }}
    .cup-match {{ background: {t.FROST_BANK_FLOOR}; border: 1px solid {t.COURT_LINE}; border-radius: 5px;
      padding: .85rem; margin-bottom: .75rem; }}
    .cup-match .round-label {{ color: {t.TEXT_MUTED}; font-size: .875rem; margin-bottom: .5rem; }}
    .cup-bracket-team {{ display: flex; justify-content: space-between; gap: .5rem; padding: .2rem .5rem;
      border-left: 3px solid transparent; }}
    .cup-bracket-team.winner {{ color: {t.FIESTA_TEAL}; border-color: {t.FIESTA_TEAL}; font-weight: 700; }}
    .cup-match .match-status {{ font-size: .875rem; margin-top: .6rem; }}
    .cup-leaders {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem; margin-top: 1.25rem; }}
    .cup-leader {{ border-top: 2px solid {t.FIESTA_TEAL}; padding: 1rem 0; }}
    .cup-leader .stat {{ display: block; font: 700 2.25rem/1.2 {t.FONT_HEADING}; color: {t.COURT_WHITE}; }}
    .cup-leader .person {{ display: flex; gap: .5rem; align-items: center; margin-top: .5rem; }}
    .cup-table-wrap {{ overflow-x: auto; margin-top: 1rem; }}
    .cup-table {{ width: 100%; border-collapse: collapse; min-width: 620px; font-size: 1rem; }}
    .cup-table th, .cup-table td {{ padding: .7rem .5rem; text-align: right; border-bottom: 1px solid {t.COURT_LINE}; }}
    .cup-table th:first-child, .cup-table td:first-child {{ text-align: left; }}
    .cup-table th {{ color: {t.TEXT_MUTED}; font-size: .9rem; }}
    .cup-honors {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; margin-top: 1rem; }}
    .cup-honor {{ background: {t.FROST_BANK_FLOOR}; padding: 1rem; border-radius: 5px; }}
    .cup-honor .person {{ display: flex; align-items: center; gap: .75rem; margin: .5rem 0; }}
    .cup-source-list {{ display: flex; flex-wrap: wrap; gap: .5rem 1.5rem; list-style: none; margin-top: 1rem; padding: 0; }}
    @media (max-width: 760px) {{
      .cup-hero {{ grid-template-columns: 1fr; }}
      .cup-artwork {{ max-width: 300px; }}
      .cup-artwork figcaption {{ font-size: 1.4rem; }}
      .cup-bracket {{ grid-template-columns: 1fr; }}
      .cup-metrics, .cup-leaders {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .cup-route li {{ grid-template-columns: minmax(0, 1fr) auto; gap: .4rem .75rem; }}
      .cup-route .opponent {{ grid-column: 1; }}
      .cup-route .details {{ grid-column: 2; grid-row: span 2; }}
      .cup-honors {{ grid-template-columns: 1fr; }}
    }}
    </style>"""


def _art() -> str:
    if not (config.OUTPUT_DIR / "img/loteria/copa.webp").exists():
        return ""
    return ('<figure class="cup-artwork"><img src="img/loteria/copa.webp" width="960" height="960" '
            'alt="Silver basketball trophy with Fiesta ribbons on a teal lotería card" fetchpriority="high">'
            '<figcaption>La Copa</figcaption></figure>')


def _hero(data: dict, season: int, team: str) -> str:
    game = data["championship"]
    if not game:
        content = '<h2>The Cup run</h2><p>The championship matchup has not been announced in the cached schedule.</p>'
    else:
        involved = team in (game["away"], game["home"])
        matchup = f'{_name(game["away"])} vs. {_name(game["home"])}'
        content = f'<h2>{escape(matchup)}</h2><p class="cup-when">{escape(game["when"])}</p>'
        if game["status"] == "Final" and involved:
            finish = "Cup champions" if game["winner"] == team else "NBA Cup runners-up"
            content = (f'<h2>{finish}</h2><p class="cup-when">{escape(matchup)}</p>'
                       f'<p>{escape(game["when"])}</p>')
        content += f'<p>{escape(game["arena"])} · {escape(game["city"])}'
        if game["tv"]:
            content += f' · {escape(game["tv"])}'
        content += '</p>'
        if game["status"] == "Final":
            content += (f'<p class="cup-result">Final · {game["away"]} {game["away_score"]}–'
                        f'{game["home_score"]} {game["home"]}</p>'
                        f'<p>{escape(_name(game["winner"]))} are the {season} NBA Cup champions.</p>')
        elif game["status"] == "In progress":
            content += '<p>In progress at the last schedule check. Scores on this page update when the site is rebuilt.</p>'
        elif game["status"] == "Result pending":
            content += '<p>The final result has not been verified in the cached schedule.</p>'
        else:
            content += '<p>One game for the trophy.</p>'
        content += '<p class="cup-note">Neutral site. The championship sits outside regular-season records and player averages.</p>'
        content += '<div class="cup-actions">'
        if involved and game["status"] != "Final":
            preview = t.page_path("matchup", team, season).name
            content += f'<a href="{preview}">Matchup preview</a>'
        content += f'<a href="{game["source_url"]}">Official game details</a></div>'
    return f'<section class="cup-hero"><div><div class="cup-kicker">{season} Emirates NBA Cup</div>{content}</div>{_art()}</section>'


def _route(data: dict) -> str:
    if not data["route"]:
        return '<section class="cup-section"><h2>Road to the Cup</h2><p>No Cup games are cached for this team and season yet.</p></section>'
    rows = []
    for game in data["route"]:
        venue = "vs." if game["is_home"] or game["is_neutral"] else "at"
        final = game["status"] == "Final"
        score = f'{game["result"]} {game["pts"]}–{game["opp_pts"]}' if final else game["status"]
        rows.append(f'''<li data-game-id="{game['game_id']}" class="{'completed' if final else 'scheduled'}">
          <div><time datetime="{game['tipoff_local']}">{game['date']}</time><span class="stage">{escape(game['stage_label'])}</span></div>
          <div class="opponent">{venue} {escape(_name(game['opponent']))}</div>
          <div class="details"><span class="cup-result {game['result'] or ''}">{escape(score)}</span>{f'<span class="stage">{escape(game["when"])}</span>' if not final else ''}
          <a href="{game['source_url']}">{'Box score' if final else 'Game details'}</a></div></li>''')
    return ('<section class="cup-section" id="road"><h2>Road to the Cup</h2>'
            '<p class="cup-note">Every Spurs tournament game. All dates and times are Central.</p>'
            f'<ol class="cup-route">{"".join(rows)}</ol></section>')


def _bracket(data: dict) -> str:
    columns = []
    for key, title in (("quarterfinal", "Quarterfinals"), ("semifinal", "Semifinals"), ("championship", "Championship")):
        matches = []
        for game in data["bracket"][key]:
            teams = []
            for side in ("away", "home"):
                abbr = game[side]
                score = str(game[f"{side}_score"]) if game["status"] == "Final" else "—"
                teams.append(f'<div class="cup-bracket-team {"winner" if game["winner"] == abbr else ""}">'
                             f'<span>{escape(_name(abbr))} <small>({abbr})</small></span><span>{score}</span></div>')
            matches.append(f'<article class="cup-match" data-game-id="{game["game_id"]}">'
                           f'<div class="round-label">{escape(game["stage_label"])} · {game["date"]}</div>'
                           f'{"".join(teams)}<div class="match-status"><a href="{game["source_url"]}">{game["status"]}</a>'
                           f'{" · " + game["winner"] + " advances" if game["winner"] and key != "championship" else ""}</div></article>')
        columns.append(f'<div class="cup-round"><h3>{title}</h3>{"".join(matches) or "<p class=cup-note>Matchups not announced.</p>"}</div>')
    return ('<section class="cup-section" id="bracket"><h2>The knockout bracket</h2>'
            '<p class="cup-note">Eight teams. Single elimination. Winners are marked only after a verified final.</p>'
            f'<div class="cup-bracket">{"".join(columns)}</div></section>')


def _players(data: dict) -> str:
    if not data["players"]:
        return '<section class="cup-section" id="performers"><h2>Cup performers</h2><p>Complete Cup player boxscores are not available yet.</p></section>'
    cards = []
    for stat, title in (("pts", "Points"), ("reb", "Rebounds"), ("ast", "Assists"), ("blk", "Blocks")):
        leader = data["stat_leaders"].get(stat)
        if leader:
            name = leader["player_name"]
            cards.append(f'<div class="cup-leader"><span class="cup-note">{title} / game</span>'
                         f'<span class="stat">{leader[stat]:.1f}</span><div class="person">{avatar_html(name, "sm")}'
                         f'{player_link(name)}</div><span class="cup-note">{leader["games"]} appearances</span></div>')
    rows = []
    for player in data["players"]:
        values = ''.join(f'<td>{player[key]:.1f}</td>' for key in ("pts", "reb", "ast", "stl", "blk", "game_score"))
        rows.append(f'<tr><td>{player_link(player["player_name"])}</td><td>{player["games"]}</td>{values}</tr>')
    coverage = ("Includes the championship." if data["includes_championship_stats"] else "Championship statistics are not included.")
    missing = (f' {len(data["missing_boxscores"])} completed game(s) still lack a reconciled player boxscore.'
               if data["missing_boxscores"] else "")
    return f'''<section class="cup-section" id="performers"><h2>Cup performers</h2>
      <p class="cup-note">Cup games only · {data['boxscore_games']} complete boxscores. {coverage}{missing}
      Small sample: these averages can move sharply in one game.</p>
      <div class="cup-leaders">{''.join(cards)}</div>
      <p class="cup-note">Stat leaders require at least {data['leader_min_games']} Cup appearances. The table includes everyone who played,
      ranked by average Game Score, a box-score measure of individual production.</p>
      <div class="cup-table-wrap" role="region" aria-label="Cup player statistics" tabindex="0"><table class="cup-table">
      <thead><tr><th scope="col">Player</th><th scope="col">GP</th><th scope="col">PTS</th><th scope="col">REB</th>
      <th scope="col">AST</th><th scope="col">STL</th><th scope="col">BLK</th><th scope="col">Game Score</th></tr></thead>
      <tbody>{''.join(rows)}</tbody></table></div></section>'''


def _honors(data: dict) -> str:
    completed = [g for g in data["route"] if g["status"] == "Final"]
    if not completed or not completed[-1]["honors"]:
        return ""
    latest = completed[-1]
    cards = []
    for key, title in (("player_of_the_game", "El Valiente · Player of the Game"), ("compinche", "El Compinche · Wingman")):
        honor = latest["honors"].get(key)
        if honor:
            name = honor["player_name"]
            cards.append(f'<div class="cup-honor"><h3>{title}</h3><div class="person">{avatar_html(name, "md")}'
                         f'{player_link(name)}</div><div>{escape(honor["line"])}</div>'
                         f'<span class="cup-note">Game Score {honor["game_score"]:.1f}</span></div>')
    return (f'<section class="cup-section"><h2>Latest Cup game honors</h2><p class="cup-note">'
            f'{escape(latest["stage_label"])} · {latest["date"]} · vs. {latest["opponent"]}</p>'
            f'<div class="cup-honors">{"".join(cards)}</div></section>')


def build_cup_page(data: dict, season: int = config.SEASON, team_abbr: str = config.TEAM_ABBR,
                    output_path: Path | None = None) -> Path:
    output_path = output_path or t.page_path("cup", team_abbr, season)
    metrics = [(data["record"]["record"], "Cup record"), (data["group_record"]["record"], "Group play"),
               (data["knockout_record"]["record"], "Knockout rounds"), (f'{data["point_diff"]:+d}', "Point difference")]
    metrics_html = ''.join(f'<div class="cup-metric"><span class="value">{value}</span><span class="label">{label}</span></div>'
                           for value, label in metrics)
    checked = (pd.Timestamp(data["checked_at"]).tz_convert(LOCAL_TZ).strftime("%b %d, %Y at %-I:%M %p CT")
               if data["checked_at"] else "No successful schedule refresh recorded")
    freshness = (" Cached data is more than 36 hours old or its freshness is unknown; verify current details with the NBA."
                 if data["is_stale"] else "")
    sources = '''<section class="cup-section"><h2>How the Cup works</h2>
      <p>Group play sets the field. Eight teams reach the knockout rounds, and each knockout game is single elimination.
      Group games, quarterfinals and semifinals also count toward the regular season. The championship is a separate game.</p>
      <p class="cup-note">Cup records and player averages on this page describe the tournament. Season totals elsewhere keep the championship separate.</p>
      <ul class="cup-source-list"><li><a href="https://www.nba.com/news/emirates-nba-cup-key-dates-schedule">Official Cup schedule</a></li>
      <li><a href="https://www.nba.com/news/nba-cup-frequently-asked-questions">Format and rules</a></li>
      <li><a href="data/nba_cup.json">Cup data</a></li></ul></section>'''
    if season != config.SEASON or team_abbr.upper() != config.TEAM_ABBR:
        sources = sources.replace('<li><a href="data/nba_cup.json">Cup data</a></li>', '')
    body = (_css() + '<div class="cup-page">' + _hero(data, season, team_abbr.upper())
            + f'<div class="cup-metrics" aria-label="Tournament record">{metrics_html}</div>'
            + '<p class="cup-note">Cup record covers verified completed tournament games, including the championship when final.</p>'
            + _route(data) + _bracket(data) + _players(data) + _honors(data) + sources
            + f'<p class="cup-note">NBA schedule checked: {escape(checked)}. Updates happen when the site is rebuilt; this is not a live feed.{freshness}</p></div>')
    html = t.page_html(title="La Copa", subtitle=f"{season} NBA Cup · The Spurs' road through the tournament.",
                       body_content=body, current_slug="cup", badge="NBA Cup",
                       og_image="cup" if season == config.SEASON and team_abbr.upper() == config.TEAM_ABBR else "site")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return output_path
