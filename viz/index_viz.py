"""
La Tabla Spurs Landing Page — the Lotería board.

Generates docs/index.html: a live scoreboard strip (record, last result, streak,
Wemby's line) above a deck of Lotería cards, one per page in the suite. Every
number on the cards is computed from the parquet cache at build time.
"""

from __future__ import annotations

from html import escape, unescape
from pathlib import Path

import pandas as pd

import config
from config import TEAM_ABBR, SEASON, TEAMS, season_str
from viz import theme
from analysis.standings import season_record
from analysis.wemby import get_wemby_logs, stocks_distribution
from analysis.rodeo import segment_rodeo_games, rodeo_split_metrics
from analysis.performers import season_game_honors
from data.schedule import LOCAL_TZ, load_schedule, next_game, now_utc
from viz.avatars import avatar_html, avatar_src, player_link
from analysis.guards import splits as guard_splits
from viz.season_ui import recap_link


def _last_game(games: pd.DataFrame) -> dict:
    f = games[games["status"] == "Final"].sort_values("game_date")
    if f.empty:
        return {}
    g = f.iloc[-1]
    venue = "vs." if g["home_away"] == "H" else "@"
    date = pd.to_datetime(g["game_date"])
    return {
        "game": g,
        "result": g["result"],
        "score": f"{int(g['pts'])}-{int(g['opp_pts'])}",
        "matchup": f"{venue} {g['opponent_abbr']}",
        "date": f"{date:%b} {date.day}",
    }


def _streak(games: pd.DataFrame) -> str:
    results = games[games["status"] == "Final"].sort_values("game_date")["result"].tolist()
    if not results:
        return "—"
    last, n = results[-1], 0
    for r in reversed(results):
        if r != last:
            break
        n += 1
    return f"{last}{n}"


# Illustrated card art (docs/img/loteria/<slug>.webp) and where the stat medallion
# sits (a corner, top/bottom center, centered, on the tablet face, or a stack of
# small badges up the right edge) so it stays clear of the illustration's subject.
CARD_ART: dict[str, str] = {
    "tablero": "tablet",   # stamped on the carved tally face
    "alien":   "stack-right",  # several small badges up the right edge, below the ball
    "rodeo":   "left",
    "baraja":  "right",    # open black sky above the fanned cards
    "duelo":   "top",      # stands in for the sun, clear of both players
    "mercado": "center",   # papel picado spans both top corners
    "valiente": "right",
}


def _art_src(slug: str) -> str | None:
    """Relative image path if the card's illustration has been added, else None."""
    rel = f"img/loteria/{slug}.webp"
    return rel if (config.OUTPUT_DIR / rel).exists() else None


def _size(stat: str) -> str:
    # Names ("Champagnie") need a smaller face than scores ("1-2") to fit the card
    n = len(unescape(stat))
    return " xlong" if n > 7 else (" long" if n > 4 else "")


def _season_art(slug, stat):
    """Three more lotería cards using the deck's ink, paper and existing player art."""
    t = theme
    ink, paper, gold = t.LOTERIA_INK, t.LOTERIA_CREAM, t.MARIGOLD
    if slug == "tres":
        emblems = "".join(
            f'<image x="{x}" y="{y}" width="94" height="94" href="img/players/{who}_round.png"/>'
            for x, y, who in [(8, 34, "harper"), (98, 34, "fox"), (53, 86, "castle")])
        drawing = f"""
          <path d="M14 148L66 16H94L42 148ZM63 148L115 16H143L91 148ZM112 148L164 16H192L140 148Z"
                fill="{gold}" stroke="{ink}" stroke-width="3"/>
          {emblems}"""
        caption = "ALL THREE"
    elif slug == "calendario":
        checks = "".join(f'<rect x="{34+28*i}" y="{86+26*j}" width="19" height="17" fill="{color}"/>'
                         for i in range(5) for j in range(3)
                         for color in [t.FIESTA_FUSCHIA if (i+j)%3==1 else t.FIESTA_TEAL])
        drawing = f"""
          <g transform="rotate(-9 100 100)" stroke="{ink}" stroke-width="5">
            <rect x="28" y="49" width="156" height="128" fill="{ink}"/>
            <rect x="21" y="41" width="156" height="128" fill="{paper}"/>
            <path d="M21 41H177V75H21Z" fill="{t.FIESTA_FUSCHIA}"/>
            <path d="M51 28V53M99 28V53M147 28V53" stroke-linecap="round" stroke-width="11"/>
            <g stroke="none">{checks}</g>
            <circle cx="126" cy="118" r="20" fill="{gold}"/>
            <path d="M126 104L129 114L140 114L131 121L135 132L126 125L117 132L120 121L112 114L123 114Z" fill="{ink}" stroke="none"/>
          </g>"""
        caption = "GAMES PLAYED"
    else:
        drawing = f"""
          <g stroke="{ink}" stroke-width="5" stroke-linejoin="round" fill="{paper}">
            <path d="M19 53L87 75V128L19 102Z M181 53L113 75V128L181 102Z"/>
            <path d="M20 70L65 86M20 87L65 103M180 70L135 86M180 87L135 103"/>
            <path d="M72 103L47 176L70 167L84 184L100 111L116 184L130 167L153 176L128 103Z" fill="{t.FIESTA_FUSCHIA}"/>
            <circle cx="100" cy="83" r="51" fill="{gold}"/>
            <circle cx="100" cy="83" r="40" stroke-dasharray="4 3" stroke-width="3" fill="none"/>
            <path d="M100 50L108 73L134 73L113 89L121 114L100 99L79 114L87 89L66 73L92 73Z" fill="{t.FIESTA_TEAL}"/>
          </g>"""
        caption = "WEST RANK"
    return f"""<div class="art season-art"><svg viewBox="0 0 200 250" aria-hidden="true">
      {drawing.strip()}
      <path d="M18 185H182V237H18Z" fill="{ink}" stroke="{paper}" stroke-width="2"/>
      <g fill="{paper}" text-anchor="middle">
        <text x="100" y="215" font-family="Teko,sans-serif" font-size="32" font-weight="600">{stat}</text>
        <text x="100" y="231" font-family="Share Tech Mono,monospace" font-size="12" letter-spacing="1">{caption}</text>
      </g></svg></div>"""


def _card(num: int, slug: str, name: str, href: str, color: str, ink: str,
          stat: str, caption: str, tag: str, tip: str, badges: list[tuple[str, str]] | None = None,
          medallion_img: str | None = None) -> str:
    """
    One Lotería card. `tag` is the short caption under the card and `tip` the hover
    text. `stat`/`caption` is the headline number; `badges` optionally
    replaces it on illustrated cards with several small medallions; `medallion_img`
    fills the medallion with a player emblem, with the stat moved to a ribbon below.
    """
    src = _art_src(slug)
    size = _size(stat)
    if slug in ("calendario", "carrera", "tres"):
        art = _season_art(slug, stat)
    elif src and slug == "copa":
        art = (f'<div class="art cup-card-art"><figure><img src="{src}" width="960" height="960" '
               f'alt="" decoding="async"><figcaption>{stat} CUP</figcaption></figure></div>')
    elif src:
        # Illustrated card: stats become ink medallions stamped onto the art
        place = CARD_ART.get(slug, "right")
        if badges:
            minis = "".join(
                f'<div class="medallion mini"><div class="stat{_size(v)}">{v}</div><div class="caption">{c}</div></div>'
                for v, c in badges
            )
            stamps = f'<div class="medallions {place}">{minis}</div>'
        elif medallion_img:
            # The emblem carries the card; the ribbon names the player (the hover text explains why)
            stamps = (f'<div class="medallion photo {place}"><img src="{medallion_img}" alt="" title="{caption}">'
                      f'<div class="ribbon"><span class="stat">{stat}</span></div></div>')
        else:
            stamps = (f'<div class="medallion {place}">'
                      f'<div class="stat{size}">{stat}</div><div class="caption">{caption}</div></div>')
        art = (
            f'<div class="art has-img">'
            f'<img src="{src}" alt="" loading="lazy" decoding="async">{stamps}</div>'
        )
    elif medallion_img:
        art = (f'<div class="art emblem-art"><img src="{medallion_img}" alt="" loading="lazy" decoding="async">'
               f'<div class="stat{size}">{stat}</div><div class="caption">{caption}</div></div>')
    else:
        art = f'<div class="art"><div class="stat{size}">{stat}</div><div class="caption">{caption}</div></div>'
    # Cream numerals get an ink drop shadow; ink numerals on light cards stand on their own
    shadow = "transparent" if ink == theme.LOTERIA_INK else theme.LOTERIA_INK
    return f"""
      <a class="loteria" href="{href}" title="{escape(tip, quote=True)}" style="--c:{color}; --ink:{ink}; --sh:{shadow};">
        <div class="frame">
          <div class="num">{num}</div>
          {art}
          <div class="name">{name}</div>
        </div>
        <p class="tag">{tag}</p>
      </a>"""


def _index_css() -> str:
    t = theme
    return f"""
    html, body {{
      background:
        repeating-linear-gradient(45deg, rgba(0,0,0,0.09) 0 2px, transparent 2px 14px),
        {t.ADOBE_TERRACOTTA};
    }}
    .hq-hero {{ text-align: center; padding: 18px 0 6px; }}
    .hq-hero h1 {{
      font-family: {t.FONT_WESTERN}; font-weight: 400;
      font-size: clamp(2.6rem, 9vw, 5rem); line-height: 1;
      color: {t.LOTERIA_CREAM}; text-shadow: 4px 4px 0 {t.LOTERIA_INK};
    }}
    .hq-hero .sub {{
      font-family: {t.FONT_TYPE}; font-weight: 700; color: {t.MARIGOLD};
      font-size: clamp(0.75rem, 2.2vw, 0.95rem); letter-spacing: 0.2em; text-transform: uppercase;
      margin-top: 12px;
    }}
    .hq-hero .season {{
      font-family: {t.FONT_TYPE}; font-weight: 700; color: {t.LOTERIA_CREAM};
      font-size: clamp(0.7rem, 2vw, 0.85rem); letter-spacing: 0.3em; text-transform: uppercase;
      margin-top: 6px; opacity: 0.85;
    }}

    .scoreboard {{
      display: grid; grid-template-columns: repeat(4, 1fr);
      background: {t.FROST_BANK_FLOOR}; border: 4px solid {t.LOTERIA_INK};
      outline: 3px solid {t.LOTERIA_CREAM}; outline-offset: -9px;
      margin: 30px auto 24px; max-width: 980px; padding: 14px 10px;
      box-shadow: 8px 8px 0 {t.LOTERIA_INK};
    }}
    .scoreboard > div {{ text-align: center; padding: 6px 8px; }}
    .scoreboard > div + div {{ border-left: 2px dashed {t.COURT_LINE}; }}
    .scoreboard .k {{
      font-family: {t.FONT_HEADING}; font-weight: 600; font-size: 1rem; line-height: 1;
      letter-spacing: 0.2em; text-transform: uppercase; color: {t.SPURS_SILVER};
    }}
    .scoreboard .v {{
      font-family: {t.FONT_LED}; font-size: clamp(2rem, 5vw, 2.8rem); line-height: 1.05;
      color: {t.FIESTA_ORANGE}; text-shadow: 0 0 14px rgba(255, 130, 0, 0.5);
    }}
    .scoreboard a.recap-link {{display:block;text-decoration:none}}
    .scoreboard a.recap-link:hover .v {{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.08em}}
    .scoreboard .d strong {{color:{t.MARIGOLD};font-weight:400}}
    .scoreboard .v.W {{ color: {t.FIESTA_TEAL}; text-shadow: 0 0 14px rgba(0, 178, 169, 0.5); }}
    .scoreboard .v.L {{ color: {t.FIESTA_FUSCHIA}; text-shadow: 0 0 14px rgba(239, 66, 111, 0.5); }}
    .scoreboard .v.top {{
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px;
      font-size: clamp(1rem, 2.7vw, 1.6rem); overflow-wrap: anywhere;
    }}
    .scoreboard .v.top a.player-link {{ border-bottom: none; }}
    .scoreboard .sep {{ color: {t.COURT_LINE}; margin: 0 0.25em; text-shadow: none; }}
    .scoreboard .d {{ font-family: {t.FONT_MONO}; font-size: 0.78rem; color: {t.TEXT_MUTED}; text-wrap: balance; }}
    .scoreboard .d span {{ white-space: nowrap; }}

    .game-strip {{
      display: flex; align-items: center; flex-wrap: wrap; gap: 10px 18px;
      max-width: 980px; margin: 0 auto 36px; padding: 14px 18px;
      background: {t.LOTERIA_CREAM}; color: {t.LOTERIA_INK}; border: 3px solid {t.LOTERIA_INK};
      box-shadow: 5px 5px 0 {t.LOTERIA_INK}; text-decoration: none;
      font-family: {t.FONT_TYPE}; font-size: 0.85rem;
    }}
    .game-strip:hover, .game-strip:focus-visible {{ outline: 3px solid {t.MARIGOLD}; outline-offset: 3px; }}
    .game-strip .game-label {{ background: {t.MARIGOLD}; padding: 4px 8px; font-weight: 700; text-transform: uppercase; }}
    .game-strip .game-teams {{ font-family: {t.FONT_HEADING}; font-size: 1.65rem; font-weight: 700; line-height: 1; }}
    .game-strip .game-link {{ margin-left: auto; font-weight: 700; white-space: nowrap; }}

    .deck {{
      display: grid; gap: clamp(16px, 2.4vw, 28px);
      grid-template-columns: repeat(var(--per-row), minmax(0, 1fr));
      max-width: calc(var(--per-row) * 270px); margin: 0 auto;
    }}
    .loteria {{ text-decoration: none; color: inherit; display: block; }}
    @media (max-width: 1100px) {{
      .deck {{ grid-template-columns: repeat(3, minmax(0, 1fr)); max-width: 820px; }}
    }}
    .loteria .frame {{
      background: {t.LOTERIA_CREAM}; color: {t.LOTERIA_INK};
      border: 6px solid {t.LOTERIA_INK}; outline: 3px solid {t.LOTERIA_CREAM};
      padding: 10px; aspect-ratio: 5 / 7; display: flex; flex-direction: column;
      transition: transform 0.15s ease, box-shadow 0.15s ease;
    }}
    .loteria:hover .frame, .loteria:focus-visible .frame {{
      transform: translate(-3px, -3px) rotate(-1deg);
      box-shadow: 10px 10px 0 {t.LOTERIA_INK};
    }}
    .loteria .num {{ font-family: {t.FONT_TYPE}; font-weight: 700; font-size: 1.15rem; line-height: 1; }}
    .loteria .art {{
      flex: 1; margin: 8px 0; border: 3px solid {t.LOTERIA_INK};
      background:
        repeating-conic-gradient(from 0deg at 50% 55%, rgba(255,255,255,0.13) 0 7.5deg, transparent 7.5deg 15deg),
        var(--c);
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px;
      color: var(--ink);
    }}
    .loteria .art.season-art {{position:relative}}
    .season-art svg {{position:absolute;inset:0;width:100%;height:100%}}
    .loteria .art.has-img {{
      position: relative; overflow: hidden; display: block; background: var(--c);
    }}
    .loteria .art.has-img > img {{
      position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover;
      transition: transform 0.25s ease;
    }}
    .loteria .art.emblem-art > img {{
      width: 65%; aspect-ratio: 1; object-fit: cover; border-radius: 50%;
      border: 3px solid {t.LOTERIA_CREAM}; outline: 2px solid {t.LOTERIA_INK};
      box-shadow: 4px 4px 0 {t.LOTERIA_INK}; margin-bottom: 10px;
    }}
    .loteria .cup-card-art {{ background: {t.LOTERIA_CREAM}; gap: 0; min-height: 0; overflow: hidden; }}
    .cup-card-art figure {{ position: relative; width: 100%; margin: 0; }}
    .cup-card-art img {{ display: block; width: 100%; height: auto; aspect-ratio: 1; object-fit: contain; }}
    .cup-card-art figcaption {{ position: absolute; top: 93%; transform: translateY(-50%); left: 25%; right: 25%; text-align: center;
      color: {t.LOTERIA_INK}; font: clamp(.65rem, 1.6vw, 1.3rem)/1.1 {t.FONT_WESTERN}; }}
    .loteria:hover .art.has-img > img {{ transform: scale(1.04); }}
    .loteria .medallion {{
      position: absolute; top: 8px; width: 42%; aspect-ratio: 1;
      border-radius: 50%; background: {t.LOTERIA_INK}; color: {t.LOTERIA_CREAM};
      border: 3px solid {t.LOTERIA_CREAM}; outline: 2px solid {t.LOTERIA_INK};
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px;
      box-shadow: 3px 3px 0 rgba(0, 0, 0, 0.35);
    }}
    .loteria .medallion.left  {{ left: 8px;  transform: rotate(-7deg); }}
    .loteria .medallion.right {{ right: 8px; transform: rotate(7deg); }}
    .loteria .medallion.top {{ left: 50%; transform: translateX(-50%) rotate(-4deg); }}
    .loteria .medallion.bottom {{ left: 50%; top: auto; bottom: 8px; transform: translateX(-50%) rotate(3deg); }}
    .loteria .medallion.tablet {{ left: 67%; top: 76%; transform: translate(-50%, -50%) rotate(-6deg); }}
    .loteria .medallions.stack-right {{
      position: absolute; right: 7px; bottom: 7px; top: 22%; width: 25%;
      display: flex; flex-direction: column; justify-content: flex-end; gap: 6px;
    }}
    .loteria .medallion.mini {{ position: static; width: 100%; border-width: 2px; gap: 0; }}
    .loteria .medallion.mini:nth-child(odd)  {{ transform: rotate(-5deg); }}
    .loteria .medallion.mini:nth-child(even) {{ transform: rotate(5deg); }}
    .loteria .medallion.mini .stat {{ font-size: clamp(0.85rem, 1.5vw, 1.05rem); }}
    .loteria .medallion.mini .caption {{ font-size: 0.5rem; letter-spacing: 0.08em; }}
    .loteria .medallion.photo {{ padding: 0; overflow: visible; }}
    .loteria .medallion.photo img {{ position: static; width: 100%; height: 100%; border-radius: 50%; object-fit: cover; }}
    .loteria .medallion.photo .ribbon {{
      position: absolute; left: 50%; bottom: -10px; transform: translateX(-50%); white-space: nowrap;
      background: {t.LOTERIA_INK}; border: 2px solid {t.LOTERIA_CREAM}; padding: 2px 8px;
      display: flex; align-items: baseline; gap: 6px;
    }}
    .loteria .medallion.photo .ribbon .stat {{ font-size: 0.95rem; text-shadow: none; }}
    .loteria .medallion.center {{ left: 50%; top: 44%; transform: translate(-50%, -50%) rotate(-4deg); }}
    .loteria .medallion .stat {{
      font-size: clamp(1.3rem, 2.6vw, 1.75rem); text-shadow: 2px 2px 0 var(--c);
    }}
    .loteria .medallion .caption {{
      background: none; padding: 0; font-size: 0.55rem; letter-spacing: 0.1em;
      max-width: 86%; text-align: center; line-height: 1.15;
    }}
    .loteria .stat {{
      font-family: {t.FONT_SLAB}; font-size: clamp(2.6rem, 6vw, 3.6rem); line-height: 1;
      text-shadow: 3px 3px 0 var(--sh);
    }}
    .loteria .stat.long  {{ font-size: clamp(1.9rem, 4.2vw, 2.6rem); }}
    .loteria .stat.xlong {{ font-size: clamp(1.4rem, 3vw, 1.9rem); }}
    .loteria .medallion .stat.long  {{ font-size: clamp(0.95rem, 1.8vw, 1.2rem); }}
    .loteria .medallion .stat.xlong {{ font-size: clamp(0.75rem, 1.4vw, 0.95rem); }}
    .loteria .caption {{
      font-family: {t.FONT_TYPE}; font-weight: 700; font-size: 0.78rem;
      letter-spacing: 0.16em; text-transform: uppercase;
      background: {t.LOTERIA_INK}; color: {t.LOTERIA_CREAM}; padding: 3px 8px;
    }}
    .loteria .name {{
      font-family: {t.FONT_WESTERN}; font-size: clamp(1.3rem, 3vw, 1.65rem); line-height: 1.1;
      text-align: center; border-top: 3px solid {t.LOTERIA_INK}; padding-top: 8px;
    }}
    .loteria .tag {{
      font-family: {t.FONT_HEADING}; font-weight: 600; font-size: 1.3rem; line-height: 1;
      letter-spacing: 0.16em; text-transform: uppercase; text-align: center;
      color: {t.MARIGOLD}; margin-top: 14px; text-shadow: 2px 2px 0 {t.LOTERIA_INK};
    }}
    footer {{ color: {t.LOTERIA_CREAM}; }}
    footer .credit {{ color: {t.LOTERIA_CREAM}; }}
    .alamo-footer-seal .alamo-icon-svg {{ color: {t.LOTERIA_CREAM}; }}

    @media (max-width: 640px) {{
      .deck {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
      .loteria .frame {{ border-width: 4px; padding: 6px; }}
      .loteria .stat {{ font-size: 2.2rem; text-shadow: 2px 2px 0 var(--sh); }}
      .loteria .stat.long {{ font-size: 1.6rem; }}
      .loteria .stat.xlong {{ font-size: 1.15rem; }}
      .loteria .medallion {{ border-width: 2px; }}
      .loteria .medallion.left, .loteria .medallion.right, .loteria .medallion.top {{ top: 5px; }}
      .loteria .medallion.bottom {{ bottom: 5px; }}
      .loteria .medallions.stack-right {{ right: 4px; bottom: 4px; gap: 4px; width: 27%; }}
      .loteria .medallion.mini .stat {{ font-size: 0.68rem; }}
      .loteria .medallion.mini .caption {{ font-size: 0.36rem; }}
      .loteria .medallion .stat {{ font-size: 1.05rem; text-shadow: 1px 1px 0 var(--c); }}
      .loteria .medallion .stat.long {{ font-size: 0.8rem; }}
      .loteria .medallion .stat.xlong {{ font-size: 0.62rem; }}
      .loteria .medallion .caption {{ font-size: 0.42rem; letter-spacing: 0.04em; }}
      .loteria .medallion.left {{ left: 5px; }}
      .loteria .medallion.right {{ right: 5px; }}
      .loteria .caption {{ font-size: 0.6rem; letter-spacing: 0.08em; padding: 2px 5px; }}
      .loteria .name {{ font-size: 1.05rem; padding-top: 5px; }}
      .loteria .tag {{ font-size: 1.05rem; letter-spacing: 0.1em; margin-top: 10px; }}
      .scoreboard {{ grid-template-columns: repeat(2, 1fr); row-gap: 10px; }}
      .scoreboard > div:nth-child(3) {{ border-left: none; }}
    }}
    """


def build_index_page(
    games: pd.DataFrame,
    player_logs: pd.DataFrame,
    season: int = SEASON,
    team_abbr: str = TEAM_ABBR,
    output_path: Path | None = None,
    cup_data: dict | None = None,
    standing: dict | None = None,
) -> Path:
    """Build and write the La Tabla Spurs landing page."""
    if output_path is None:
        output_path = config.OUTPUT_DIR / "index.html"

    season_s = season_str(season)
    team_name = TEAMS[team_abbr.upper()]["name"]
    rec = season_record(games)
    record = f"{rec.get('wins', 0)}-{rec.get('losses', 0)}" if rec else "0-0"
    last = _last_game(games)
    streak = _streak(games)

    wemby = get_wemby_logs(player_logs)
    wemby = wemby[wemby["min"] > 0] if not wemby.empty else wemby
    stocks = stocks_distribution(wemby) if not wemby.empty else {}
    wemby_ppg = f"{wemby['pts'].mean():.1f}" if not wemby.empty else "0.0"
    wemby_rpg = f"{wemby['reb'].mean():.1f}" if not wemby.empty else "0.0"
    wemby_spg = f"{stocks.get('stocks_per_game', 0.0):.1f}"

    current_time = now_utc()
    nxt = next_game(load_schedule(season), team_abbr.upper(), current_time)
    game_strip = ""
    if nxt:
        opp_name = TEAMS[nxt["opponent"]]["name"].split()[-1]
        neutral = nxt.get("is_neutral", False)
        duelo_stat = f'{"vs." if neutral or nxt["is_home"] else "@"} {nxt["opponent"]}'
        duelo_caption = f'{nxt["tipoff_local"]:%a} {nxt["tipoff_local"]:%-I:%M %p}'
        duelo_tag = nxt.get("event_label") or f"Next up: {opp_name}"
        duelo_tip = f'{nxt["when"]}. Tale of the tape, form and players to watch.'
        home, away = ((team_abbr.upper(), nxt["opponent"]) if nxt["is_home"] else
                      (nxt["opponent"], team_abbr.upper()))
        game_label = ("In progress" if nxt["status"] == 2 else
                      "Tonight" if nxt["tipoff_local"].date() == current_time.astimezone(LOCAL_TZ).date() else "Next game")
        if game_label == "Tonight" and nxt["tipoff_local"].hour < 17:
            game_label = "Today"
        if nxt.get("is_cup_final"):
            game_label = "NBA Cup Final" + (" · In progress" if nxt["status"] == 2 else "")
        game_details = f'{nxt["tipoff_local"]:%-I:%M %p} CT'
        if game_label not in ("Tonight", "Today", "In progress"):
            game_details = f'{nxt["tipoff_local"]:%a, %b} {nxt["tipoff_local"].day} · {game_details}'
        matchup_text = f'{away} vs. {home}' if neutral else f'{away} at {home}'
        if neutral:
            game_details += f' · {escape(nxt["arena"])}{", " + escape(nxt["city"]) if nxt["city"] else ""}'
        game_strip = f"""<a class="game-strip" href="{theme.PAGES['matchup'][0]}">
      <span class="game-label">{game_label}</span>
      <span class="game-teams">{matchup_text}</span>
      <span class="game-details"><time datetime="{nxt['tipoff_local'].isoformat()}">{game_details}</time>{' &middot; ' + escape(nxt['tv']) if nxt['tv'] else ''}</span>
      <span class="game-link">Preview &rarr;</span>
    </a>"""
    else:
        duelo_stat, duelo_caption = "—", "Season complete"
        duelo_tag, duelo_tip = "Season complete", "Back with next season's schedule"
    n_players = player_logs.loc[player_logs["min"] > 0, "player_name"].nunique() if not player_logs.empty else 0
    history = season_game_honors(games, player_logs)
    latest = history[0] if history else {}
    potg = latest.get("player_of_the_game")

    rodeo = rodeo_split_metrics(segment_rodeo_games(games)) if not games.empty else {}
    active_rrt = rodeo.get("Active RRT", {}) if isinstance(rodeo, dict) else {}
    rodeo_stat, rodeo_caption = (
        (active_rrt["record"], "Rodeo record") if active_rrt.get("games") else ("FEB", "Hits the road")
    )

    splits = (f"<span>Home {rec.get('home_w', 0)}-{rec.get('home_l', 0)}</span> &middot; "
              f"<span>Road {rec.get('away_w', 0)}-{rec.get('away_l', 0)}</span>"
              if rec else "No games yet")
    player_line = (" &middot; ".join(f"<span>{escape(stat)}</span>" for stat in potg["line"].split(" · "))
                   if potg else "last game")
    standing_detail = f'<div class="d">{escape(standing["label"])}</div>' if standing else ""
    last_v = f'{last["result"]} {last["score"]}' if last else "—"
    last_d = f'{last["matchup"]} &middot; {last["date"]}' if last else "No games yet"
    last_score = f'<div class="v {last.get("result", "")}">{last_v}</div><div class="d">{last_d}</div>'
    if last:
        last_score = recap_link(last["game"], last_score + '<div class="d"><strong>Recap →</strong></div>')
    pages = theme.PAGES
    cup_record = cup_data["record"]["record"] if cup_data and cup_data["route"] else "—"
    championship = cup_data.get("championship") if cup_data else None
    cup_tag = "Cup champions" if championship and championship.get("winner") == team_abbr.upper() else "The Cup run"
    if (championship and championship.get("status") == "Final"
            and team_abbr.upper() in (championship["away"], championship["home"])
            and championship.get("winner") != team_abbr.upper()):
        cup_tag = "NBA Cup runners-up"
    trio = guard_splits(games, player_logs).get("HCF", [])
    trio_wins = sum(g["game"]["result"] == "W" for g in trio)
    rank = "—"
    if standing and "conference_rank_by_win_pct" in standing:
        rank = ("T" if standing.get("conference_tied") else "#") + str(standing["conference_rank_by_win_pct"])
    deck = [
        ("dashboard", _card(1, "tablero", "El Tablero", pages["dashboard"][0], theme.FIESTA_TEAL, theme.LOTERIA_CREAM,
              record, "Record", "The season so far", "Results, four factors, best duos and close games")),
        ("wemby", _card(2, "alien", "El Alien", pages["wemby"][0], theme.FIESTA_FUSCHIA, theme.LOTERIA_CREAM,
              wemby_spg, "Stocks / game", "Wemby's lab", "Wemby's points, boards, blocks and steals",
              badges=[(wemby_ppg, "PTS"), (wemby_rpg, "REB"), (wemby_spg, "STOCKS")])),
        ("valiente", _card(7, "valiente", "El Valiente", pages["dashboard"][0] + "#spotlight",
              theme.ADOBE_TERRACOTTA, theme.LOTERIA_CREAM,
              escape(potg["last_name"]) if potg else "—", "Last game", "Player of the Game",
              f"Last game's top Game Score: {potg['player_name']} ({potg['game_score']})"
              if potg else "Player of the Game appears after a completed box score",
              medallion_img=avatar_src(potg["player_name"]) if potg else None)),
        ("calendar", _card(9, "calendario", "El Calendario", pages["calendar"][0], theme.FIESTA_TEAL, theme.LOTERIA_INK,
              f"{rec.get('games_played',0)} / 82", "Games played", "Schedule &amp; recaps", "Dates, times, TV and El Resumen for every final")),
        ("trio", _card(10, "tres", "Los Tres", pages["trio"][0], theme.ADOBE_TERRACOTTA, theme.LOTERIA_CREAM,
              f"{trio_wins}–{len(trio)-trio_wins}", "All three", "The Slash Bros", "Harper, Castle and Fox by game and combination")),
        ("race", _card(11, "carrera", "La Carrera", pages["race"][0], theme.FIESTA_ORANGE, theme.LOTERIA_INK,
              rank, "West rank", "Race for the West", "Standings, play-in line and remaining schedules")),
        ("rodeo", _card(3, "rodeo", "El Rodeo", pages["rodeo"][0], theme.FIESTA_ORANGE, theme.LOTERIA_CREAM,
              rodeo_stat, rodeo_caption, "The road trip", "The February Rodeo Road Trip vs. the title-era trips")),
        ("roster", _card(4, "baraja", "La Baraja", pages["roster"][0], theme.LOTERIA_INK, theme.LOTERIA_CREAM,
              str(n_players), "Players used", "The roster", "Every player, his emblem and his season")),
        ("cup", _card(8, "copa", "La Copa", pages["cup"][0], theme.FIESTA_TEAL, theme.LOTERIA_INK,
              cup_record, "Cup record", cup_tag, "The tournament path, knockout bracket and Cup-only player leaders")),
        ("matchup", _card(5, "duelo", "El Duelo", pages["matchup"][0], theme.MARIGOLD, theme.LOTERIA_INK,
              duelo_stat, duelo_caption, duelo_tag, duelo_tip)),
        ("board", _card(6, "mercado", "El Mercado", pages["board"][0], theme.SPURS_SILVER, theme.LOTERIA_INK,
              "O/U", "Prop board", "Prop hit rates", "Hit rates vs. last season's lines. Not betting advice.")),
    ]
    featured = [card for slug, card in deck if slug not in theme.PAGES or theme.is_featured(slug)]
    cards = "".join(featured)
    per_row = 3 if len(featured) == 9 else min(len(featured), 5)

    description = (
        f"{team_name} {season_s}: {record}. Who's playing well, the rotation "
        f"and close games, rebuilt after every game."
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>La Tabla Spurs — San Antonio Spurs Analytics</title>
  {theme.FAVICON_LINK}
  {theme.share_meta("La Tabla Spurs — San Antonio Spurs Analytics", description, "site")}
  {theme.FONTS_LINK}
  <style>
{theme.page_css()}
{_index_css()}
  </style>
</head>
<body>
  <div class="sarape-band" aria-hidden="true"></div>
  <div class="page">
    <section class="hq-hero">
      <img src="img/la_tabla_gsg_logo_card_only.png" alt="La Tabla Spurs GSG card logo" width="220" height="293" style="display:block;margin:0 auto 16px;max-width:100%;height:auto;">
      <h1>La Tabla Spurs</h1>
      <div class="sub">&#9733; Putting hammer to stone since 2024 &#9733;</div>
      <div class="season">{season_s} season</div>
    </section>

    <section class="scoreboard" aria-label="Season at a glance">
      <div><div class="k">Record</div><div class="v">{record}</div>{standing_detail}<div class="d">{splits}</div></div>
      <div><div class="k">Last game</div>{last_score}</div>
      <div><div class="k">Streak</div><div class="v {streak[:1]}">{streak}</div><div class="d">current run</div></div>
      <div><div class="k">El Valiente</div><div class="v top">{(avatar_html(potg["player_name"], "md") + player_link(potg["player_name"], potg["last_name"])) if potg else "—"}</div><div class="d">{player_line}</div></div>
    </section>

    {game_strip}
    <main class="deck" style="--per-row:{per_row};">
      {cards}
    </main>
    {theme.page_footer()}
  </div>
</body>
</html>
"""
    output_path.write_text(html, encoding="utf-8")
    return output_path
