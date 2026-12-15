# NBA Cup page sprint — December 9–11, 2026

Status: MVP published December 10, 2026. Championship wrap completed December 15.
C1–C4 are complete: the page, full bracket, Cup leaders, La Copa art,
homepage/nav integration, JSON export and social preview build through the
existing pipeline. Championship ingestion and result rendering are implemented
and tested; C5 now includes the actual 84–94 loss to Boston, a 5–2 Cup finish and
all seven reconciled Cup boxscores. The regular-season record is 21–5 after the
Clippers win; the championship remains isolated from those totals. Original effort
estimates and acceptance criteria are retained below as the sprint record.

## Supplied La Copa artwork

The supplied master is `assets/incoming/la_copa.jpeg` (2048 × 2048), retained
locally and ignored by Git. The prepared site asset is
`docs/img/loteria/copa.webp` (960 × 960, WebP quality 82). It preserves the full
square composition, cream frame and blank title area.

Use this asset for the C2 hero and C3 homepage card, and as the source for a
composed social preview. Preserve the trophy and frame with `object-fit: contain`;
add the "La Copa" title as HTML text. The hero, homepage card and composed social
preview now use this asset. The homepage card's blank label carries the Cup
record; the card title remains in the surrounding HTML frame.

## Outcome and scope

Give a Spurs fan one page that answers: when is the final, how did we get here,
who has driven the Cup run, and what happens next? Publish `docs/nba_cup.html`
through the existing Python build and GitHub Pages deployment. Keep the current
La Tabla Spurs branding, navigation, player links and mobile layout.

MVP reading order:

1. **Championship:** Spurs vs. Celtics, Friday December 11, 7 PM CT, Hinkle
   Fieldhouse, Indianapolis, Prime Video. Label it neutral-site and keep the
   existing `matchup.html` as the detailed final preview.
2. **Road to the final:** four group games, Dallas quarterfinal, Memphis
   semifinal and the championship. Show stage, Central date/time, opponent,
   final score or scheduled status, and a link to the official game page.
3. **Knockout bracket:** all eight qualifying teams, results and advancement.
   Use a readable list of rounds on phones; teams advance only after a verified
   final. Do not render scheduled 0–0 games as results.
4. **Cup performers:** Spurs Cup-only points, rebounds, assists, blocks and
   Game Score leaders. Show appearances and a small-sample note. Reuse cached
   player logs, avatar registrations and player-page links.
5. **How the Cup works and sources:** concise format, qualification, single
   elimination, neutral championship and the regular-season exception. Display
   data freshness, link official sources and avoid claiming live scores.

After the championship, replace the preview hero with the verified result and
Cup-specific honors. Keep the route available as an archive.

## Verified starting point

The Spurs are 20–5 after the 109–91 December 8 win at Memphis, following a
129–122 quarterfinal win at Dallas. Their Cup group record was 3–1; the six
completed Cup games give them a 5–1 tournament record before the championship.
Do not confuse either Cup record with their regular-season record.

| Stage | NBA game ID | Central date | Spurs result |
| --- | --- | --- | --- |
| West Group C at Sacramento | `0022600033` | November 6 | W 124–109 |
| West Group C vs. Golden State | `0022600040` | November 13 | W 123–85 |
| West Group C at Portland | `0022600063` | November 25 | L 111–116 |
| West Group C vs. Lakers | `0022600071` | November 27 | W 99–96 |
| West quarterfinal at Dallas | `0022601203` | December 4 | W 129–122 |
| West semifinal at Memphis | `0022601230` | December 8 | W 109–91 |
| Championship vs. Boston | `0062600001` | December 11 | Scheduled, 7 PM CT |

This table is a reviewed planning snapshot. Implement the page from the official
cached schedule and boxscores, not a second handwritten list of results.

## Work already completed in the refresh

- Refreshed regular-season games, player logs, league ratings, Boston player
  stats and the NBA schedule; rebuilt the existing pages and share images.
- `data/schedule.py` retains `002` games and the `006` championship, with event
  labels and `is_neutral`. Existing next-game callers now select Friday's final.
- Homepage, matchup, props and share image recognize the final. The projection
  gives neither designated team a home-court advantage. Neutral props show no
  home/road split. Friday's editorial notes are keyed to `0062600001`.
- The championship is still outside the regular-season game/player caches.
  A separate Cup final ingestion path remains part of the sprint.

## Backlog and delivery order

Implementation and checks: Codex. Cory authorized building and pushing the page
to production. No social posts, outreach or future automation are part of this
release.

| Priority / task | Concrete change | Estimate | Acceptance |
| --- | --- | --- | --- |
| P0 C1 — Cup data and isolation | Add `data/nba_cup.py` and `analysis/nba_cup.py`; retain schedule `gameSubtype`; identify Cup stages from official event metadata; join the six completed Spurs Cup IDs to regular-season logs; create a separate, idempotent championship boxscore cache using `NBAClient`. | 2–3 h | Correct 3–1 group and 5–1 overall records; no duplicate games; DNPs excluded from appearances; missing or unfinished boxes remain unavailable. Final data never enters regular-season totals. |
| P0 C2 — Cup page | Build `viz/nba_cup_viz.py` in the MVP reading order, including the full knockout bracket and Cup-only player leaders. Reuse the theme and existing avatars; allow empty-data and stale-cache states. | 2–3 h | Mobile and desktop show the final date, neutral venue and channel, all six prior results and only confirmed advancement. Scheduled final is not presented as a loss or 0–0 draw. |
| P0 C3 — Build and discovery | Register `cup` / `nba_cup.html` in `viz/theme.py`; build through `pipeline.py`; export `docs/data/nba_cup.json`; add one featured "La Copa" homepage card using the current theme. Feature the nav/card October 15–December 20 and keep the page buildable year-round. | 1–2 h | Navigation tests pass; every published link resolves; historical builds use `theme.page_path`; cache-only rebuilds work without a network connection and regenerate the Cup page. |
| P0 C4 — Verify and publish | Add focused Cup regressions, run the complete suite, reconcile Cup totals to source boxscores, inspect phone/desktop rendering when browser tools are available, and publish via the current GitHub Pages process. | 1–2 h | Final isolated from season stats; bracket/status checks pass; no stale availability or broken assets; production shows the exact tested build. Record any unavailable visual QA. |
| P1 C5 — Championship wrap | After a verified final, refresh the separate Cup boxscore, render result and Cup-specific honors, and preserve the page as an archive. | 1 h | Cup record and leaders include the final once; season record and player averages do not change because of it; next-game preview advances to the next scheduled game. |

Suggested sequence: finish C1 and C2 on December 9; C3, C4 and MVP publication
on December 10. Before tipoff on December 11, review the official schedule and
availability and refresh the game-scoped notes. C5 follows the final on December
11 or 12. These are proposed work checkpoints, not newly created timers.

## Data and implementation contracts

- Group games, quarterfinals and semifinals count toward the regular season.
  The `006` championship does not. Keep its traditional/advanced/player tables
  under distinct `cup_final_*` cache keys with their own validation; do not append
  them to `games_1610612759_2026.parquet` or the regular player log.
- Add regression coverage showing that a completed championship changes the Cup
  result, tournament record and Cup leaders while regular-season wins/losses,
  streak, season honors and player averages remain identical.
- Read championship statistics through `NBAClient` with the existing headers,
  throttling and retry policy. Require a final status and valid traditional
  boxscore; preserve the previous valid cache on failed or incomplete retries.
  Keep missing advanced metrics null. Do not manufacture zeros for missing data.
- Use schedule event labels and subtype to classify tournament games, not a
  December date filter. Store NBA IDs and deduplicate by game/player key.
- Keep Cup group totals separate from knockout totals. If group standings and
  tie-break rankings lack a verified source, show the Spurs' actual qualification
  route and record rather than reconstructing a speculative ranking.
- Cup leaders use played appearances and state whether they include the final.
  Missing player logs must be disclosed, even when the final team score is known.
- Schedule home/away designations do not imply home-court advantage at Hinkle.
  Use neutral-site language and no home/road prop sample for the championship.
- Availability and editorial notes remain keyed to the exact game. Harper and
  Johnson leaving the semifinal does not establish their final availability.
- The existing scheduled master workflow rebuilds caches without refreshing
  remote data; the older workflow still targets 2025. For this sprint, use the
  documented manual `pipeline.py --team SAS --season 2026 --refresh` path before
  publishing. Scheduling changes are outside this sprint.

## Definition of done and scope limits

MVP is done when the page is discoverable from the homepage/nav, rebuilds from
cached inputs, contains the verified tournament path and bracket, provides
Cup-only player context, and has a verified production deployment before tipoff.
Test scheduled, in-progress, final, missing-boxscore, stale-cache, neutral-site
and next-season cases. Match page registry order and seasonal visibility tests.

Keep betting odds, live possession tracking, a new hosting platform, external
analytics, account features and historical multi-year Cup comparisons out of the
MVP. Use the supplied La Copa artwork and existing player emblems. Before C5 is
completed, label the championship as scheduled/in progress
or result-only when its full boxscore is unavailable.

## Official references

- [NBA season schedule feed](https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json)
  — game IDs, stage labels, neutral status, arena, tipoff and broadcast.
- [December 8 semifinal](https://www.nba.com/game/0022601230) and
  [December 11 championship](https://www.nba.com/game/0062600001).
- [NBA Cup schedule](https://www.nba.com/news/emirates-nba-cup-key-dates-schedule)
  and [format FAQ](https://www.nba.com/news/nba-cup-frequently-asked-questions).
- [Official semifinal coverage](https://www.nba.com/news/emirates-nba-cup-live-updates-semifinals-december-8)
  — context for reviewing Harper and Johnson's final availability.
