"""Permanent recaps built from the box score and results through that game."""
from __future__ import annotations

from html import escape
import json
from itertools import takewhile

import pandas as pd

import config
from analysis.performers import season_game_honors
from data.finals import load_details
from viz import theme as t
from viz.avatars import avatar_html, player_link
from analysis.guards import GUARDS, KEYS
from viz.season_ui import write_page, recap_path, season_css
from viz.share_images import render_latest_game


def _period(i):
    return f"Q{i+1}" if i < 4 else "OT" if i == 4 else f"{i-3}OT"


def _lines(periods):
    headings = "".join(f"<th>{_period(i)}</th>" for i in range(len(periods["SAS"])))
    rows = ""
    for abbr, points in periods.items():
        cells = "".join(f"<td>{p}</td>" for p in points)
        rows += f'<tr><th scope="row">{abbr}</th>{cells}<td><strong>{sum(points)}</strong></td></tr>'
    return f"""<div class="scroll"><table aria-label="Quarter scores"><thead>
    <tr><th>Team</th>{headings}<th>Final</th></tr></thead><tbody>{rows}</tbody></table></div>"""


def _story(game, box, players, prior):
    opp = game["opponent_abbr"]
    a, b = box["periods"]["SAS"], box["periods"][opp]
    won = game["result"] == "W"
    team = "San Antonio" if won else "The " + config.TEAMS[opp]["name"]
    us, them = (a, b) if won else (b, a)
    i = max(range(len(a)), key=lambda j: us[j] - them[j])
    before = sum(us[:i]) - sum(them[:i])
    after = before + us[i] - them[i]
    when = ["the first quarter", "the second quarter", "the third quarter", "the fourth quarter"]
    period = when[i] if i < 4 else _period(i)

    def article(n):
        return "an" if n in (8, 11, 18) else "a"


    if before < 0 < after:
        turn = f"turned {article(-before)} {-before}-point deficit into {article(after)} {after}-point lead"
    elif before >= 0:
        turn = f"built {article(after)} {after}-point lead" if not before else f"extended the lead from {before} to {after}"
    else:
        turn = "drew level" if after == 0 else f"cut the deficit from {-before} to {-after}"
    story = f"{team} {turn} with {article(us[i])} {us[i]}–{them[i]} edge in {period}."
    if len(a) > 4:
        story += f" Regulation ended at {sum(a[:4])} apiece."
    def points(rows):
        return (2 * (rows.fgm.sum() - rows.fg3m.sum()), 3 * rows.fg3m.sum(), rows.ftm.sum())

    spurs, opponent = points(players), points(pd.DataFrame(box["opponent"]))
    first, second = (spurs, opponent) if won else (opponent, spurs)
    source = max(range(3), key=lambda j: first[j] - second[j])
    areas = ["inside the arc", "from three", "at the line"]
    story += f" {team} outscored {'the ' + config.TEAMS[opp]['name'] if won else 'San Antonio'} {first[source]}–{second[source]} {areas[source]}."
    top = players.sort_values(["pts", "reb", "ast"], ascending=False).iloc[0]
    other = max(box["opponent"], key=lambda p: p["pts"])
    story += (f' {player_link(top.player_name)} scored {top.pts} for the Spurs on {top.fgm}-of-{top.fga} shooting.'
              f' {escape(other["player_name"])} scored {other["pts"]} for {opp}.')
    milestones = []
    history = prior[prior.player_id == top.player_id]
    if len(history) >= 5 and top.pts > history.pts.max():
        milestones.append(f"{escape(top.player_name)} set a season high with {top.pts} points.")
    for p in players.itertuples():
        if sum(v >= 10 for v in (p.pts, p.reb, p.ast, p.stl, p.blk)) >= 3:
            milestones.append(f"{escape(p.player_name)} recorded a triple-double.")
    return story, " ".join(milestones)


def _boxscore(abbr, frame):
    rows = []
    for p in frame.sort_values("min", ascending=False).itertuples():
        name = player_link(p.player_name) if abbr == "SAS" else escape(p.player_name)
        minute, second = divmod(round(p.min * 60), 60)
        values = [f"{minute}:{second:02}", p.pts, p.reb, p.ast, p.stl, p.blk, p.tov,
                  f"{p.fgm}-{p.fga}", f"{p.fg3m}-{p.fg3a}", f"{p.ftm}-{p.fta}",
                  p.oreb, p.dreb, p.pf, f"{p.plus_minus:+d}"]
        rows.append(f'<tr><th scope="row">{name}</th>' + "".join(f"<td>{v}</td>" for v in values) + "</tr>")
    heads = "".join(f"<th>{k}</th>" for k in "Player Min Pts Reb Ast Stl Blk TO FG 3PT FT OR DR PF +/−".split())
    return f"""<section class="card"><h2>{config.TEAMS[abbr]['name']} · Box score</h2>
      <div class="scroll" role="region" aria-label="{abbr} player stats" tabindex="0">
        <table class="box"><thead><tr>{heads}</tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>"""


def _award(title, a):
    return f"""<div class="award">{avatar_html(a['player_name'], 'lg')}<div>
    <span class="eyebrow">{title} · {a['game_score']:.1f} GmSc</span>
    <h3>{player_link(a['player_name'])}</h3>{a['line']}</div></div>"""


def _recap_css():
    return season_css() + f"""<style>
    .final {{display:flex;gap:clamp(12px,3vw,40px);align-items:center;justify-content:center;text-align:center;
      background:{t.FROST_BANK_FLOOR};padding:16px 0;margin-bottom:10px}}
    .final strong {{display:block;font:clamp(3rem,10vw,6rem)/.9 {t.FONT_LED}}}
    .final b {{font:600 1.4rem {t.FONT_TITLE};letter-spacing:.1em}}
    .final .eyebrow {{line-height:1.5}}
    .story {{display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:center}}
    .awards {{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:18px 0;border-block:2px dashed {t.COURT_LINE};padding:18px 0}}
    .award {{display:flex;align-items:center;gap:14px;font:1rem {t.FONT_MONO}}}
    .award h3 {{font:600 1.55rem/1.3 {t.FONT_TITLE};margin:3px 0}}
    .award .avatar {{width:clamp(64px,9vw,98px);height:auto;aspect-ratio:1}}
    .box th:first-child {{position:sticky;left:0;background:{t.SILVER_SLATE};white-space:normal;min-width:125px}}
    .box td:nth-child(3) {{color:{t.FIESTA_TEAL}}}
    @media(max-width:790px){{.story,.awards {{grid-template-columns:minmax(0,1fr);gap:16px}}
      .award {{font-size:.92rem}} .box th:first-child {{min-width:100px}}}}
    </style>"""


def build_recaps(games, logs, season):
    details = load_details(season)
    note_file = config.BASE_DIR / f"data/recap_notes_{season}.json"
    notes = json.loads(note_file.read_text()) if note_file.exists() else {}
    history = season_game_honors(games, logs)[::-1]
    finals = games[games.status == "Final"].sort_values("game_date")
    paths = [recap_path(g["game_date"], g["opponent_abbr"]) for g in history]
    for i, game in enumerate(history):
        gid, opp = game["game_id"], game["opponent_abbr"]
        box, date = details[gid], pd.Timestamp(game["game_date"])
        players = logs[(logs.game_id == gid) & (logs["min"] > 0)]
        through = finals.iloc[:i+1]
        story, milestones = _story(game, box, players, logs[logs.game_date < game["game_date"]])
        wins = int((through.result == "W").sum())
        result = game["result"]
        streak = len(list(takewhile(lambda r: r == result, reversed(through.result.tolist()))))
        record = f"{wins}–{i+1-wins}"
        outcome = "beat" if result == "W" else "fell to"
        subtitle = (f'The Spurs {outcome} the {config.TEAMS[opp]["name"]} {game["pts"]}–{game["opp_pts"]} '
                    f'on {date:%B} {date.day}, {date.year}.')
        note = f'<p class="aside">{escape(notes[gid])}</p>' if gid in notes else ""
        away, home = ("sas", opp.lower()) if game["home_away"] == "A" else (opp.lower(), "sas")
        trio = players[players.player_name.isin(GUARDS)]
        names = " · ".join(player_link(name, name.split()[-1]) for name in GUARDS if name in trio.player_name.values)
        key = "".join(k for k, name in KEYS.items() if name in trio.player_name.values)
        guards = (f'<p><a href="los_tres.html#{key}">Los Tres</a> &nbsp; {names} &nbsp; '
                  f'{trio.pts.sum()} PTS · {trio.ast.sum()} AST · {trio.tov.sum()} TO</p>') if names else ""
        url = f"{config.SITE_URL}/{paths[i]}"
        prev = f'<a rel="prev" href="{paths[i-1]}">← Previous · {history[i-1]["opponent_abbr"]}</a>' if i else ""
        nxt = (f'<a rel="next" href="{paths[i+1]}">Next · {history[i+1]["opponent_abbr"]} →</a>'
               if i + 1 < len(paths) else '<a href="matchup.html">Next game →</a>' if len(history) < 82 else "")
        venue = "vs." if game["home_away"] == "H" else "at"
        final_label = "Final" if len(box["periods"]["SAS"]) == 4 else f'Final / {_period(len(box["periods"]["SAS"])-1)}'
        body = f"""{_recap_css()}
        <nav class="controls" aria-label="Game navigation">{prev}<a href="calendario.html#g{gid}">El Calendario</a>{nxt}</nav>
        <section class="card">
          <h2>San Antonio {venue} {config.TEAMS[opp]['name']}</h2>
          <div class="story">
            <div><div class="final">
              <div><b>SAS</b><strong class="{'win' if result=='W' else 'loss'}">{game['pts']}</strong></div>
              <div class="eyebrow">{final_label}<br>Spurs {record}<br>{result}{streak}</div>
              <div><b>{opp}</b><strong>{game['opp_pts']}</strong></div></div>
              {_lines(box["periods"])}</div>
            <div><p>{story} {milestones}</p>{note}</div>
          </div>
          <div class="awards">{_award("El Valiente", game["player_of_the_game"])}{_award("El Compinche", game["compinche"])}</div>
          {guards}
          <p class="aside">Game {i+1} · Regular season · Honors by <a href="dashboard.html#honor-roll">Game Score</a></p>
        </section>
        <div class="controls"><button id="copy" type="button" aria-live="polite">Copy recap link</button>
          <a href="https://www.nba.com/game/{away}-vs-{home}-{gid}/box-score">NBA box score ↗</a></div>
        {_boxscore('SAS', players)}
        {_boxscore(opp, pd.DataFrame(box["opponent"]))}
        <script>
        document.querySelector('#copy').onclick = async function() {{
          const url = document.querySelector('link[rel="canonical"]').href;
          try {{await navigator.clipboard.writeText(url); this.textContent = 'Link copied';}}
          catch {{window.prompt('Copy this recap link', url);}}
        }};
        </script>"""
        image = f"games/{gid}"
        render_latest_game(through, players, config.OUTPUT_DIR / f"img/og/{image}.png")
        html = t.page_html("El Resumen", subtitle, body, current_slug="recap",
                           badge=f"{date:%b} {date.day} · {result} {game['pts']}–{game['opp_pts']}",
                           og_image=image, canonical=url, base="../../")
        write_page(config.OUTPUT_DIR / paths[i] / "index.html", html)
