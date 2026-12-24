"""Los Tres. One panel per observed participation split, with linked scoring trends."""
from __future__ import annotations

import pandas as pd

from analysis.guards import KEYS, averages, splits
from viz import theme as t
from viz.avatars import avatar_html, card_name, player_link
from viz.season_ui import write_page, recap_link, season_css, strip

COLORS = dict(H=t.FIESTA_TEAL, C=t.FIESTA_FUSCHIA, F=t.FIESTA_ORANGE)


def _label(key):
    if key == "HCF":
        return "All three played"
    players = " + ".join(KEYS[k].split()[-1] for k in key)
    missing = next(name.split()[-1] for k, name in KEYS.items() if k not in key)
    return f"{players} only" if len(key) == 1 else f"{players}, no {missing}"


def _card(k, key, rows):
    name = KEYS[k]
    stats = '<p>Did not play</p>'
    if k in key:
        a = averages(rows, name)
        metrics = [(s.upper(), f"{a[s]:.1f}") for s in ("pts", "ast", "reb", "tov", "fta")]
        metrics.extend([("2P%", a["two"]), ("TS%", a["ts"])])
        stats = "".join(f"<div><small>{label}</small><b>{value}</b></div>" for label, value in metrics)
    return f"""<article class="guard {'out' if k not in key else ''}" style="--stripe:{COLORS[k]}">
      {avatar_html(name,'lg')}<h3>{player_link(name,name.split()[-1])}</h3>
      <span>{card_name(name)}</span>{stats}</article>"""


def _match(g):
    date = pd.Timestamp(g["game_date"])
    return f'{date:%b} {date.day} {"vs." if g["home_away"]=="H" else "@"} {g["opponent_abbr"]}'


def _panel(key, rows, first):
    n = len(rows)
    wins = sum(r["game"]["result"] == "W" for r in rows)
    a = averages(rows)
    summary = strip([(f"{wins}–{n-wins}", "Spurs W–L"), (f"{a['pts']:.1f}", "Points"),
                     (f"{a['ast']:.1f}", "Assists"), (f"{a['fta']:.1f}", "FT att.")])
    best = max(rows, key=lambda r: r["pts"])
    peak = max(best["pts"], 1)
    log = []
    for r in reversed(rows):
        g = r["game"]
        color = "win" if g["result"] == "W" else "loss"
        bars = ""
        for k in key:
            points = r["players"][KEYS[k]]["pts"]
            bars += (f'<span style="background:{COLORS[k]};width:{100*points/peak:.2f}%" '
                     f'title="{KEYS[k].split()[-1]} · {points} PTS"></span>')
        values = "".join(f'<td>{r["players"][KEYS[k]]["pts"]}</td>' for k in key)
        log.append(f"""<tr><th scope="row">{recap_link(g, _match(g))}</th>
          <td class="{color}">{g['result']} {g['pts']}–{g['opp_pts']}</td><td><div class="bars">{bars}</div></td>
          <td><b>{r['pts']}</b></td>{values}<td>{r['ast']}</td><td>{r['tov']}</td><td>{r['fta']}</td></tr>""")
    labels = "".join(f'<th style="color:{COLORS[k]}">{KEYS[k].split()[-1]}</th>' for k in key)
    small = " · Small sample" if n < 5 else ""
    return f"""<div class="split" id="{key}" {'' if first else 'hidden'}>
      <section class="card">
        <h2>Combined averages · {n} {'game' if n==1 else 'games'}{small}</h2>
        {summary}<div class="guards">{''.join(_card(k,key,rows) for k in KEYS)}</div>
        <div class="peak"><span>Most points · {recap_link(best["game"],_match(best["game"]))}</span>
          <b>{best['pts']} PTS · {best['ast']} AST · {best['tov']} TO</b></div>
        <p class="aside">Each player’s full game counts when he logs minutes, including time apart.
        2P% covers every two-point attempt. TS% includes threes and free throws.</p>
      </section><section class="card">
        <h2>Scoring by game</h2>
        <div class="scroll" role="region" aria-label="Guard stats by game" tabindex="0"><table>
        <thead><tr><th>Recap</th><th>Spurs</th><th>Points by player</th><th>PTS</th>{labels}
        <th>AST</th><th>TO</th><th>FTA</th></tr></thead><tbody>{''.join(log)}</tbody></table></div>
      </section></div>"""


def build_los_tres(games, logs):
    groups = splits(games, logs)
    keys = sorted(groups, key=lambda k: (-len(k), -len(groups[k]), k))
    options = "".join(f'<option value="{k}">{_label(k)}</option>' for k in keys)
    css = f"""<style>
      .guards {{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(4px,1.5vw,18px)}}
      .guard {{border:1px solid {t.COURT_LINE};border-top:5px solid var(--stripe);background:{t.SHADOW_BLACK};
        padding:14px 7%;text-align:center}}
      .guard .avatar {{width:78%;max-width:145px;height:auto;aspect-ratio:1;margin:0 auto 10px;border:3px solid var(--stripe)}}
      .guard h3 {{font:700 clamp(1.05rem,4vw,2rem)/1.1 {t.FONT_TITLE};text-transform:uppercase}}
      .guard a {{color:{t.COURT_WHITE}}}
      .guard span {{display:block;color:var(--stripe);font:clamp(.72rem,2.3vw,1.1rem) {t.FONT_WESTERN};margin:6px 0 14px}}
      .guard>div {{display:flex;justify-content:space-between;align-items:center;border-top:1px solid {t.COURT_LINE};
        padding:6px 0;font:clamp(.85rem,2.4vw,1.26rem) {t.FONT_MONO};gap:3px}}
      .guard small {{color:{t.SPURS_SILVER};font:600 .9em {t.FONT_TITLE}}}
      .guard.out img {{filter:grayscale(1);opacity:.6}} .guard.out p {{color:{t.SPURS_SILVER};border-top:1px dashed {t.COURT_LINE};padding:12px 0}}
      .peak {{display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;margin-top:20px;font:600 1.18rem {t.FONT_TITLE}}}
      .bars {{display:flex;min-width:130px;height:15px;background:{t.COURT_LINE}}}
      main td:nth-child(3) {{width:36%}} main td:nth-child(4) {{color:{t.MARIGOLD}}}
      @media(max-width:520px){{.guard {{padding:10px 4%}}.guard h3 {{font-size:clamp(.8rem,4vw,1.2rem)}}
        .guard span {{font:600 .86rem {t.FONT_TITLE}}} .guard b {{font-weight:400}}
        .guard>div {{font-size:clamp(.72rem,3.3vw,1rem)}} .controls select {{width:100%}}
        main th:nth-child(3),main td:nth-child(3) {{display:none}}}}
    </style>"""
    body = season_css() + css + f"""<div class="controls"><label class="eyebrow" for="split">Who played?</label>
      <select id="split">{options}</select></div>
      <div aria-live="polite">{''.join(_panel(k,groups[k],i==0) for i,k in enumerate(keys))}</div>""" + """
      <script>
      const split = document.querySelector('#split');
      function selectGroup() {
        const key = location.hash.slice(1);
        if ([...split.options].some(o=>o.value===key)) split.value = key;
        for (const panel of document.querySelectorAll('.split')) panel.hidden = panel.id !== split.value;
      }
      split.onchange = () => { history.replaceState(null,'','#'+split.value); selectGroup() };
      window.addEventListener('hashchange', selectGroup);
      selectGroup();
      </script>"""
    write_page(t.page_path("trio"), t.page_html("Los Tres",
        "The Slash Bros · Dylan Harper, Stephon Castle and De’Aaron Fox. Compare the games each combination played.",
        body, current_slug="trio"))
    return groups
