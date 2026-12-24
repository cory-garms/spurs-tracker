"""Western Conference and league standings with links to the next Spurs meeting."""
from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

import config
from data.schedule import LOCAL_TZ
from viz import theme as t
from viz.season_ui import write_page, season_css, strip


def standings_table(records, schedule):
    teams = records.set_index("team_abbr")
    rates = {abbr: row.wins / max(1, row.wins + row.losses) for abbr, row in teams.iterrows()}
    remaining, meetings = defaultdict(list), {}
    regular = schedule[schedule.game_id.str.startswith("002")].sort_values("tipoff_utc")
    for m in regular[regular.status != 3].itertuples():
        home, away = m.home_abbr, m.away_abbr
        if home not in rates or away not in rates:
            continue
        remaining[home].append(rates[away])
        remaining[away].append(rates[home])
        if "SAS" in (home, away):
            other = away if home == "SAS" else home
            tip = pd.Timestamp(m.tipoff_utc).tz_convert(LOCAL_TZ)
            meetings.setdefault(other, (m.game_id, f"{tip:%b} {tip.day}"))
    result = []
    for abbr in sorted(rates, key=lambda a: (-rates[a], a)):
        row = teams.loc[abbr]
        opponents = remaining[abbr]
        result.append(dict(team=abbr, conference=row.conference, wins=int(row.wins), losses=int(row.losses),
                           rate=rates[abbr], left=len(opponents), next=meetings.get(abbr),
                           sos=sum(opponents) / len(opponents) if opponents else None))
    return result


def gap(leader, team):
    return (leader["wins"] - team["wins"] + team["losses"] - leader["losses"]) / 2


def _pct(value):
    if value is None:
        return "—"
    return str(Decimal(str(value)).quantize(Decimal(".001"), rounding=ROUND_HALF_UP)).lstrip("0")


def _rank(table, team):
    rank = 1 + sum(r["rate"] > team["rate"] for r in table)
    tied = sum(r["rate"] == team["rate"] for r in table) > 1
    return f"{'T' if tied else ''}{rank}"


def _table(rows, west):
    body = []
    for n, r in enumerate(rows, 1):
        if west and n in (1, 7, 11):
            title = {1: "1–6 · Playoff places", 7: "7–10 · Play-in places", 11: "11–15 · Outside the play-in"}[n]
            body.append(f'<tr class="band"><th colspan="8">{title}</th></tr>')
        team = r["team"]
        meeting = "—"
        if r["next"]:
            gid, date = r["next"]
            meeting = f'<a href="calendario.html#g{gid}">{date}</a>'
        elif team == "SAS":
            meeting = '<a href="calendario.html">Schedule</a>'
        gb = gap(rows[0], r)
        body.append(f"""<tr class="{'spurs' if team=='SAS' else 'team'}">
          <td>{_rank(rows, r)}</td><th scope="row"><span class="full">{config.TEAMS[team]['name']}</span><span class="short">{team}</span></th>
          <td>{r['wins']}–{r['losses']}</td><td>{_pct(r['rate'])}</td><td>{f'{gb:g}' if gb else '—'}</td>
          <td>{r['left']}</td><td>{_pct(r['sos'])}</td><td>{meeting}</td></tr>""")
    return f"""<div class="scroll" tabindex="0" role="region" aria-label="{'West' if west else 'NBA'} standings">
      <table><thead><tr><th>Rank</th><th>Team</th><th>W–L</th><th>Win %</th>
      <th>GB</th><th>Left</th><th>SOS</th><th>vs. SAS</th></tr></thead><tbody>{''.join(body)}</tbody></table></div>"""


def _headline(west, sas):
    leading = sas["rate"] == west[0]["rate"]
    if leading and west[1]["rate"] == sas["rate"]:
        return "San Antonio shares the highest winning percentage in the West."
    rival = west[1] if leading else west[0]
    distance = gap(sas, rival)
    if not distance:
        return "San Antonio is level in games back with the " + config.TEAMS[rival["team"]]["name"] + "."
    return (f'San Antonio is <b>{abs(distance):g} {"game" if abs(distance)==1 else "games"} '
            f'{"ahead of" if distance > 0 else "behind"}</b> the {config.TEAMS[rival["team"]]["name"]}.')


def build_race(records, schedule):
    league = standings_table(records, schedule)
    west = [row for row in league if row["conference"] == "West"]
    sas = next(row for row in west if row["team"] == "SAS")
    finished = schedule[(schedule.status == 3) & schedule.game_id.str.startswith("002")]
    asof = pd.Timestamp(finished.tipoff_utc.max()).tz_convert(LOCAL_TZ)
    summary = strip([(_rank(west, sas), "West rank"), (_rank(league, sas), "NBA rank"),
                     (f"{sas['wins']}–{sas['losses']}", "Spurs W–L"), (_pct(sas["sos"]), "Opp. win %")])
    body = season_css() + f"""<style>
      .lead {{font:600 clamp(1.4rem,3vw,2rem) {t.FONT_TITLE};margin:0 0 10px}}
      .lead b {{color:{t.MARIGOLD}}}
      .band th {{color:{t.FIESTA_TEAL};font-size:1.1rem;letter-spacing:.045em;text-transform:uppercase;background:{t.SHADOW_BLACK}}}
      .band:not(:first-child) th {{color:{t.MARIGOLD};border-top:2px dashed currentColor}}
      .spurs,.spurs:hover {{background:color-mix(in srgb,{t.FIESTA_TEAL} 14%,{t.SILVER_SLATE})}}
      .spurs td,.spurs th {{color:{t.FIESTA_TEAL};font-weight:bold}}
      main tr th:nth-child(2) {{text-align:left}} .short {{display:none}}
      @media(max-width:690px){{.full {{display:none}} .short {{display:inline}} main th,main td {{padding:10px 5px;font-size:.92rem}}}}
    </style>
    <section class="card">
      <p class="lead">{_headline(west,sas)}</p>
      {summary}
      <div class="controls"><label for="scope" class="eyebrow">Finals through {asof:%b} {asof.day} · By win percentage</label>
        <select id="scope"><option value="west">Western Conference</option><option value="league">NBA best record</option></select></div>
      <div id="west">{_table(west,True)}</div><div id="league" hidden>{_table(league,False)}</div>
      <p class="aside">GB shows games behind the leader. T marks ties before NBA tiebreakers.
      The bands show the postseason cutoffs. Tied teams appear alphabetically.</p>
      <p class="aside">Strength of schedule (SOS) averages the current win percentages of remaining opponents,
      counting repeat meetings. A higher number means a tougher schedule. Select a date for the next Spurs meeting.</p>
    </section>""" + """
    <script>
    const scope = document.querySelector('#scope');
    function changeScope() {
      for (const id of ['west','league']) document.getElementById(id).hidden = scope.value !== id;
    }
    scope.onchange = changeScope;
    changeScope();
    </script>"""
    write_page(t.page_path("race"), t.page_html("La Carrera",
        "Follow the Spurs in the West, check the play-in line and see who has the NBA’s best record.",
        body, current_slug="race"))
