"""Central-time schedule. The month lists and links work without JavaScript."""
import calendar
from collections import defaultdict
from datetime import timedelta
from html import escape

import pandas as pd

import config
from data.schedule import LOCAL_TZ
from viz import theme as t
from viz.season_ui import write_page, recap_path, season_css


def fixtures(schedule):
    dates = defaultdict(list)
    previous = None
    upcoming = True
    team = config.TEAM_ABBR
    for m in schedule.sort_values("tipoff_utc").itertuples():
        if team not in (m.home_abbr, m.away_abbr):
            continue
        tip = pd.Timestamp(m.tipoff_utc).tz_convert(LOCAL_TZ)
        home = team == m.home_abbr
        opp = m.away_abbr if home else m.home_abbr
        site = "neutral" if m.is_neutral else "home" if home else "road"
        prefix = {"neutral": "vs. ", "home": "vs. ", "road": "@ "}[site]
        b2b = previous is not None and tip.date() - previous == timedelta(days=1)
        previous = tip.date()
        done, cup = m.status == 3, m.game_id.startswith("006")
        nxt = upcoming and not done
        if nxt:
            upcoming = False
        if done:
            ours, theirs = (m.home_score, m.away_score) if home else (m.away_score, m.home_score)
            result = "W" if ours > theirs else "L"
            outcome = f"{result} {ours}–{theirs}"
            link = "nba_cup.html" if cup else recap_path(tip.date().isoformat(), opp)
            action = "Cup final" if cup else "Recap"
            color = "win" if result == "W" else "loss"
        else:
            result = ""
            outcome = f"{tip:%-I:%M %p} CT"
            link = "matchup.html" if nxt else f"https://www.nba.com/game/{m.away_abbr.lower()}-vs-{m.home_abbr.lower()}-{m.game_id}"
            action = "Preview" if nxt else "NBA ↗"
            color = "upcoming"
        info = [m.arena, m.city, m.game_label, m.game_sublabel, "Second night of a back-to-back" if b2b else "",
                m.tv if not done else ""]
        dates[tip.strftime("%Y-%m")].append(dict(
            gid=m.game_id, tip=tip, site=site, opp=opp, prefix=prefix, b2b=b2b, done=done,
            next=nxt, outcome=outcome, result=result, color=color, link=link, action=action, cup=cup,
            info=" · ".join(escape(item) for item in info if item)))
    return dates


def _month(key, games):
    y, m = map(int, key.split("-"))
    days = {g["tip"].day: g for g in games}
    cells = "".join(f'<span class="weekday">{name}</span>' for name in "Sun Mon Tue Wed Thu Fri Sat".split())
    for week in calendar.Calendar(firstweekday=6).monthdayscalendar(y, m):
        for d in week:
            g = days.get(d)
            if not g:
                cells += f'<span>{d or ""}</span>'
                continue
            label = ("@" if g["site"] == "road" else "") + g["opp"] + ("*" if g["site"] == "neutral" else "")
            flag = " · B2B" if g["b2b"] else ""
            state = " next" if g["next"] else ""
            small = g["result"] or g["tip"].strftime("%-I:%M%p").lower()
            cells += f"""<a href="#g{g['gid']}" class="day {g['color']}{state}"
                aria-label="{calendar.month_name[m]} {d} {label} {g['outcome']}{flag}">
                <span>{d}</span><b>{label}</b><small>{g['outcome']}{flag}</small><i>{small}</i></a>"""
    rows = ""
    for g in games:
        tip = g["tip"]
        where = "Neutral" if g["site"] == "neutral" else g["site"].title()
        rows += f"""<article id="g{g['gid']}" data-filter="{g['site']} {'b2b' if g['b2b'] else ''} {'final' if g['done'] else 'upcoming'}">
            <time datetime="{tip.isoformat()}">{tip:%a}<br><b>{tip:%b} {tip.day}</b></time>
            <div><h3>{g['prefix']}{config.TEAMS[g['opp']]['name']}</h3>
            <p class="aside">{where} · {g['info']}</p></div>
            <strong class="{g['color']}">{g['outcome']}</strong><a href="{g['link']}">{g['action']} →</a></article>"""
    results = [g["result"] for g in games if g["done"] and not g["cup"]]
    mark = f"{results.count('W')}–{results.count('L')} regular season" if results else f"{len(games)} games"
    return f"""<section class="card month" id="m{key}">
      <h2>{calendar.month_name[m]} {y} <span class="eyebrow">{mark}</span></h2>
      <div class="days">{cells}</div>
      <p class="aside">@ Road · * Neutral · B2B marks the second night of a back-to-back. All times Central.</p>
      <div class="fixtures">{rows}</div><p class="empty" hidden>No games match this filter in {calendar.month_name[m]}.</p>
    </section>"""


def _css():
    return f"""<style>
    .days {{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));text-align:center;gap:4px;margin-top:18px}}
    .days>span {{padding-top:8px;color:{t.TEXT_MUTED};font:1rem {t.FONT_MONO}}}
    .days .weekday {{padding:0 0 9px;text-transform:uppercase;color:{t.SPURS_SILVER}}}
    .day {{display:flex;flex-direction:column;justify-content:center;gap:4px;text-decoration:none;min-height:88px;
        background:{t.SHADOW_BLACK};border-bottom:3px solid currentColor;font:1rem {t.FONT_MONO}}}
    .day.win {{background:color-mix(in srgb,{t.FIESTA_TEAL} 10%,{t.SHADOW_BLACK})}}
    .day.loss {{background:color-mix(in srgb,{t.FIESTA_FUSCHIA} 10%,{t.SHADOW_BLACK})}}
    .day span {{color:{t.SPURS_SILVER}}}
    .day b {{font:700 1.32rem/1 {t.FONT_TITLE}}}
    .day i {{display:none}}
    .day.next,.day:hover,.day:focus {{background:{t.MARIGOLD};color:{t.FROST_BANK_FLOOR}}}
    .day.next span,.day:hover span,.day:focus span {{color:inherit}}
    .day.dim {{opacity:.35}}
    .month h2 {{flex-wrap:wrap}} .month h2 span {{font-size:.95rem}}
    .fixtures {{margin-top:15px}}
    .fixtures article:not([hidden]) {{display:grid;grid-template-columns:90px 1fr 125px 100px;align-items:center;gap:10px;
      border-top:1px solid {t.COURT_LINE};padding:15px 6px;scroll-margin-top:12px}}
    .fixtures article:target {{background:{t.SHADOW_BLACK};box-shadow:-4px 0 {t.MARIGOLD}}}
    .fixtures time {{font:1rem {t.FONT_MONO};color:{t.SPURS_SILVER}}}
    .fixtures strong,.fixtures article>a {{font:600 1.2rem {t.FONT_TITLE};text-align:right}}
    .fixtures article>a {{padding:10px 0}}
    .fixtures h3 {{font:700 1.32rem {t.FONT_TITLE}}}
    .fixtures p {{margin:3px 0 0;line-height:1.35}}
    @media(max-width:720px){{
      .days {{gap:2px;margin-inline:-8px}}
      .day {{min-height:62px;gap:2px}}
      .day small {{display:none}} .day i {{display:block;font:clamp(.53rem,2.5vw,.8rem) {t.FONT_MONO}}}
      .days>span,.day span {{font-size:.8rem}} .day b {{font-size:clamp(.68rem,3vw,1rem)}}
      .fixtures article:not([hidden]) {{grid-template-columns:1fr auto;gap:4px}}
      .fixtures time br {{display:none}} .fixtures time b {{margin-left:6px}}
      .fixtures article>div {{grid-row:2}} .fixtures article>a {{grid-area:2/2}}
      .fixtures strong,.fixtures article>a {{font-size:1rem}}
      .fixtures h3 {{font-size:1.15rem}}
    }}
    </style>"""


SCRIPT = """<script>
const months = [...document.querySelectorAll('.month')];
const month = document.querySelector('#month'), filter = document.querySelector('#filter');
function showMonth() {
  for (const panel of months) {
    panel.hidden = panel.id !== month.value;
    if (panel.hidden) continue;
    let matches = 0;
    for (const row of panel.querySelectorAll('article')) {
      row.hidden = !!filter.value && !row.dataset.filter.split(' ').includes(filter.value);
      panel.querySelector('a[href="#'+row.id+'"]').classList.toggle('dim',row.hidden);
      if (!row.hidden) matches++;
    }
    panel.querySelector('.empty').hidden = matches > 0;
  }
}
function fromHash() {
  const target = document.getElementById(location.hash.slice(1));
  const panel = target?.closest('.month');
  if (panel) {
    month.value = panel.id;
    filter.value = '';
  }
  showMonth();
  if (target?.matches('article')) target.scrollIntoView({block:'center'});
}
month.onchange = () => {history.replaceState(null,'','#'+month.value); showMonth()};
filter.onchange = showMonth;
window.addEventListener('hashchange', fromHash);
document.querySelector('main').addEventListener('click', event => {
  if (event.target.closest('.day.dim')) {filter.value=''; showMonth()}
});
fromHash();
</script>"""


def build_calendar(schedule):
    months = fixtures(schedule)
    selected = next((k for k, games in months.items() if any(g["next"] for g in games)), max(months))
    options = "".join(f'<option value="m{k}" {"selected" if k==selected else ""}>{v[0]["tip"]:%B %Y}</option>'
                      for k, v in months.items())
    nxt = next((g for games in months.values() for g in games if g["next"]), None)
    jump = f'<a href="#g{nxt["gid"]}">Next game ↓</a>' if nxt else ""
    body = f"""{season_css()}{_css()}
    <div class="controls">
      <select id="month" aria-label="Schedule month">{options}</select>
      <select id="filter" aria-label="Filter games">
        <option value="">All games</option><option value="final">Finals</option><option value="upcoming">Upcoming</option>
        <option value="home">Home</option><option value="road">Road</option><option value="neutral">Neutral</option>
        <option value="b2b">Back-to-backs</option>
      </select>{jump}
    </div>
    {''.join(_month(k,v) for k,v in months.items())}
    <p class="aside">The <a href="nba_cup.html">NBA Cup championship</a> is a separate game outside the regular-season record.</p>
    {SCRIPT}"""
    write_page(t.page_path("calendar"), t.page_html("El Calendario",
        "Pick a date for the broadcast, venue or game recap. All tip times are in San Antonio time.",
        body, current_slug="calendar"))
