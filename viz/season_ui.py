"""Shared season navigation, score tables and responsive stat strips."""
from __future__ import annotations

import config
from viz import theme as t


def recap_path(date, opp):
    city = {"POR": "portland", "LAC": "la-clippers", "LAL": "la-lakers"}.get(
        opp, config.TEAMS[opp]["name"].rsplit(" ", 1)[0].lower().replace(" ", "-"))
    return f"games/{date}-{city}/"


def recap_link(game, label):
    if not str(game.get("game_id", "")).startswith(f"002{config.SEASON % 100:02}"):
        return label
    link = recap_path(game["game_date"], game["opponent_abbr"])
    return f'<a class="recap-link" href="{link}" title="Read El Resumen">{label}</a>'


def strip(items):
    return '<div class="numbers">' + "".join(
        f'<div><strong>{number}</strong><span>{label}</span></div>' for number, label in items
    ) + '</div>'


def season_css():
    return f"""<style>
    .page {{max-width:1160px}}
    main a {{color:{t.MARIGOLD}; text-underline-offset:.2em}}
    main a:hover {{color:{t.COURT_WHITE}}}
    main p {{line-height:1.6;max-width:78ch;text-wrap:pretty}}
    .eyebrow, .numbers span {{font:600 1rem/1.2 {t.FONT_TITLE};color:{t.SPURS_SILVER};text-transform:uppercase;letter-spacing:.06em}}
    .aside {{color:{t.SPURS_SILVER};font-size:.9rem;margin-top:12px}}
    .controls {{display:flex;align-items:center;gap:10px;justify-content:space-between;flex-wrap:wrap;margin:0 0 16px}}
    main button,main select,.controls a {{cursor:pointer;max-width:100%;padding:9px 14px;min-height:44px;
      font:600 1.08rem/1.2 {t.FONT_TITLE};color:{t.COURT_WHITE};background:{t.SHADOW_BLACK};border:2px solid {t.COURT_LINE};text-decoration:none}}
    main button:hover,main select:hover,.controls a:hover {{border-color:{t.MARIGOLD}}}
    main :focus-visible {{outline:3px solid {t.MARIGOLD};outline-offset:2px}}
    .numbers {{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));padding:12px 0;margin:12px 0 18px;
      background:{t.FROST_BANK_FLOOR};text-align:center}}
    .numbers strong {{display:block;color:{t.FIESTA_TEAL};font:clamp(1.65rem,4vw,2.8rem)/1.1 {t.FONT_LED}}}
    .numbers>div+div {{border-left:2px dashed {t.COURT_LINE}}}
    .scroll {{max-width:100%;overflow:auto}}
    main table {{border-collapse:collapse;font:1rem/1.3 {t.FONT_MONO};text-align:right;width:100%;white-space:nowrap}}
    main th,main td {{padding:10px 8px;border-bottom:1px solid {t.COURT_LINE}}}
    main th {{font:600 1rem/1.2 {t.FONT_TITLE};color:{t.SPURS_SILVER}}}
    main thead {{text-transform:uppercase;background:{t.FROST_BANK_FLOOR}}}
    main th:first-child,main td:first-child {{text-align:left}}
    main tbody tr:hover {{background:{t.SHADOW_BLACK}}}
    .win {{color:{t.FIESTA_TEAL}}} .loss {{color:{t.FIESTA_FUSCHIA}}}
    @media(max-width:560px){{
      .numbers span {{font-size:.82rem;letter-spacing:0}}
      .numbers strong {{font-size:clamp(1.15rem,5.6vw,1.7rem)}}
      main th,main td {{padding:9px 6px}}
      .controls a,main button,main select {{padding:9px}}
    }}
    </style>"""


def write_page(path, html):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text("\n".join(line.rstrip() for line in html.splitlines()) + "\n", encoding="utf-8")
