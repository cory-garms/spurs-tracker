# La Tabla Spurs — Current Handoff

Updated December 23, 2026. Read the active initiative and checkpoint before the
historical material below.

## Brooklyn win and Christmas at the Garden — December 23

Pulled through `2bb20a4` and added six regular-season games, from Cleveland
through the **94–90 win at Brooklyn** (`0022600427`). San Antonio is **26–6,
W3**, 12–4 at home and 14–2 on the road. The NBA standings show the Spurs
first in the West and first in the league by winning percentage.

- Victor Wembanyama earned El Valiente with 25 points, 16 rebounds, two steals
  and two blocks (18.7 Game Score). Dylan Harper earned El Compinche with
  21 points, eight rebounds and two assists (14.8).
- The first NBA Stats query returned empty team statistics.
  The official traditional box score for periods 1–4 matched the
  [NBA live final](https://cdn.nba.com/static/json/liveData/boxscore/boxscore_0022600427.json)
  across all 12 Spurs who played. A second pass retrieved the NBA advanced
  box score for the full four quarters. Spurs pace was **94.0**, offensive
  rating **98.9**, defensive rating **96.8** and net rating **+2.2**.
  All 12 usage rates are in the cache. **All 32 games now have advanced
  stats.** The NBA season feed through December 23 shows a **+10.1** Spurs
  net rating. Kept the more recent Houston and Philadelphia records from
  NBA `leaguestandingsv3` while their league dashboard rows were behind.
- The Christmas preview covers the Knicks at Madison Square Garden, December 25
  at 11 a.m. CT (`0022600010`). The refreshed season baseline favors the
  Spurs by **4.1 points (63%)**. The coverage notice cleared automatically.
  No new injury or lineup information was added.
  The homepage now keeps each record and stat together on narrow screens.

All 23 caches passed validation and all 141 tests passed. Verified game scores,
player totals, minutes, plus/minus and honors for all 32 games, the separate
Cup final, six JSON datasets, both game share cards and 472 local links and
assets across 25 pages. Reviewed the homepage and preview in Chromium at
desktop and phone sizes. Publish through GitHub Pages from `master`.

## Cup final wrap, Clippers win and first place — December 15

Synced through `4c6723b`, then refreshed official NBA data. The December 13
**111–106 overtime home win over the Clippers** (`0022600353`) moves the Spurs
to **21–5, W4**, home **11–3**, road **10–2**. The complete league snapshot
confirms the **best record in the NBA and first in the West** by win percentage.
The December 11 **84–94 NBA Cup final loss to Boston** (`0062600001`) is now
fully cached, with its advanced metrics, in the separate championship tables.

- Clippers El Valiente: **Victor Wembanyama**, 46 PTS, 15 REB, 8 AST;
  Game Score **41.5**. El Compinche / Wingman and breakout: **Ja'Kobi Gillespie**,
  17 PTS, 5 STL, 2 AST; Game Score **19.8**.
- Cup final El Valiente: **Wembanyama**, 30 PTS, 14 REB, 1 STL;
  **23.1**. Wingman: **Devin Vassell**, 13 PTS, 6 REB, 3 AST; **10.0**.
  These honors and the final's boxscore contribute only to the Cup view.
- La Copa now explicitly says **NBA Cup runners-up**, with Boston's victory,
  a **5–2** overall Cup record, **3–1** group record, **2–1** knockouts and
  **+66** point difference. All **seven** Cup player boxes are complete and
  reconciled. The homepage card also says runners-up. Refreshed latest/next/Cup
  share images, player pages, season honors and all analytical JSON.
- Added a data-driven homepage label, **#1 in West · NBA-best record**, and
  standing context in `summary.json`. It uses exact W/(W+L), requires all 30
  teams and a Spurs W/L matching the season cache, and labels ties explicitly.
  Missing, incomplete or mismatched snapshots suppress the standing claim.
- Next: **at Cleveland, Tuesday December 15, 7 PM CT**, Rocket Arena,
  **NBC / Peacock**, game `0022600366`. Refreshed Cleveland player stats and
  added game-specific What to Watch notes on Wembanyama, Gillespie's disruption
  and containing Mitchell/Harden. No new injury snapshot or starting lineup is
  claimed. Archived Cup notes and injury reports do not carry into this game.
- Wembanyama's regular-season averages cover **24 played appearances across
  26 team games**. The Cup loss adds neither a regular-season loss nor a fifth
  game to the current four-game regular-season winning streak.

Validation: live refresh and cache-only builds passed; **22 caches valid**,
all **140 tests passed**. New standings tests cover sole leaders, ties,
nonleaders and incomplete/mismatched snapshots. Reconciled all 26 regular-season
player scoring totals and the isolated championship, unique game/player keys,
26 season-honors entries, actual Cup final result/honors/coverage, first place,
tonight's Cleveland preview and **471 local links/assets across 25 pages**.
`git diff --check` passed. Reviewed updated Chromium desktop/mobile homepage
captures and the Cup final page; files remain ignored under
`marketing/private/site-review/`. Publish through existing GitHub Pages from
`master`. The salary/payout comparison remains a discussed idea, not an
implemented or authorized part of this refresh.

## La Copa page implementation and production release — December 10

User explicitly authorized building the NBA Cup page and pushing it to
production. Synced through `03717b2`, preserving the supplied La Copa artwork
and preparation notes, then refreshed the official NBA schedule and statistics.
Spurs remain **20–5, W3**; Friday's championship is **vs. Boston, December 11,
7 PM CT, Hinkle Fieldhouse, Indianapolis, Prime Video** (`0062600001`).

- Added `nba_cup.html` / **La Copa**, with the final hero, the seven-game Spurs
  tournament route, all eight knockout teams and all seven bracket matchups,
  Cup-only player averages, latest Cup honors, sources and schedule freshness.
  Current Cup record **5–1**, group **3–1**, knockouts **2–0**, point difference
  **+76**. All six completed Spurs Cup boxes reconcile.
- The supplied master remains ignored at `assets/incoming/la_copa.jpeg`.
  Published art is the full square `img/loteria/copa.webp`, with HTML title on
  the hero and Cup record in the homepage card. Added a composed 1200 × 630
  `img/og/cup.png` preview used by the Cup page. Other page previews retain
  their configured branding.
- Registered `cup` in the page registry and homepage deck, featured October
  15–December 20, with an always-buildable archive route. Pipeline exports
  `data/nba_cup.json` and builds the page/share image from cached inputs.
  Historical/alternate builds use suffixed Cup HTML/JSON and site branding.
- New `data/nba_cup.py` selects Cup events by official labels/subtype and
  provides isolated `cup_final_games_*` / `cup_final_player_game_log_*` caches.
  After a verified championship final, the normal `--refresh` pipeline fetches
  its boxscores through `NBAClient`. Invalid/unfinished boxes preserve the
  previous valid snapshot. Missing advanced metrics stay null. Player points
  must reconcile before a snapshot is used. The regular-season fetcher rejects
  `006` games even if an upstream regular-season API includes them.
- New `analysis/nba_cup.py` separates group/knockout/overall records, removes
  DNPs and duplicate player keys, excludes incomplete player boxes as a whole,
  and shows a verified team result while disclosing pending player statistics.
  Championship result/honors rendering is implemented and tested; the actual
  postgame refresh waits for the real final. No future task or new schedule was
  created, and no social post was sent.

Validation: live refresh and cache-only rebuild passed; **19 caches valid**,
**6 JSON datasets**, **7 portals plus the landing page**. All **136 tests
passed**, including Cup classification, scheduled/live/final states, missing
boxes, idempotent final ingestion, failed retries, season-stat isolation,
neutral sites, archived seasons and seasonal navigation. Reconciled all
**25 season games**, every published Cup player average and **471 local
links/assets across 25 current pages**. `git diff --check` passed.

Reviewed Chromium desktop/mobile page screenshots and the social image. Browser
QA also confirmed the homepage Cup artwork loads at its correct proportions.
Screenshots and audit files remain ignored in `marketing/private/site-review/`.
Publication uses the existing GitHub Pages deployment from `master`.

Next postgame task: run `pipeline.py --team SAS --season 2026 --refresh` after
the verified championship final, review the Cup result and separate boxscore
coverage, then publish. The existing daily master workflow remains cache-only.

## Memphis semifinal win, Boston final preview and Cup sprint — December 9

Synced through `960c0d1`, then refreshed official NBA data for the December 4
**129–122 quarterfinal win at Dallas** (`0022601203`) and December 8
**109–91 semifinal win at Memphis** (`0022601230`). Spurs are **20–5, W3**,
home **10–3**, road **10–2**. Rebuilt all current pages, player honors,
analytical JSON and latest/next share images. Both games have official advanced
boxscores; no provisional override was needed.

- Memphis El Valiente: **Victor Wembanyama**, 35 PTS, 14 REB, 3 BLK;
  Game Score **25.2**. El Compinche / Wingman: **Stephon Castle**, 20 PTS,
  4 REB, 4 AST; Game Score **17.7**.
- Dallas El Valiente: **Wembanyama**, 40 PTS, 6 REB, 2 BLK; **31.7**.
  Wingman: **De'Aaron Fox**, 19 PTS, 13 AST, 10 REB; **24.6**.
- Next: **NBA Cup Final vs. Boston, Friday December 11, 7 PM CT**,
  **Hinkle Fieldhouse, Indianapolis**, **Prime Video**, game `0062600001`.
  Refreshed Boston player stats, league ratings and schedule. Neutral-site
  season baseline: Spurs by **1.4 / 55%**, without injury or lineup adjustments.
- Fixed the schedule filter, which previously discarded `006` Cup finals.
  It now retains championship events and official event/neutral-site metadata.
  Homepage, matchup, props and next-game share image recognize Friday's final.
  Neutral games use "vs." and no home-court projection adjustment; props do not
  substitute a home/road sample for a neutral venue. Regular-season game/player
  caches still contain only the 25 regular-season games.
- Added final-specific What to Watch notes on the defense, Tatum and checking
  availability. Harper and Johnson left the semifinal early per official NBA
  coverage; this is not a confirmed final absence or lineup. No new availability
  snapshot is claimed, and old reports/notes do not carry over.

The dedicated Cup page is **planned, not implemented**. Start the next feature
task with [NBA_CUP_SPRINT.md](NBA_CUP_SPRINT.md): C1 data/isolation, C2 Cup page,
C3 navigation/build/export and C4 validation/publication, targeting a December 10
MVP. C5 covers the final result and archive afterward. The plan includes verified
Cup game IDs, the 3–1 group / 5–1 overall Cup records, estimated effort,
acceptance checks and the separate championship-statistics contract. No future
automation, social publishing or workflow scheduling change is part of this work.

Validation: live refresh and cache-only rebuild passed, all **19 caches valid**;
all **122 tests passed**, including three new regressions for championship
selection/next-game advancement, neutral projections and rendering across the
existing pages. Checked all 25 player scoring totals against team scores, unique
game/player keys, both knockout finals and advanced stats, 20–5/W3, both honors,
Boston's time/venue/TV, game-scoped notes, championship exclusion from season
statistics and **410 local links/assets across 24 current pages**.
`git diff --check` passed. Inspected the regenerated final share image; browser
visual QA was unavailable. Publish through the existing GitHub Pages deployment
from `master`, preserving hosting and audience.

## Toronto postgame refresh and Dallas Cup preview — December 3

Synced through `a617654`, then refreshed official NBA data after the December 2
**120–109 home win over Toronto** (`0022600339`). Spurs are **18–5, W1**,
home **10–3**, road **8–2**. Rebuilt all current pages, player honors, analytical
JSON, and latest/next share images. Official boxscores include advanced metrics;
no provisional postgame override was needed.

- El Valiente: **Victor Wembanyama**, 34 PTS, 11 REB, 5 AST; Game Score **32.1**.
- El Compinche / Wingman: **Dylan Harper**, 31 PTS, 4 REB, 4 AST;
  Game Score **20.1**.
- Wembanyama returned after missing Milwaukee; his averages reflect
  **21 appearances across 23 team games**.
- Next: **at Dallas, Friday December 4, 8:30 PM CT**, American Airlines Center,
  **Prime Video**, game `0022601203`. This is an **NBA Cup West quarterfinal**.
  Refreshed Dallas player stats, league ratings and schedule. Season baseline:
  Spurs by **6.0 / 69%**, without injury or lineup adjustments.
- Added Dallas-specific What to Watch notes on taking the Toronto response into
  the Cup, Wembanyama and Harper sharing creation, and containing Cooper Flagg
  (24.6 PPG, 6.9 APG). Archived Toronto notes stay scoped to their original game.
  No new availability snapshot or confirmed starting lineup is claimed.

Validation: live refresh and full build passed with all **18 caches valid**;
all **119 tests passed**, then all **6 pregame tests passed** after the editorial
update and rebuild. Checked all 23 player scoring totals against team scores,
unique game/player keys, Toronto's final schedule entry and advanced stats,
18–5/W1, both honors, Dallas's date/time/TV and game-scoped notes, and
**402 local links/assets across 24 current pages**. `git diff --check` passed.
Browser visual review was not performed. Publication uses the existing GitHub
Pages deployment from `master`; hosting is unchanged and no social posts are sent.

## Milwaukee postgame refresh and Toronto preview — December 1

Synced through `4a62fe8`, then refreshed official NBA data after the November 30
**125–132 road loss at Milwaukee** (`0022600317`). Spurs are **17–5, L1**,
home **9–3**, road **8–2**. Rebuilt all current pages, player honors, analytical
JSON, and latest/next share images. The NBA boxscores include advanced metrics;
no provisional postgame override was needed.

- El Valiente: **Devin Vassell**, 17 PTS, 9 AST, 6 STL; Game Score **24.8**.
- El Compinche / Wingman: **Julian Champagnie**, 27 PTS, 5 REB, 4 AST;
  Game Score **22.7**. He also qualifies as the breakout performance.
- Wembanyama did not play in Milwaukee. His averages reflect **20 appearances
  across 22 team games**, without a zero-point game for this absence.
- Next: **Toronto at San Antonio, Wednesday December 2, 7:00 PM CT**, Frost
  Bank Center. Schedule TV: CWSA/DAZN-SAS and TSN/TSN+. Refreshed Toronto player
  stats, league ratings and schedule. Season baseline: Spurs by **7.6 / 74%**,
  without injury or lineup adjustments.
- Added Toronto-specific What to Watch notes on resetting the defense,
  Vassell's creation and disruption, and containing Scottie Barnes. The official
  **December 1, 9:15 AM ET** injury report lists **both teams not yet submitted**
  for TOR@SAS. No Toronto availability snapshot or confirmed lineup is claimed;
  Milwaukee absences are not carried into Wednesday's preview. Report source:
  https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-01_09_15AM.pdf

Validation: live refresh and full build passed with all **18 caches valid**;
all **119 tests passed**. Checked all 22 player scoring totals against team
scores, unique game/player keys, Milwaukee's final schedule entry and advanced
stats, 17–5/L1, both honors, Toronto's date/time and game-scoped notes, and
**433 local links/assets**. `git diff --check` passed. Browser visual review
was unavailable. Publication uses the existing GitHub Pages workflow from
`master`; this update does not change hosting or send social posts.

## Celtics postgame refresh — November 30

Refreshed official NBA data through the November 29 **126–105 home win over
Boston** (`0022600303`), including the November 27 **99–96 home win over the
Lakers** (`0022600071`). Record **17–4, W2**. Boston El Valiente is
**Victor Wembanyama: 40 PTS, 10 REB, 7 BLK**, Game Score **38.9**; this is his
sixth 40-point game in the season cache. El Compinche is **Dylan Harper:
21 PTS, 6 AST, 5 REB**, Game Score **20.2**.

Official Portland boxscores now replace the provisional cached figures, including
previously missing advanced metrics. `data/postgame_2026.json` remains an archived
snapshot of the earlier provisional source, not the current statistical source.
Rebuilt the homepage, dashboard, player pages, Wemby Lab, matchup and props pages,
analytics JSON, and latest/next share images. Next is **at Milwaukee, Monday
November 30, 7:00 PM CT**, Fiserv Forum; schedule TV: MY24 and DAZN-SAS.
No new injury report snapshot or confirmed starting lineup is claimed.

Validation: refresh/build passed, all **17 caches valid**, **119 tests passed**,
all 21 player scoring totals reconcile to team scores, unique game/player keys,
and homepage 17–4/W2/126–105/Wemby line checked. `git diff --check` passed.
Browser visual review was not performed. Changes are local and uncommitted;
no deployment. Existing source changes and social drafts are preserved.

## Portland postgame refresh — November 26

Rebuilt locally after the November 25 **111–116 loss at Portland**,
game `0022600063`. Record **15–4, L1**, road **8–1**. Wembanyama is El Valiente:
**44 PTS, 16 REB, 2 BLK**, Game Score **35.3**. Castle is El Compinche:
**20 PTS, 9 AST, 6 REB**, Game Score **14.5**.

NBA Stats was not ready: its game log had 109 points and no W/L, and both
boxscore endpoints returned empty team statistics. The initial pipeline accepted
that incomplete entry; it was corrected before completion. Final traditional
stats are provisionally sourced from ESPN event `401909325`; source URL, final
boxscore snapshot and limitations are in `data/postgame_2026.json`. Player IDs
were matched by exact existing names. ESPN minutes are rounded. Pace, ratings
and usage remain null, so advanced-metric averages do not yet include this game.
Incremental fetching retries rows missing advanced ratings and replaces recovered
rows. It now skips non-final game logs and missing traditional boxscores instead
of manufacturing a final with zero opponent points. Regression tests cover these
failure cases and preservation of a provisional final during a failed retry.

The NBA schedule still marked Portland live; corrected that game's cached status
and scores from the ESPN final. Next is **Lakers at Spurs, Friday November 27,
8:30 PM CT**, Frost Bank Center, Prime Video. Refreshed Lakers player stats and
rebuilt all current pages, honors, analytics JSON and latest/next share images.
No new availability snapshot is claimed. NBA league context may lag the final.
A future refresh should reconcile the NBA schedule and replace provisional stats.

Validation: all **16 caches valid**, **119 tests passed**, all 19 player-game
scoring totals reconcile to team scores, unique player keys, 15–4/8–1 records,
and Lakers next-game content checked. `git diff --check` passed. Browser visual
review was not performed. Changes remain local and uncommitted; no deployment.
Earlier social drafts and calendar edits are preserved.

## Two-game catch-up and Portland preview — November 24

Synced through `1692d89`, then refreshed official NBA data for both missed games:
the November 21 **114–91 home win over New Orleans** (`0022600278`) and the
November 23 **123–107 road win at Sacramento** (`0022600296`). Spurs are
**15–3, W3**, home **7–3**, road **8–0**. Rebuilt current pages, player honors,
analytical JSON and latest/next share images.

- Sacramento El Valiente: **Stephon Castle**, 28 PTS, 11 AST, 8 REB;
  Game Score **24.8**. El Compinche / Wingman: **Luke Kornet**, 18 PTS,
  11 REB, 3 AST; **20.0**.
- New Orleans El Valiente: **Victor Wembanyama**, 50 PTS, 18 REB, 5 BLK in
  the refreshed box score; **47.9**. Wingman: **Stephon Castle**, 19 PTS,
  6 AST, 3 REB; **15.7**. Both games appear in Season Honors.
- Wembanyama, Fox and Harper did not play at Sacramento. Wembanyama's log has
  **17 appearances across 18 team games**; the absence does not add a zero-point
  game to his averages.
- Next: **at Portland, Wednesday November 25, 9:00 PM CT**, Moda Center,
  **ESPN**. Refreshed Portland player stats, league ratings and schedule;
  season baseline is Spurs by **1.8 / 56%**, without injury or lineup adjustments.
- Added Portland-specific What to Watch notes on Castle's playmaking, rebounding,
  and checking the available rotation. The official **November 24, 10:00 AM ET**
  report lists **both teams not yet submitted for SAS@POR**. No Portland
  availability snapshot or confirmed starting lineup is claimed; historical
  absences do not carry into the next game.

Validation: live ingestion and the full build passed with all **15 caches valid**;
all **116 tests passed**. Checked both missed results, all 18 player scoring
totals against team scores, unique game/player keys, the 15–3/W3 record, both
games' honors, Wembanyama's 17 appearances, the Portland game time and notes,
and no carried-over availability or merge markers. `git diff --check` passed.

## Clippers postgame refresh and Pelicans preview — November 20

Synced through `6b82216`, then refreshed official NBA data after the November 19
**124–112 home win over the Clippers**, game `0022600273`. Spurs are **13–3,
W1**, home **6–3**, road **7–0**. Rebuilt current pages, player honors, analytical
JSON, and latest/next share images.

- El Valiente: **Victor Wembanyama**, 32 PTS, 11 REB, 3 AST; Game Score **23.1**.
- El Compinche / Wingman: **Stephon Castle**, 21 PTS, 12 AST, 4 STL; **21.6**.
- Next: **New Orleans at San Antonio, Saturday November 21, 7:00 PM CT**,
  Frost Bank Center. Schedule lists DAZN-SAS and GCSEN. Refreshed Pelicans player
  stats, league ratings and schedule; season baseline is Spurs by **13.3 / 87%**,
  without injury or lineup adjustments.
- Added game-scoped What to Watch notes on Castle's creation and turnovers,
  Wembanyama's touches, and protecting the paint against New Orleans.
- The official **November 20, 12:30 PM ET** report lists **both teams not yet
  submitted for NOP@SAS**. No Saturday availability snapshot or confirmed lineup
  is claimed. Thursday's Harper status and Clippers notes stay archived under
  their original game ID and do not carry into this preview.

Validation: live ingestion and full build passed with all **14 caches valid**;
all **116 tests passed**. Checked all 16 player scoring totals against team
scores, unique game/player keys, the 13–3 JSON record, honors, the next-game
time, Pelicans storylines, and the absence of carried-over injury reports.
`git diff --check` passed.

## Detroit postgame refresh and Clippers preview — November 19

Synced through `33eb3ae`, preserving the pending pregame additions in a named
stash, then rebuilt overlapping generated pages from official NBA data. The
November 17 **93–105 home loss to Detroit**, game `0022600255`, is now cached:
**12–3, L1**, home **5–3**, road **7–0**. The 12-game winning streak is over.

- El Valiente: **Victor Wembanyama**, 25 PTS, 18 REB, 4 AST; Game Score **21.8**.
- El Compinche / Wingman: **Dylan Harper**, 20 PTS, 4 REB, 2 AST; **14.4**.
- Next: **Clippers at San Antonio, tonight November 19, 7:00 PM CT**, Frost
  Bank Center. Schedule lists DAZN-SAS and KTLA. Refreshed Clippers player stats,
  league ratings and schedule; season baseline is Spurs by **11.7 / 84%**,
  without injury or lineup adjustments.
- Added game `0022600273` availability from the official **November 19,
  11:15 AM ET / 10:15 AM CT** report. Spurs: Brown, Gillespie, **Harper** (left
  hip soreness), Harris and Quaintance out. Clippers: Beal, Ingram, Martinelli
  and Miller out. Confirmed absences are excluded from tonight's watch list and
  prop estimates, while historical stats and honors remain intact.
- Completed the pending What to Watch feature with new Clippers-specific notes
  on creation without Harper, Garland, and Wembanyama's interior contribution.
  Detroit's notes and injury snapshot remain archived under their own game ID.
  No confirmed starting lineup is claimed.

Validation: live ingestion and complete build passed; all **116 tests passed**.
Checked all 15 player scoring totals against team scores, unique game/player
keys, the 12–3 JSON record, honors, the next-game time, Harper's exclusions,
and the absence of stale Detroit content and merge markers. `git diff --check`
passed. The temporary stash named **Preserve Detroit pregame additions before
November 19 refresh** remains as a backup; its generated pages are superseded
by this refresh and should not be reapplied.

## Detroit pregame additions — prepared November 17

Added availability for game `0022600255` from the official NBA **November 17,
4:45 PM ET / 3:45 PM CT** report. Detroit: Duren, Holland II, Joe, Okorie,
Onyenso, Prince and Robinson out. Spurs: Brown, Gillespie, Harris and Quaintance
out. The dated report appears on matchup and props pages. Players to Watch now
excludes Duren and Robinson; Detroit's remaining top three by Game Score are
Cunningham, Jenkins and Thompson. The **Spurs by 6.6 / 71%** projection remains
explicitly a season baseline without injury or lineup adjustments.

The matchup page adds three editorial What to Watch notes: Wembanyama's paint
and rebounding opportunities with Duren out, containing Cunningham, and pursuing
a 13th consecutive win. Source notes live in `data/pregame_2026.json`; the loader
and renderer require the exact game, season and team, so they cannot carry into
another matchup. No starting five was published without official confirmation.
Rebuilt the complete site from existing caches; the homepage strip says Tonight.

Validation: all build stages passed, **116 tests passed**, generated report dates
and watch-list exclusions checked, and `git diff --check` passed.

## Postgame verification and league refresh — November 16

Fast-forwarded to `abd7cc9`, which already contained the Utah postgame update,
then reran the complete live refresh and build. Official NBA data still has
**14 games, 12–2, W12**, through the November 15 **110–102 win at Utah**.
All 14 player scoring totals reconcile with the team results, and game and
player/game keys are unique. The public homepage was verified with the current
record, result, Wembanyama spotlight, and November 17 Detroit game strip.

Refreshed the league schedule, ratings, Detroit player cache, matchup rankings,
and analytical exports with the latest league context. Detroit's net-rating
rank is now **10th**; the Spurs–Detroit baseline remains Spurs by **6.6 / 71%**.
El Valiente remains **Victor Wembanyama** (Game Score 24.6); El Compinche /
Wingman is **Dylan Harper** (23.2). No Detroit availability snapshot has been
added; previous game reports remain scoped to their original games.

Validation: all pipeline stages passed with live ingestion, **115 tests passed**,
and `git diff --check` passed. No layout changes or social publishing.

## Utah postgame refresh — November 15

Synced the repository and refreshed official NBA data after the **110–102 win
at Utah**, game `0022600239`. Spurs are **12–2, W12**, and **7–0 on the road**.
Wembanyama is El Valiente: **26 PTS, 10 REB, 5 BLK**. Updated all current
pages, player honors, analytics JSON and latest/next social images.

Next: **Detroit at San Antonio, Tuesday November 17, 7:00 PM CT**, Frost Bank
Center, NBC / Peacock. Refreshed Detroit player stats and league ratings;
season baseline is Spurs by 6.6 / 71%, without injury adjustments. Utah's dated
availability remains archived and does not carry over to Detroit. Review a
new official report before adding Detroit availability.

Validation: complete refresh/build and all **115 tests passed**. Removed
whitespace from the empty availability placeholder in the props template.
Generated content checked directly; browser visual review unavailable.

## Postgame refresh and Utah pregame — November 15

Fetched and fast-forwarded to `e287bcb` before editing. Refreshed official NBA
caches through the November 13 **123–85 win over Golden State**: **11–2, W11**.
Castle is El Valiente with 32 PTS, 6 AST and 5 REB. Rebuilt all current pages,
analytics JSON, player honors, and latest/next social preview images.

Tonight: **at Utah, November 15 at 4:00 PM CT**, Delta Center; schedule lists
KJZZ and DAZN-SAS. Refreshed Utah player stats and league ratings. The season
baseline is Spurs by 11.7 / 84%, without injury adjustments.

Added game `0022600239` availability from the official **12:45 PM ET / 11:45 AM CT**
November 15 report. Spurs: Brown, Gillespie, Harris and Quaintance out; Utah:
Alexander, Bufkin, Hayes, Ingram, Jackson Jr., Markkanen and Nurkic out.
Fox and Vassell are not listed in this snapshot. Friday's entry is preserved
under its own game ID. Availability remains a dated snapshot, not live status.

Validation: full refresh and rebuild passed, all **115 tests passed**, and
`git diff --check` passed. Browser preview tools were unavailable this session;
verified generated content directly. No social posts or outreach were sent.

## Pregame checkpoint — November 13 vs. Golden State

Synced `origin/master` before applying the three approved pregame improvements.
The Spurs remain **10–2, W10**, through the November 11 Chicago win. Refreshed the
NBA schedule, league ratings, and Golden State player caches; the Warriors are
**8–4**, their November 11 **108–115 loss at Houston** appears in Recent Form,
and both teams have **one day off** before tonight's game.

- Homepage: a responsive strip above the lotería deck shows the next matchup,
  Central time, TV channel, and preview link. Its label follows the game date/status.
- Matchup: the refreshed **Spurs by 3.9 / 63%** estimate is labeled **Season
  baseline**, explicitly without injury or lineup adjustments.
- Availability: `data/availability_2026.json` holds a reviewed snapshot for game
  `0022600040`, sourced from the NBA's **November 13, 5:45 PM ET / 4:45 PM CT**
  report. Curry is out; Fox and Vassell are questionable; Bassey is probable.
  The complete report snapshot and source link appear on matchup and props pages.
  Confirmed absences are excluded from Players to Watch and tonight's prop
  estimates; uncertain statuses remain visible. Historical statistics are preserved.
- Snapshots match an exact game ID and do not carry forward. They are **manual,
  dated reports**, not live availability. Review the newest official report before
  refreshing this game's snapshot; add a separate entry for later games.

Validation: the complete pipeline rebuilt successfully, all **115 tests passed**,
and `git diff --check` passed. Checked the new homepage strip on mobile and desktop
and the matchup availability section on mobile. Browser review artifacts stay in
ignored `marketing/private/site-review/`. No social publishing or outreach was done.

## Active initiative — audience growth and sponsorship

The next two weeks, **November 5–18**, focus on systematic social distribution,
measurable traffic, and preparation/outreach for a paid sponsor this season.
The source of truth is [marketing/README.md](marketing/README.md), with:

- [Daily tasks, owners, due dates and exit criteria](marketing/sprint-2026-11-05.md).
- [Fourteen-day social calendar](marketing/social-calendar.md): daily primary
  posts, four visual adaptations, two weekly analyses, and up to two permitted
  native Reddit contributions. Publishing remains Cory's manual task.
  The immediate [r/NBASpurs update](posts/2026-11-04-community-update.md) follows
  Cory's prior introduction and describes verified new features. Do not confuse
  r/NBASpurs with r/sanantoniospurs; confirm existing moderator permission before
  any self-promotional submission.
- [Measurement guide](marketing/measurement.md) and [scorecard](marketing/scorecard.csv).
  Cory will inspect Vercel. Production is documented as GitHub Pages; validate
  tracking on `porvida.corygarms.com` before claiming traffic or attribution.
- [Prospects](marketing/prospects.csv), [media kit](marketing/media-kit.md), and
  [outreach drafts](marketing/outreach.md). Ten qualified prospects and six actual
  approaches are sprint targets; Ledger is a parallel prospect, not a signed sponsor.

Planning materials have been created; execution tasks are pending. No outreach
or social publication has occurred through this documentation work. Traffic,
contacts, and sponsor interest must not be fabricated. Price range $500–$1,000
is a local 30-day pilot hypothesis, pending baseline and Cory's selection.
Private correspondence and exports belong in ignored `marketing/private/`.

## Branding checkpoint — November 4

Commit `6926a0c` was pushed to `master`; production HTML was verified with the
new GSG card logo above the landing title and banner-based social preview.
The prior branding commit is `585fb34`. Default page metadata now uses the site
banner. Eleven share-image/theme tests passed during that change.
See [brand reference](marketing/brand.md) for asset paths and rebuilding guidance.

Social preview follow-up: default metadata and `og_image_url()` reference
`img/la_tabla_gsg_logo_with_banner.png` directly, with its actual dimensions and
content hash. The optional composed `img/og/site.png` is no longer the metadata
target. A regression check covers the presence of a competing POTG image.
X rendering of previously shared URLs remains external to this site deployment.

Favicon follow-up: `docs/favicon.png` is now a tightly framed enlargement of
`assets/incoming/LTS_favicon.png`, with reduced padding. Both templates link it
through `theme.FAVICON_LINK`, version `gsg2`; existing generated HTML includes
the link too. The original incoming artwork remains unchanged.

No new analytics integration, mailing list, or sponsor placement is implemented
by the initiative documentation. Existing site functionality remains the baseline.

## Site and repository

- Public name: **La Tabla Spurs**. “Por vida” is the domain/slogan, not the site name.
- URL: https://porvida.corygarms.com (GitHub Pages). HTTPS enforcement is enabled;
  certificate validation and HTTP-to-HTTPS redirection were verified October 28.
- Repository: `git@github.com:cory-garms/spurs-tracker.git`, branch `master`.
- Latest data-refresh commit at the November 3 checkpoint: `03840fa` — refreshed after
  the Jazz win and changed the Compinche translation to **Wingman**.
- Python environment: `.spursEnv`; use its interpreter or activate it. The system
  Python previously failed with incompatible pandas/NumPy binaries.

## Latest refresh — November 3

Pulled the other agent's November 2 changes before refreshing. The current cache
includes the November 2 home win over Utah, **119–97**, game `0022600168`.
The Spurs are **5–2**, with **five consecutive wins**.

- El Valiente / Player of the Game: **Dylan Harper**, 17 PTS · 8 AST · 7 REB,
  Game Score 19.7.
- El Compinche / **Wingman**: **Stephon Castle**, 16 PTS · 5 REB · 4 AST,
  Game Score 12.6.
- Breakout: Luke Kornet, Game Score 11.5, 8.7 above his earlier average.
- Next game as of this checkpoint: Dallas at home, November 4, 8:30 PM CT,
  Frost Bank Center, ESPN. Opponent player cache and league ratings were refreshed.
  Injury and lineup changes are not tracked live.

Rebuilt HTML pages, analytical JSON, roster/player pages, and share images.
Verified latest game date/opponent/result, player scoring total, unique game and
player-game rows, JSON record, and landing-page score. **89 tests passed** after
changing Sidekick to Wingman; `git diff --check` also passed. Commit `03840fa` was
pushed to origin/master.

## Preserve these design decisions

- `analysis/performers.py` ranks El Valiente and El Compinche by Game Score,
  then minutes played, then player name. Awards go to different players.
- `season_game_honors()` drives the dashboard history at
  `dashboard.html#honor-roll`; it includes completed games in reverse order,
  retaining games with missing player boxscores without assigning awards.
- Player pages tally both honors. The November 2 changes intentionally removed
  the separate Compinche landing card and season-honors link from the landing page.
- Translate Compinche as **Wingman**, never Sidekick.
- Carter Bryant's emblem is **El Cobrador** (`bryant` slug); Tarris Reed Jr.'s is
  **El Oso** (`tarris-reed-jr` slug). WebP and circular PNG assets are published;
  full-resolution originals remain ignored locally in `assets/incoming/`.

## Preserved local work

A stash named **Preserve local POTG tracker before syncing November updates**
contains the older uncommitted tracker from October 29. It was deliberately not
reapplied: the newer November 2 season-honors implementation supersedes it, and
restoring the old landing-page link would undo a later user change. The stash
remains available as a backup. Inspect by message before use; its numeric index
can change. No active feature work depends on restoring it.

## Next session

1. Read `.agents/AGENTS.md`; inspect status and sync remote changes before editing.
   Automated builds can commit while sessions are idle.
   Start growth work with A1 in the sprint plan: Cory's production-domain analytics
   verification. Maintain the social calendar and scorecard as tasks execute.
2. Use `.spursEnv/bin/python pipeline.py --team SAS --season 2026 --refresh`
   for the next postgame update. `--refresh` here is incremental ingestion;
   `fetch.py --refresh` performs a full replacement fetch.
3. Verify freshness and scoring totals, then run `.spursEnv/bin/python -m pytest`
   and `git diff --check`. Regenerate conflicting generated files after integrating
   upstream changes rather than reverting newer source/design decisions.
4. Commit and push the approved site update. Verify deployment separately if needed.

The November 3 data-refresh session closed without additional feature requests;
the November 4 growth initiative above supersedes that work-priority checkpoint.
Known operational
limitations: scheduled master-pipeline runs rebuild caches without fetching;
legacy `refresh.yml` still builds SAS/2025; validation does not enforce full schema
types and the pipeline can report success after ingestion falls back to old caches.
These are documented limitations, not fixes completed in this session.

---

# Historical blueprint (retained for context)

The material below predates the current implementation. Its old season, output
paths, initial setup steps, and feature plans are not the current operating guide.
Use README.md, CONFIGURE.md, and the checkpoint above for ongoing work.

# Spurs Tracker — Agent Handoff & Blueprint

**Project owner:** Cory Garms (corygarms.com)
**Reference project:** `sox-tracker` (MLB Red Sox tracker — same repo owner, same portfolio - https://github.com/cory-garms/sox-tracker)
**Goal:** Build an analogous suite for the San Antonio Spurs (NBA), reusing the same architecture and 5-day sprint structure.

---

## Context & Design Philosophy

This project is a **public portfolio code demo** — clean, readable, well-structured Python that shows off data engineering and analytics skills. Follow these priorities in order:

1. Correctness over cleverness
2. Minimal dependencies (no heavy ML frameworks)
3. Consistent style throughout — follow the sox-tracker patterns closely
4. Interactive Plotly HTML dashboard as the primary deliverable
5. Keep everything configurable for other NBA teams (30-team support)

**Lessons learned from sox-tracker:**

- Cache everything as `.parquet` files immediately — raw API responses are slow and rate-limited
- Define canonical DataFrame schemas upfront (`data/schema.py`) and enforce them at fetch time
- Separate concerns cleanly: `client/` → raw HTTP, `data/` → fetch/cache/schema, `analysis/` → stats logic, `viz/` → charts
- The GitHub Actions daily refresh workflow is a portfolio highlight — build it
- **Plotly CDN pitfall**: Do NOT hardcode a CDN version string in the dashboard HTML template. Use `include_plotlyjs="cdn"` for the first figure div via `pio.to_html()` so the version always matches the installed package. Hardcoding caused a rendering regression in sox-tracker (charts rendered blank).
- Test with a past season first (`--season 2024`) since the current season may have incomplete data early on
- Rich terminal output (`rich` library) makes the CLI polished and demo-friendly

---

## Data Sources

### Primary: NBA Stats API

Base URL: `https://stats.nba.com/stats/`

- **Free, no auth required**, but requires specific headers to avoid 403s:
  ```python
  headers = {
      "User-Agent": "Mozilla/5.0",
      "Referer": "https://www.nba.com/",
      "Accept": "application/json",
      "Accept-Language": "en-US,en;q=0.9",
      "x-nba-stats-origin": "stats",
      "x-nba-stats-token": "true",
  }
  ```
- Rate-limit friendly: add `time.sleep(0.6)` between requests
- Key endpoints (all return `{resultSets: [{headers, rowSet}]}` structure):

| Endpoint | Purpose |
|---|---|
| `leaguegamefinder?TeamID=&Season=&SeasonType=` | All team game results |
| `teamgamelog?TeamID=&Season=&SeasonType=` | Team game log (pts, reb, ast per game) |
| `boxscoretraditionalv2?GameID=` | Full player boxscore |
| `boxscoreadvancedv2?GameID=` | Advanced stats (TS%, USG%, ORtg, DRtg) |
| `leaguedashteamstats?Season=&PerMode=PerGame` | All-team stat rankings |
| `leaguedashplayerstats?Season=&TeamID=` | Player season averages |
| `leaguestandingsv3?Season=&SeasonType=` | Conference/division standings |
| `playergamelogs?PlayerID=&Season=` | Player game-by-game log |
| `commonteamroster?TeamID=&Season=` | Current roster |
| `shotchartdetail?TeamID=&Season=` | Shot chart data |

### Secondary: Basketball Reference (scraping fallback)

Use only if NBA Stats API is missing historical data. `basketball_reference_web_scraper` PyPI package or direct HTML scraping. Avoid for live/current data.

### San Antonio Spurs team constants

```python
TEAM_ID   = 1610612759   # official NBA Stats API team ID
TEAM_ABBR = "SAS"
TEAM_NAME = "San Antonio Spurs"
SEASON    = "2025-26"    # NBA uses "YYYY-YY" format — important difference from MLB
```

---

## Project Structure

Mirror sox-tracker exactly:

```
spurs_tracker/
├── config.py                  # team selection, paths, API constants
├── fetch.py                   # CLI: fetch + cache all data
├── report.py                  # CLI: terminal dashboard (Rich)
├── viz_report.py              # CLI: build interactive HTML dashboard
├── CONFIGURE.md               # instructions for switching teams
├── requirements.txt
├── .gitignore
├── .github/
│   └── workflows/
│       └── refresh.yml        # daily cron data refresh + commit
├── client/
│   └── nba_client.py          # NBA Stats API wrapper (retry, headers, rate-limit)
├── data/
│   ├── schema.py              # canonical DataFrame schemas
│   ├── roster.py              # roster fetch + position groups
│   ├── fetcher.py             # orchestrator: fetch all → cache → load
│   └── cache/                 # .parquet files (gitignored)
├── analysis/
│   ├── standings.py           # season record, conference standings, pace
│   ├── offense.py             # scoring, shooting efficiency, leaderboards
│   ├── defense.py             # defensive ratings, opponent stats, steals/blocks
│   ├── players.py             # player trends, hot/cold, usage
│   ├── streaks.py             # win/loss streaks, series patterns, monthly splits
│   └── history.py             # multi-season trends, records within reach
├── viz/
│   ├── charts.py              # individual Plotly chart functions (dark theme)
│   ├── dashboard.py           # combined HTML dashboard (see CDN pitfall above)
│   └── exports.py             # save_html(), save_png()
└── notebooks/
    └── demo.ipynb             # interactive walkthrough
```

---

## Canonical DataFrame Schemas

Define these in `data/schema.py` and enforce them at fetch time (same pattern as sox-tracker's `enforce_schema()`).

### `games` — one row per game played

| Column | Type | Notes |
|---|---|---|
| `game_id` | str | NBA game ID (e.g. "0022401001") |
| `game_date` | datetime64 | |
| `home_away` | str | "H" or "A" |
| `opponent_id` | int | |
| `opponent_abbr` | str | |
| `result` | str | "W" or "L" |
| `pts` | int | team points |
| `opp_pts` | int | opponent points |
| `margin` | int | pts - opp_pts |
| `pace` | float | possessions per 48 min |
| `ortg` | float | offensive rating |
| `drtg` | float | defensive rating |
| `nrtg` | float | net rating |
| `status` | str | "Final" or "Scheduled" |
| `season` | str | "2025-26" |

### `player_game_log` — one row per player per game

| Column | Type | Notes |
|---|---|---|
| `game_id` | str | |
| `game_date` | datetime64 | |
| `player_id` | int | |
| `player_name` | str | |
| `min` | float | minutes played |
| `pts` | int | |
| `reb` | int | total rebounds |
| `ast` | int | |
| `stl` | int | |
| `blk` | int | |
| `tov` | int | turnovers |
| `pf` | int | personal fouls |
| `fgm` / `fga` / `fg_pct` | float | |
| `fg3m` / `fg3a` / `fg3_pct` | float | |
| `ftm` / `fta` / `ft_pct` | float | |
| `plus_minus` | int | |
| `ts_pct` | float | true shooting % (computed) |
| `usg_pct` | float | from advanced boxscore |

### `roster` — current season roster

| Column | Type |
|---|---|
| `player_id` | int |
| `player_name` | str |
| `position` | str |
| `position_group` | str | "G" / "F" / "C" |
| `jersey_number` | str |
| `years_of_experience` | int |

---

## Day-by-Day Sprint Plan

### Day 1 — Foundation: Client, Schema, Fetcher, CLI

**Deliverables:**
- `config.py` with all 30 NBA teams and IDs
- `client/nba_client.py` with retry logic (tenacity), correct headers, rate-limit sleep
- `data/schema.py` with the 3 canonical schemas above + `enforce_schema()`
- `data/roster.py` — `fetch_roster()`, `get_position_group()`, `player_id_map()`
- `data/fetcher.py` — `Fetcher` class: `fetch_all()`, `fetch_games()`, `fetch_player_logs()`, `load()`
- `fetch.py` CLI — `--team`, `--season`, `--refresh`, `--list-teams`, `--verbose`
- `requirements.txt`, `.gitignore`, `CONFIGURE.md`

**Key implementation notes:**

```python
# NBA season string format — always "YYYY-YY"
def season_str(year: int) -> str:
    return f"{year}-{str(year + 1)[-2:]}"  # 2025 → "2025-26"

# NBA Stats API response parsing (all endpoints share this structure)
def _parse(response_json: dict, result_set_index: int = 0) -> pd.DataFrame:
    rs = response_json["resultSets"][result_set_index]
    return pd.DataFrame(rs["rowSet"], columns=[c.lower() for c in rs["headers"]])
```

**`fetch.py` usage target:**
```bash
python fetch.py --team SAS --season 2025   # fetches 2025-26 season
python fetch.py --refresh                  # force re-fetch ignoring cache
python fetch.py --list-teams               # print all 30 teams
```

---

### Day 2 — Analysis: Standings, Offense, Defense

**Deliverables:**
- `analysis/standings.py`
- `analysis/offense.py`
- `analysis/defense.py`

#### `analysis/standings.py`

```python
# Key functions:
def season_record(games) -> dict:
    # wins, losses, win_pct, home_w/l, away_w/l, last_10_w/l, last_20_w/l
    # net_rtg (mean nrtg over Final games), avg_margin

def pace_projection(wins, losses) -> tuple[int, int]:
    # project to 82 games (not 162 like MLB)

def pythagorean_record(games, exponent=13.91) -> dict:
    # NBA Pythagorean uses exponent ~13.91
    # pyth_win_pct = pts^exp / (pts^exp + opp_pts^exp)

def conference_standings(season) -> pd.DataFrame:
    # live from leaguestandingsv3 endpoint

def print_overview(console, games, ...) -> None:
```

#### `analysis/offense.py`

```python
# Key functions:
def team_offense_summary(player_logs, games) -> dict:
    # pts_per_game, fg_pct, fg3_pct, ft_pct, ts_pct, ast_per_game
    # oreb_pct, tov_pct, pace, ortg

def player_season_averages(player_logs, min_games=10) -> pd.DataFrame:
    # per-game averages for all players

def scoring_leaderboard(player_logs, min_games=10) -> pd.DataFrame:
    # sorted by pts, includes pts/reb/ast/ts_pct/usg_pct

def hot_cold_summary(player_logs, windows=[5, 10]) -> pd.DataFrame:
    # NOTE: use 5 and 10 game windows (not 7/15 like MLB) — NBA plays more frequently
    # delta = last_5_pts_avg - season_pts_avg

def lineup_analysis(player_logs) -> pd.DataFrame:
    # starting 5 vs bench splits

def rolling_stats(player_logs, player_id, window=10) -> pd.DataFrame:
    # rolling pts/reb/ast for trend charts

def fourth_quarter_scoring(player_logs) -> pd.DataFrame:
    # clutch performance — requires Q4 boxscore data
```

#### `analysis/defense.py`

```python
# Key functions:
def team_defense_summary(games) -> dict:
    # drtg, opp_pts_per_game, opp_fg_pct, steals_per_game, blocks_per_game

def player_defense_stats(player_logs) -> pd.DataFrame:
    # stl, blk, dreb, pf, plus_minus per game

def defensive_ratings_trend(games, window=10) -> pd.DataFrame:
    # rolling drtg for trend chart
```

---

### Day 3 — Analysis: Players, Streaks, History

**Deliverables:**
- `analysis/players.py`
- `analysis/streaks.py`
- `analysis/history.py`

#### `analysis/players.py`

This is the NBA equivalent of splitting offense between team and individual focus.

```python
def player_usage_breakdown(player_logs) -> pd.DataFrame:
    # usg_pct, ts_pct, ast_ratio, tov_ratio

def double_double_tracker(player_logs) -> pd.DataFrame:
    # count double-doubles and triple-doubles per player

def player_consistency_score(player_logs, player_id) -> float:
    # std dev of scoring — lower = more consistent

def starter_bench_split(player_logs) -> pd.DataFrame:
    # pts/reb/ast/ts_pct split by starting vs. bench

def player_vs_opponent_splits(player_logs) -> pd.DataFrame:
    # per-player averages grouped by opponent (find favorable matchups)
```

#### `analysis/streaks.py`

```python
# Mirrors sox-tracker/analysis/streaks.py closely
def current_streak(games) -> tuple[str, int]:       # ("W", 4) or ("L", 2)
def longest_streak(games, result="W") -> int:
def streak_timeline(games) -> pd.DataFrame:          # cumulative streak tracking
def series_results(games) -> pd.DataFrame:           # back-to-back game records
def back_to_back_record(games) -> dict:              # NBA-specific: lots of B2Bs
def monthly_record(games) -> pd.DataFrame:
def scoring_drought_games(games, threshold=100) -> pd.DataFrame:
    # games where team scored under threshold (NBA blowout context)
```

**NBA-specific streak note:** Back-to-back games are especially meaningful in the NBA. `back_to_back_record()` should flag games that are the 2nd of a B2B and compute W-L separately.

#### `analysis/history.py`

```python
# Notable seasons for reference
NOTABLE_SEASONS: dict[str, dict[str, str]] = {
    "SAS": {
        "1998-99": "WS Champs (50W lockout)",
        "2002-03": "WS Champs (60W)",
        "2004-05": "WS Champs (59W)",
        "2006-07": "WS Champs (58W)",
        "2013-14": "WS Champs (62W)",
        "2015-16": "67W — best regular season",
    },
    "GSW": {"2015-16": "73W record", "2017-18": "WS Champs (58W)"},
}

def fetch_season_records(team_id, start_year=2000, ...) -> pd.DataFrame:
    # wins, losses, win_pct, net_rtg, pace, div_rank
    # Cache as history_{team_id}.parquet

def records_within_reach(current_games, historical, team_abbr) -> list[dict]:
    # Most wins in a season, best win%, worst wins (project to 82 games)

def build_pace_comparison(current_games, team_id, reference_years) -> dict:
    # Load cached game logs for reference seasons
```

---

### Day 4 — Visualization

**Deliverables:**
- `viz/charts.py` — all Plotly chart functions
- `viz/dashboard.py` — combined HTML dashboard
- `viz/exports.py` — save helpers

**Dark theme constants** (same as sox-tracker — ensures visual consistency across portfolio):

```python
_BG        = "#0e1117"
_PAPER_BG  = "#161b22"
_GRID      = "#30363d"
_TEXT      = "#e6edf3"
_GREEN     = "#3fb950"
_RED       = "#f85149"
_BLUE      = "#58a6ff"
_YELLOW    = "#d29922"
_DIM       = "#8b949e"
_SPURS_SILVER = "#c4ced4"   # Spurs brand color
_SPURS_BLACK  = "#000000"   # Spurs brand color
```

**Charts to build in `viz/charts.py`:**

| Function | Chart type | Data |
|---|---|---|
| `season_timeline(games, team_name)` | Line: cumulative W-L | games |
| `rolling_win_pct_chart(games, team_name, windows=[5,10])` | Line | games |
| `score_margin_chart(games, team_name)` | Bar (pos/neg colored) | games |
| `streak_timeline_chart(streak_df, team_name)` | Bar (signed streak) | streak_timeline() |
| `scoring_trend_chart(games, team_name, window=10)` | Line: pts + opp_pts rolling | games |
| `player_scoring_leaderboard(player_logs, team_name)` | Heatmap (z-score cols) | player_logs |
| `hot_cold_chart(hc_df, team_name)` | Horizontal bar | hot_cold_summary() |
| `shot_efficiency_chart(player_logs, team_name)` | Scatter: usg_pct vs ts_pct | player_logs |
| `defensive_rating_trend(games, team_name)` | Line: rolling drtg | games |
| `multi_season_win_pct(historical, team_name)` | Bar + annotations | fetch_season_records() |
| `pace_comparison_chart(games, ref_seasons, team_name)` | Multi-line | build_pace_comparison() |

**`viz/dashboard.py` — CDN fix (CRITICAL):**

```python
# CORRECT pattern — do NOT hardcode a CDN version string
for i, (title, fig, height) in enumerate(figures):
    include_js = "cdn" if i == 0 else False
    fig.update_layout(height=height)
    chart_div = pio.to_html(fig, full_html=False, include_plotlyjs=include_js, div_id=div_id)
```

Dashboard sections (top to bottom):
1. Season Timeline
2. Rolling Win%
3. Score Margin per Game
4. Streak Timeline
5. Scoring Trend (pts + opp_pts rolling)
6. Player Scoring Leaderboard (heatmap)
7. Hot / Cold Tracker
8. Shot Efficiency (usg% vs TS%)
9. Defensive Rating Trend

**`viz_report.py` CLI target:**
```bash
python viz_report.py                           # SAS 2025-26
python viz_report.py --team LAL --season 2024
python viz_report.py --history                 # include multi-season chart
python viz_report.py --pace 2014 2016          # overlay comparison seasons
python viz_report.py --open                    # open in browser when done
```

---

### Day 5 — Polish: report.py, GitHub Actions, Notebook, README

**Deliverables:**
- `report.py` — full terminal dashboard using Rich
- `.github/workflows/refresh.yml` — daily data refresh
- `notebooks/demo.ipynb` — interactive walkthrough
- `README.md`, `CONFIGURE.md`

#### `report.py` sections

Mirror sox-tracker's `report.py` dispatcher:

```bash
python report.py                        # all sections
python report.py --section overview
python report.py --section offense
python report.py --section defense
python report.py --section players
python report.py --section streaks
python report.py --section standings
python report.py --team GSW --season 2024
```

Each section calls a corresponding `print_*()` function from the analysis modules. Use Rich `Table`, `Panel`, and color coding throughout (green for good, red for bad, yellow for neutral).

#### `refresh.yml`

```yaml
name: Daily Data Refresh
on:
  schedule:
    - cron: "0 12 * * *"   # 8 AM ET, after overnight games are final
  workflow_dispatch:
jobs:
  refresh:
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: pip
      - run: pip install -r requirements.txt
      - run: python fetch.py --team ${{ vars.TEAM_ABBR || 'SAS' }} --season ${{ vars.SEASON || '2025' }} --refresh
      - run: python viz_report.py --team ${{ vars.TEAM_ABBR || 'SAS' }} --season ${{ vars.SEASON || '2025' }}
      - run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add data/cache/ output/
          git diff --cached --quiet || git commit -m "chore: auto-refresh data $(date -u +%Y-%m-%d)"
          git push
```

**Cron time note:** NBA games typically end by 11 PM ET. 8 AM ET (12:00 UTC) gives enough buffer for box scores to be finalized and for data to be available via the API.

---

## NBA vs MLB Key Differences

These are the places where you cannot blindly copy sox-tracker patterns:

| Concern | MLB (sox-tracker) | NBA (spurs_tracker) |
|---|---|---|
| Season string | `2025` (int) | `"2025-26"` (str) |
| Season length | 162 games | 82 games |
| Rolling windows | 7, 15 games | 5, 10 games |
| Pythagorean exp | 1.83 (default) | 13.91 |
| Pace projection | `w / g * 162` | `w / g * 82` |
| Conference structure | AL/NL → divisions | East/West → divisions |
| "Pitching" analog | pitching.py | defense.py (team drtg) |
| Box score endpoints | One per team per game | Separate advanced endpoint |
| Data headers | camelCase JSON | ALL_CAPS in NBA API |
| B2B games | Rare, not significant | Critical to track separately |
| API rate limits | Relaxed | Strict — must sleep between calls |

---

## `config.py` Template

```python
from pathlib import Path

TEAM_ABBR = "SAS"
SEASON    = 2025          # pass to season_str() → "2025-26"
SEASON_TYPE = "Regular Season"

BASE_DIR   = Path(__file__).parent
CACHE_DIR  = BASE_DIR / "data" / "cache"
OUTPUT_DIR = BASE_DIR / "output"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

NBA_STATS_BASE = "https://stats.nba.com/stats"
NBA_API_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Referer": "https://www.nba.com/",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "x-nba-stats-origin": "stats",
    "x-nba-stats-token": "true",
    "Connection": "keep-alive",
}

HISTORY_START = 1999   # first Spurs championship era

TEAMS = {
    "ATL": {"id": 1610612737, "name": "Atlanta Hawks",          "conf": "East", "div": "Southeast"},
    "BOS": {"id": 1610612738, "name": "Boston Celtics",         "conf": "East", "div": "Atlantic"},
    "BKN": {"id": 1610612751, "name": "Brooklyn Nets",          "conf": "East", "div": "Atlantic"},
    "CHA": {"id": 1610612766, "name": "Charlotte Hornets",      "conf": "East", "div": "Southeast"},
    "CHI": {"id": 1610612741, "name": "Chicago Bulls",          "conf": "East", "div": "Central"},
    "CLE": {"id": 1610612739, "name": "Cleveland Cavaliers",    "conf": "East", "div": "Central"},
    "DAL": {"id": 1610612742, "name": "Dallas Mavericks",       "conf": "West", "div": "Southwest"},
    "DEN": {"id": 1610612743, "name": "Denver Nuggets",         "conf": "West", "div": "Northwest"},
    "DET": {"id": 1610612765, "name": "Detroit Pistons",        "conf": "East", "div": "Central"},
    "GSW": {"id": 1610612744, "name": "Golden State Warriors",  "conf": "West", "div": "Pacific"},
    "HOU": {"id": 1610612745, "name": "Houston Rockets",        "conf": "West", "div": "Southwest"},
    "IND": {"id": 1610612754, "name": "Indiana Pacers",         "conf": "East", "div": "Central"},
    "LAC": {"id": 1610612746, "name": "LA Clippers",            "conf": "West", "div": "Pacific"},
    "LAL": {"id": 1610612747, "name": "Los Angeles Lakers",     "conf": "West", "div": "Pacific"},
    "MEM": {"id": 1610612763, "name": "Memphis Grizzlies",      "conf": "West", "div": "Southwest"},
    "MIA": {"id": 1610612748, "name": "Miami Heat",             "conf": "East", "div": "Southeast"},
    "MIL": {"id": 1610612749, "name": "Milwaukee Bucks",        "conf": "East", "div": "Central"},
    "MIN": {"id": 1610612750, "name": "Minnesota Timberwolves", "conf": "West", "div": "Northwest"},
    "NOP": {"id": 1610612740, "name": "New Orleans Pelicans",   "conf": "West", "div": "Southwest"},
    "NYK": {"id": 1610612752, "name": "New York Knicks",        "conf": "East", "div": "Atlantic"},
    "OKC": {"id": 1610612760, "name": "Oklahoma City Thunder",  "conf": "West", "div": "Northwest"},
    "ORL": {"id": 1610612753, "name": "Orlando Magic",          "conf": "East", "div": "Southeast"},
    "PHI": {"id": 1610612755, "name": "Philadelphia 76ers",     "conf": "East", "div": "Atlantic"},
    "PHX": {"id": 1610612756, "name": "Phoenix Suns",           "conf": "West", "div": "Pacific"},
    "POR": {"id": 1610612757, "name": "Portland Trail Blazers", "conf": "West", "div": "Northwest"},
    "SAC": {"id": 1610612758, "name": "Sacramento Kings",       "conf": "West", "div": "Pacific"},
    "SAS": {"id": 1610612759, "name": "San Antonio Spurs",      "conf": "West", "div": "Southwest"},
    "TOR": {"id": 1610612761, "name": "Toronto Raptors",        "conf": "East", "div": "Atlantic"},
    "UTA": {"id": 1610612762, "name": "Utah Jazz",              "conf": "West", "div": "Northwest"},
    "WAS": {"id": 1610612764, "name": "Washington Wizards",     "conf": "East", "div": "Southeast"},
}
```

---

## `requirements.txt`

```
requests>=2.31.0
pandas>=2.1.0
pyarrow>=14.0.0
plotly>=5.18.0
rich>=13.7.0
tenacity>=8.2.3
python-dateutil>=2.8.2
```

Same as sox-tracker — no new dependencies needed.

---

## Testing Strategy

1. Start with `--season 2024` (full, complete season available)
2. Verify parquet files land in `data/cache/` after `fetch.py` runs
3. Run `report.py` and check each section renders without errors
4. Run `viz_report.py --open` and visually verify all 9 dashboard charts render
5. If any charts are blank: check Plotly CDN version (see "Lessons Learned" above)
6. Test team switching: `python fetch.py --team GSW --season 2024 && python report.py --team GSW --season 2024`

---

## Git Repo Setup (from sox-tracker experience)

```bash
# 1. Create on GitHub: spurs-tracker (public)
git init
git remote add origin git@github.com:<username>/spurs-tracker.git
git add .
git commit -m "feat: initial project scaffold"
git push -u origin main

# 2. Set GitHub Actions vars (Settings → Variables → Actions)
#    TEAM_ABBR = SAS
#    SEASON    = 2025
```

---

*Blueprint authored from sox-tracker build session — March 2026*
