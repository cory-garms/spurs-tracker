# La Tabla Spurs

La Tabla Spurs is a San Antonio Spurs analytics site at [porvida.corygarms.com](https://porvida.corygarms.com). Python fetches NBA statistics, caches Parquet snapshots, computes analytics, and generates HTML, JSON, and social preview images without an application server.

## Follow the season

- [El Calendario](https://porvida.corygarms.com/calendario.html) includes all regular-season dates, Central tip times, TV, travel and the separate Cup championship.
- **El Resumen** gives each final a permanent link, such as [Spurs at Brooklyn](https://porvida.corygarms.com/games/2026-12-23-brooklyn/). Open one from the home score, calendar, dashboard honors or a player game log. Game summaries use period scores and player totals. For an optional paragraph, add a plain-text string keyed by the NBA game ID in `data/recap_notes_2026.json`.
- [Los Tres](https://porvida.corygarms.com/los_tres.html) compares exact combinations of Harper, Castle and Fox who logged minutes in a game. Shooting percentages use pooled attempts. All stats cover the entire game, including separate shifts.
- [La Carrera](https://porvida.corygarms.com/carrera.html) ranks teams by winning percentage before tiebreakers and averages opponents’ current winning percentages across all remaining games.

## NBA Cup — La Copa

San Antonio finished the tournament 5–2, including an 84–94 championship loss to Boston.
The championship is excluded from regular-season records and player averages.

[La Copa](https://porvida.corygarms.com/nba_cup.html) follows the Spurs' tournament
path, full knockout bracket and Cup-only player leaders, with the supplied trophy
art and its own social preview. It is featured on the homepage and navigation
October 15–December 20; the page remains available as an archive afterward.
The [Cup sprint document](NBA_CUP_SPRINT.md) records the implementation and final
wrap requirements.

`pipeline.py --refresh` retains official Cup stage metadata and, after a verified
championship final, fetches a separate pair of `cup_final_*` Parquet caches.
Failed or incomplete boxscores preserve the previous valid snapshot. The Cup
page can show a verified team result before player stats are ready, with a
missing-boxscore notice. Regular-season caches never ingest `006` championship
games. The page, `docs/data/nba_cup.json` and its share image rebuild from caches
with `--skip-fetch`; the displayed schedule-check timestamp reflects the last
successful remote fetch.

## Current initiative: audience growth and sponsorship

The November 5–18, 2026 sprint combines systematic social distribution with
preparation for a paid sponsorship pilot this season. Start with
[the actionable two-week plan](marketing/sprint-2026-11-05.md) and
[the daily social calendar](marketing/social-calendar.md). Cory owns publishing,
Vercel analytics verification, and outreach; plans and drafts are not sent posts
or signed partnerships.

[The marketing workspace](marketing/README.md) contains the measurement guide,
scorecard, prospect tracker, media kit, outreach drafts, and brand reference.
Production analytics coverage is unverified: confirm Vercel measures the actual
GitHub Pages domain before citing audience or campaign results. Private contact
notes and exports belong in ignored `marketing/private/`, not this public repo.
No sponsorship or new analytics integration is live as part of this planning work.

## Setup

Use Python 3.10+ in an isolated environment:

```bash
python3 -m venv .spursEnv
source .spursEnv/bin/activate
python -m pip install -r requirements-dev.txt
```

Runtime dependencies are in `requirements.txt`; the development file also installs pytest and HTTP testing helpers. Optional PNG chart exports require Kaleido. An isolated environment avoids conflicts between system pandas and NumPy installations.

## Refresh and build

Defaults in `config.py` are SAS and **2026–27 regular season**. Season arguments use the starting year.

```bash
# Incremental game ingestion, league ratings, schedule, next-opponent stats,
# cache validation, JSON export, complete site, and social generator check.
python pipeline.py --team SAS --season 2026 --refresh

# Rebuild existing caches.
python pipeline.py --team SAS --season 2026 --skip-fetch

# Verify the season, refresh the list of upcoming tips and test the result.
python postgame.py verify
python -m pytest
```

The pipeline defaults to cached data. For the configured Spurs season, `--refresh` collects missing finals, rechecks the two most recent games and fills delayed ratings. It stops on incomplete scores. Opponent, roster and rating requests can fall back to the last valid data.

Individual entry points:

```bash
# Force a complete boxscore refetch and league ratings refresh.
python fetch.py --team SAS --season 2026 --refresh --league
python report.py --team SAS --season 2026
python viz_report.py --team SAS --season 2026 --open
python fetch.py --list-teams
```

`fetch.py` also supports `--preseason` and `--playoffs`. The master pipeline uses regular-season caches. `viz_report.py` supports `--history`, `--pace 2014 2016`, and optional `--png`; use the master pipeline for the complete landing page, roster/player pages, JSON, and share-image build.

## Site and architecture

The site includes a landing page, season dashboard, roster and individual player pages, Wemby Lab, Rodeo Road Trip splits, props, matchup previews, and data-driven notebook essays. Shared styling, navigation, small-sample notices, and seasonal page visibility live in `viz/theme.py`.

| Location | Responsibility |
| --- | --- |
| `config.py` | Team/season defaults, paths, request settings, public site URL |
| `client/` | NBA Stats HTTP client, browser headers, throttling, retries |
| `data/` | Ingestion, schemas, roster, league ratings, schedule, validation, export |
| `data/cache/` | Versioned current and historical Parquet snapshots |
| `analysis/` | Records, offense/defense, players, predictions, Four Factors, clutch, lineups, Spurs metrics |
| `viz/` | Plotly charts, HTML builders, theme, avatars, share images |
| `blog/`, `posts/` | Generated analytical essays and editorial source material |
| `marketing/` | Audience-growth sprint, social calendar, measurement, sponsor prospects and pitch drafts |
| `assets/` | Fonts and supporting visual assets |
| `docs/` | Generated static website, images, and JSON |
| `tests/` | Analysis, navigation, theme, pages, images, and schedule coverage |
| `pipeline.py` | Complete ingestion and site build orchestration |
| `fetch.py`, `report.py`, `viz_report.py`, `social.py` | Individual command-line tools |

Stats come from `stats.nba.com`; schedules come from `cdn.nba.com`. No API key is required. Statistics requests use browser headers, a 0.6-second delay, and retries. Cache names generally follow `{table}_{team_id}_{season}.parquet`; league ratings and schedules use season-only keys.

`docs/data/` contains predictions, Four Factors, roster pulse, clutch, and summary JSON. Cache validation checks readability, empty tables, critical columns, and critical nulls; it does not enforce full schema types. The pipeline requires PASS for every inspected cache in the selected season, including other teams' caches.

All 30 teams are registered for ingestion and basic reporting. Several specialized pages and JSON fields remain Spurs-specific. Current configured pages use stable filenames; historical or alternate-team registered pages receive team/season suffixes. See [CONFIGURE.md](CONFIGURE.md).

The homepage features the next game above the lotería cards, using the cached
schedule for the matchup, Central time, and TV channel. Matchup projections are
season-rating baselines without injury or lineup adjustments. Reviewed NBA injury
report snapshots live in `data/availability_{season}.json`, keyed by the exact
game ID with a report timestamp, source URL, and team/player statuses. Matchup and
props pages display that dated snapshot; confirmed absences are excluded from
players to watch and tonight's prop estimates. Questionable players keep their
status badges. Update snapshots from the official report before rebuilding;
they are not live feeds and cannot carry over to a different game.

Optional editorial "What to Watch" notes live in `data/pregame_{season}.json`.
Each entry is keyed by the exact game ID and names its team, so a matchup's
storylines do not carry into the next game or another team's preview. Keep these
notes separate from official availability reports. Starting fives should appear
only after confirmation; Players to Watch is a statistical ranking, not a lineup.

## Game honors

The **Player Spotlight** awards **El Valiente** (Player of the Game) to the highest
Game Score and **El Compinche** (Wingman) to the highest-ranked teammate in each
completed game. Ties go to minutes played, then player name. The dashboard's
**Season Honors** table records both honorees for every game, with stat lines,
Game Scores, and player links, at `dashboard.html#honor-roll`. Player pages tally
both awards. The landing page intentionally has no separate Compinche card or
season-honors link. Honors rebuild from cached box scores, including past games;
games with missing box scores appear without awards.

## Player emblems

Player artwork and Spanish emblem names are registered in `viz/avatars.py`.
Carter Bryant is **El Cobrador** and Tarris Reed Jr. is **El Oso**. Publish optimized
WebP avatars and circular chart PNGs under `docs/img/players/`; keep original art
local in the ignored `assets/incoming/` or `docs/img/players_src/` folders. The
existing `scripts/prep_art.py` handles asset preparation. Preserve player slugs
when replacing art so existing player-page links keep working.

## Automation and publishing

The landing page uses the transparent GSG card logo above its title. Default
social preview metadata points directly to `la_tabla_gsg_logo_with_banner.png`.
An optional composed version is available on a dark 1200 × 630 canvas. Published assets,
typography, and rebuild guidance are in [the brand reference](marketing/brand.md).
Game-specific previews remain available, but page metadata defaults to the site
banner. Edit source templates before rebuilding generated output.

[Spurs postgame and Pages](.github/workflows/pipeline.yml) publishes the verified `docs/` artifact directly through GitHub Actions. Keep the Pages source set to **GitHub Actions**. Pushes to `master` rebuild from versioned data. Use **Actions → Spurs postgame and Pages → Run workflow** on `master` with `refresh_remote` selected to check NBA data on demand.

The schedule checks a small list of UTC tip times every ten minutes. From 100 minutes to six hours after a scheduled tip, it requests NBA data while a final or advanced box score is pending. GitHub may delay scheduled runs. Two daily runs at 09:17 and 14:17 UTC catch late results, schedule changes, standings and corrections. The regular season uses NBA IDs beginning with `002`. The Cup final has a separate cache.

The live box score and schedule must agree on a final. Period scores, minutes, player scoring and plus/minus must reconcile. Verified finals can appear while advanced stats are still pending. The workflow tests the build and links before saving updated pages and data to `master`. The same run deploys to Pages. If a check fails, the previous site remains available. Review the failed Actions step and rerun after the feed settles. The workflow does not post to social channels.

See [handoff.md](handoff.md) for the latest session checkpoint and next-session
instructions. Its original blueprint and `SPURS_BLUEPRINT.md` retain historical
planning context; this README and the implementation describe the current workflow.
