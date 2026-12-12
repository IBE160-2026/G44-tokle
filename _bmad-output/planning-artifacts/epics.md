---
stepsCompleted: [1, 2, 3, 4]
inputDocuments:
  - _bmad-output/planning-artifacts/prds/prd-LiquidOracle-2026-10-12/prd.md
  - _bmad-output/planning-artifacts/prds/prd-LiquidOracle-2026-10-12/addendum.md
  - _bmad-output/planning-artifacts/architecture/architecture-LiquidOracle-2026-10-21/ARCHITECTURE-SPINE.md
  - _bmad-output/planning-artifacts/ux-designs/ux-LiquidOracle-2026-10-16/DESIGN.md
  - _bmad-output/planning-artifacts/ux-designs/ux-LiquidOracle-2026-10-16/EXPERIENCE.md
  - spike/FINDINGS.md
---

# LiquidOracle - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for LiquidOracle, decomposing the requirements from the PRD, UX Design if it exists, and Architecture requirements into implementable stories.

Requirement IDs are the PRD's own (FR-1 to FR-24; FR-15 keeps its old number and belongs to stage 3; FR-18 has three parts, FR-18a to FR-18c, since 2026-11-18). Architecture rules keep their spine IDs (AD-1 to AD-25). Stage marks S1, S2, S3 follow PRD §6.1.

**Timing and slipping rules** (Edvard, 2026-10-23 and 2026-10-24):
- Build window: 5 November to 1 December 2026, moved from 2 November because no code had been started by then; nothing is built 14 to 16 November (Edvard, 2026-11-05). **1 December is a hard stop for code**: after it, only fixes that make the README commands or the tests run, each logged, and nothing new. 1 to 15 December is for the reflection report (30% of the grade), the README check and repository tidying; the repositories lock on 15 December.
- Stage 1 must stand alone as a working app and never slips. If time runs short, work is cut from stage 3 first, never from stage 1.
- Checkpoint 20 November: if stage 1 is not done by then, stage 3 is dropped entirely and the time goes to stages 1 and 2. The targets below finish stage 1 on 23 November, so this rule applies unless stage 1 finishes early (2026-11-05). **Applied on 20 November:** stage 1 was not done, and Edvard **parked stage 3, not deleted it**: Epics 7 and 8 stay here and are picked back up if all of stage 2 (Epics 4 to 6, the Copy Test included) is done before the code freeze on 1 December (Edvard, 2026-11-20).
- Inside Epic 1, only the visual polish of Story 1.7 moves later (dark theme, hover states, responsive details), staying inside stage 1; Story 1.5 stays before 1.7 because the card needs its phrases, and Story 1.4's checks are never cut (Edvard, 2026-10-24, after the final validation).
- **Stage 2 minimum** (PRD §6.1; Edvard, 2026-11-18): Epics 4 and 5 passing their checks offline on the Sample Dataset, closed by Story 5.2 with the Hold-up result of the 8 real Sample Wallets in the offline Scan in the README (0xd218e4 and 0x63d43b stay outside it, Story 4.7). Story 5.3 (a live Hold-up run) and Epic 6 (Copy Test) come on top if time allows; whatever is not reached is stated in the README with the reason.
- Inside stage 3, Epic 8 slips before Epic 7. A partial stage 3 is fine; whatever is left out is stated in the README and logged with the reason. Because stage 3 can stop after any story, each stage 3 story ends with all tests passing and the README updated (NFR-12).
- Edvard's five Domain definitions and 50 blind hand labels (Story 7.2's first step) are done early, in the Epic 1 week, and committed before any labeller runs on those Markets (Edvard, 2026-10-24).

- **Story 9.1 before Story 6.3** (Edvard, 2026-11-28): on the afternoon of 28 November, with Story 6.2 merged and three days left to the code stop, Edvard asked for a Dockerfile before Story 6.3 (Epic 9, added that day). It changes no code under `src/`, so it adds nothing to what the code stop has to protect, but it takes that afternoon from Epic 6, whose target was 29 November to 1 December. Epic 6's own rule is unchanged: whatever of it is not reached is stated in the README.

## Requirements Inventory

### Functional Requirements

**Stage 1: Wallet lookup, Skill Test, Verdict page, offline running**

- FR-1 (S1): Look up a Wallet. The user enters an address on the start page and gets its result page. Invalid format: error, nothing fetched. Valid address with no Polymarket history: "No Polymarket history found for this address" plus the hint to use the profile-page (proxy wallet) address.
- FR-2 (S1): Fetch and cache data. Trades, positions and related Markets are fetched from Polymarket's public APIs and stored in the database. A second lookup within 24 hours `[ASSUMPTION]` makes no network call. If Polymarket does not answer, the page says so and offers stored data if any. Requests never exceed published rate limits.
- FR-3 (S1): Build Positions. Fills combine into Positions (Entry Price = share-weighted average). Both sources are required: closed and open positions (unredeemed losers live only in the open list). Resolved = Market closed, outcome prices exactly 0 and 1, has a resolution time from Market data; anything else is "unclear resolution". Shares held at resolution = bought − sold from activity rows (never redemptions). Left out of the Skill Test, counted and shown with a reason: fully sold; split/merge/conversion in that Market; token only in activity rows; shares held not in (0, shares bought]; source gap above 1% `[ASSUMPTION]` (gap stored); unclear resolution; history not read in full. Same rules before and after the Cut-off Date. Partly sold Positions are tested on shares still held at the original Entry Price `[ASSUMPTION]`; sold shares count toward Exit PnL. Known limit (early exits) is accepted and shown (FR-11).
- FR-4 (S1): Real PnL = Σ s·(o − p) over Resolved Positions minus Own Fees. Check: three Sample Dataset Wallets match a stored reference calculation, made without the app's code, to the cent; at least one paid fees.
- FR-5 (S1): Luck Distribution and p-value from 10,000 Simulations; p = (1 + #Simulations ≥ Real PnL) / 10,001. Checks: hand-check Wallet (10 at 0.50, all won) p in [0.0003, 0.002]; a fixed fee per Position lowers Real PnL by exactly the total fee and leaves p and Verdict unchanged; sharp trader (100 at 0.50, 70 won) p < 0.01; favourite buyer (100 at 0.90, 90 won) p ≥ 0.05; 1,000 coin-flippers: p < 0.05 for at most 7%, p < 0.01 for at most 2%.
- FR-6 (S1): Verdict from thresholds: *Skilled (high confidence)* p < 0.01, *Likely skilled* p < 0.05, *No evidence of skill*, *Not enough data* below 30 Resolved Positions. Check: 29 gives *Not enough data* and no p-value; 30 gives a Verdict.
- FR-7 (S1): Reproducibility. Each Skill Test runs with a stored Seed; same data and Seed give the identical p-value and Verdict.
- FR-8 (S1): Verdict card shows the Verdict, Resolved Positions, Real PnL and the odds phrase: "about 1 time in N" (N = 1/p to 2 significant figures, a whole number below 10), "fewer than 1 time in 10,000" when no Simulation reached it (and for p = 1/10,001), "more than half the time" above 0.5.
- FR-9 (S1): Luck chart. Histogram of the Luck Distribution in dollars with the Real PnL marked; the axis always includes the Real PnL; beyond every Simulation the marker reads "above all 10,000 Simulations" (or "below …"). Check: a planted Real PnL above the largest Simulation.
- FR-10 (S1): Too little data. *Not enough data* shows the count and how many more are needed; no chart.
- FR-11 (S1): Honesty notes on every Verdict card: share of Real PnL from the largest Position; N of M held to resolution and Exit PnL; a warning when Exit PnL < 0; the 2,000-window line ("latest 2,000" / "first 2,000"; a Scan's result, unless its after part could not be read or nothing was (Story 4.5 review): "Based on two windows around the Cut-off Date: up to the latest 2,000 bets resolved before it and up to the first 2,000 bought after it. Bets bought before the date and resolved after it are in neither."); left-out counts per reason and the >10% `[ASSUMPTION]` sentence; fees that failed the schedule check with their total; the >20% `[ASSUMPTION]` undetected-links note; the Seed; the fixed limits note and "not financial advice". Check: the stop-loss Synthetic Wallet shows the warning; Exit PnL ≥ 0 or no sales shows none.
- FR-12 (S1): Sample Dataset. About 10 real Wallets (decided: 10, plus 3 captured spares) and the Synthetic Wallets with Positions, and price windows per buy fill where the offline Copy Test reads them (four real Wallets and two Synthetic Wallets; Story 6.5, 2026-11-30); large synthetic groups regenerated, not committed; committed set under 50 MB `[ASSUMPTION]` (25 MB until Story 2.6, Edvard, 2026-11-23), checked by a test, no Git LFS. One default Cut-off Date, decided: 1 July 2025. Real Wallets have Positions on both sides of it. Stated one-way limitation on the two largest Wallets (after-date activity capped).
- FR-13 (S1, some types S2/S3): Synthetic Wallets generated by script from a fixed Seed, identical on rerun, with price paths. Types: hand-check, coin-flipper ×1,000, favourite buyer, sharp trader, thin wallet (29 bets), stop-loss trader (S1); steady sharp, lucky streak, forecaster, speed trader (S2); market maker, split-domain trader (S3).
- FR-14 (S1): Offline Mode. One setting; every Sample Dataset Wallet can be looked up with the network disconnected; anything else shows "Not available offline"; never calls the language model; its data is kept apart from online runs.

**Stage 2: Is skill worth following?**

- FR-16 (S2): Scan and Watchlist. Choose a Cut-off Date and size (default 200 `[ASSUMPTION]`), Scan the top Wallets by Real PnL before the date, see the Watchlist sorted by p-value with Minimum Luck Passes. Ranking uses only Positions resolved before the date. Candidates come from Market-anchored position lists (closed and open) of the funnel: Markets resolved in the 90 days before the date, top 100 by volume, shortlist 3 × size `[ASSUMPTION: 90, 100, 3×]`, then full fetch and ranking. The page states the population, "N of 100 Markets used", the shortlist size (approximate) and the Wallets not fully read. Minimum Luck Passes counts the Wallets that got a Verdict. Partly read Markets give no candidates ("not used: partial"); Wallets not fully read are kept and marked everywhere. Big Wallets ranked and tested on their latest 2,000 before the date. A new date means a new Scan; stored data reused. Offline Scan with the default date puts at least sharp trader, steady sharp, forecaster and speed trader on the Watchlist. Progress shown; interrupted Scans resume without refetching. The Watchlist is stored with Scan date and Cut-off Date, never sent anywhere.
- FR-17 (S2): Hold-up Test. Before-Cut-off Passers vs Comparison Group, both picked from the same Scan by the same rule on the before part only, both tested on the after part (first 2,000 per Wallet): Resolved Positions, Real PnL, p-value, Verdict per group. Minimum After-bets 10 `[ASSUMPTION]` in both groups; dropped counts shown; >20 pp `[ASSUMPTION]` difference in dropped share gives the warning (planted 60% vs 10% shows it). Steady-sharp Wallets pass after; lucky-streak Wallets show *No evidence of skill* after. Groups under 30 show *Not enough data*. The pooled after part shares one draw per Market (planted 7 Passers × 40 shared Markets: p < 0.05 in at most 7% of 1,000 runs). Not-fully-read counts shown.
- FR-18 (S2): Copy Test, in three parts. The page shows the Random Group Check first, then the per-Wallet numbers.
- FR-18a (S2): Follower PnL and Follower Return. Per Passer, over its Copy Sample (≤ 100 after Positions `[ASSUMPTION]`, drawn with the Seed), Follower PnL and Follower Return at 1, 5 and 30 minutes next to own Real PnL; each fill copied at its own time; positions with no price left out and counted; "priced N of M"; Spread Allowance 0.5 c `[ASSUMPTION]` and its limits stated (upper bound); per-Wallet numbers marked not luck-checked, 1 and 30 min marked extra with no Copy Verdict. Checks: speed trader ≤ 0 at 5 min; forecaster > 0 at 30 min; three-Position set with a fee, the Spread Allowance and a multi-fill Position matches a reference calculation made without the app's code to the cent.
- FR-18b (S2): Random Group Check at the Main Copy Delay (5 min): Passers' average Follower Return against 10,000 random groups from the Copy Pool; Copy p-value and Copy Verdict; *Not enough data* with no Passer in the Pool or fewer than 1,000 `[ASSUMPTION]` groups; only 5 min gives a Copy Verdict; "no random group did as well in 10,000 draws" wording; shared-Markets count shown. Checks: planted 10 forecasters + 100 coin-flippers p < 0.01; 1,000 planted coin-flipper Scans p < 0.05 in at most 7%; shared-Markets gate (10 Passers × 40 shared Markets ≤ 7%); Pool of 6 with 3 Passers shows *Not enough data*; same Seed same p.
- FR-18c (S2): Price history and fallback. One-minute prices only, never silently coarser, kept for good; the source checked daily; if one-minute prices for the default date are gone at the real-data run, the frozen 50-Wallet insurance pool is used, with its limits stated.

**Stage 3: Domains, Flags, Explanations** (parked, not built: PRD §6.1; marked here 2026-12-12)

- FR-15 (S3): Mock LLM Mode. One setting replaces the model with tag rules (a fixed map from Polymarket's event tags to Domains) and templates; on by default without a key; FR-19 and FR-23 tests pass without a key.
- FR-19 (S3): Classify Markets into politics, sports, crypto, macro, other. Each Market classified once, stored with source and date, reused; re-classifying is deliberate. 50 hand labels committed before any model output, never edited; ≥ 80% agreement `[ASSUMPTION]` for the model (if Haiku 5.5 misses, a larger model is tried and both reported); tag rules checked on other Markets. Failures: at most 3 tries per Market; an answer outside the five Domains is never stored; a Wallet with an unlabelled Market gets "Domains are not available: the language model did not answer." instead of the table (never *Other* by default; Edvard, 2026-11-18). Cost: one call per Market, stored; README shows the count and a cost estimate.
- FR-20 (S3): Domain Verdicts. Skill Test per Domain with ≥ 30 Resolved Positions, Bonferroni-corrected (× number of Domains tested, capped at 1). Split-domain Synthetic Wallet: crypto *Skilled (high confidence)*, sports *No evidence of skill*.
- FR-21 (S3): Domain table on the Verdict page: Domain, Resolved Positions, Domain Verdict.
- FR-22 (S3): Bot and market-maker Flag when at least 2 of 3 rules hold (both outcomes in ≥ 30% of Markets; sold ≥ 80% of shares bought; median buy-to-sell under 1 hour) `[ASSUMPTION]`; shown as "Likely market maker (heuristic, may be wrong)", never changes the Verdict. Synthetic market maker flagged; coin-flipper and sharp trader not.
- FR-23 (S3): Explanation of at most 60 words `[ASSUMPTION]` under the Verdict card, from the model or a template; the template if the model does not answer.
- FR-24 (S3): Explanation check. Same Verdict and odds phrase as the card, no banned words; a failing Explanation is replaced by the template and counted (SM-7). The words are the banned and "also avoided" lists in EXPERIENCE.md *Voice and Tone*, kept as one list in the code. Checks: a planted wrong Verdict is replaced; a planted Explanation with any listed word is replaced.

### NonFunctional Requirements

- NFR-1 Runnable from the README (PRD §8): from a fresh clone with uv installed, the app starts in at most 3 documented commands (install, load the Sample Dataset, start). The README lists prerequisites, exact commands, the address to open, how keys are set in `.env`, and each JavaScript file and what it does. A CI job runs these commands on a fresh checkout and checks a Sample Wallet's Verdict. A second, optional way is a container: two Docker commands start the app in Offline Mode with the Sample Dataset loaded, checked by a CI job on Linux (Story 9.1, 2026-11-28).
- NFR-2 Runs on Windows, macOS and Linux (PRD §8, AD-17): GitHub Actions on every push, three systems × Python 3.12 and 3.14; the whole suite runs network-blocked; any failing run fails the build.
- NFR-3 Runs locally (PRD §8, AD-23): a web page on the user's laptop, bound to 127.0.0.1, port 8044 `[ASSUMPTION]`, debug and reloader off; not hosted. In the container the app binds 127.0.0.1 too, behind a forwarder, and the port is published on the reader's own computer only (Story 9.1).
- NFR-4 Database (PRD §8, course requirement): cached Polymarket data, Domain labels, Scans and Watchlists in SQLite.
- NFR-5 Secrets (PRD §8): the model key only in `.env`, never committed; `.env.example` kept current; the key is never logged.
- NFR-6 Polite to Polymarket (PRD §8, AD-3): a stored lookup makes 0 network calls; at most 5 requests per second `[ASSUMPTION]`, one setting that can be turned down, values above 5 refused at startup.
- NFR-7 Testable core (PRD §8, AD-1): the Skill Test module has no network, web or model code; every FR with consequences has at least one automated test; each test names its FR or AD.
- NFR-8 Wording (PRD §8, UX Voice and Tone): never "guaranteed", "insider", "will win" about a Wallet, plus the UX avoided-words list; checked by a test over every template and fixed text.
- NFR-9 Accessibility (PRD §8, UX): the Verdict always as text, never by colour alone; the luck chart has a visible text alternative with Real PnL and the odds phrase; target WCAG 2.1 AA.
- NFR-10 Speed (SM-3): a lookup of a Wallet with up to 1,000 Resolved Positions from stored data returns a Verdict within 10 seconds on an ordinary laptop.
- NFR-11 Read-only (PRD §5, CLAUDE.md): only GET requests to public endpoints; no orders, no keys, nothing touching funds; no Copy or Follow buttons, alerts or advice.
- NFR-12 Each stage deliverable (PRD §6.1): a stage ends with all its tests passing and the README updated, so the project can be handed in after any stage.
- NFR-13 Honest reporting (SM-5, SM-C1 to SM-C3): every real-data result that is run (the stage 2 minimum's 10 Sample Wallets, and a live Hold-up Test and Copy Test if reached) is reported in the README whichever way it comes out; the share of Wallets rated skilled, Watchlist size and Explanation tone are never optimised.

### Additional Requirements

From the architecture spine (binding) and `spike/FINDINGS.md`:

- **No starter template.** Greenfield project from the Structural Seed: `src/liquidoracle/` with `records`, `web`, `services`, `core`, `data`; `__main__.py` with the commands `run`, `load-sample`, `make-synthetic`; `pyproject.toml`, `uv.lock`, `.python-version`, `.env.example`, `README.md`; `sample_data/`, `tests/`, `tests/online/`, `.github/workflows/`. Stack pinned in the spine (Python ≥ 3.12, uv 0.13.4, Flask 3.1.3, requests 2.34.2, numpy 2.5.4, anthropic 1.17.0, python-dotenv 1.2.4, pytest 9.1.1, pytest-socket 0.8.1). This is Epic 1 Story 1.
- AD-1: one-way layer imports, enforced by a test that parses every module (no network, database, web or model library in `core`).
- AD-2: only `data/polymarket.py` calls Polymarket (GET, public, Data API v2, Gamma, price-history routes; never v1); returns `records` types; a cursor walk sends identical parameters on every page (tested); only `data/model.py` calls the model.
- AD-3: one process-wide locked rate limiter; timeouts, 429, 503 and a Gamma/CloudFront 403 retried with back-off honouring `Retry-After`, then `PolymarketUnavailable`; other 4xx → `PolymarketBadRequest`, logged; a timed-out page restarts the walk with a smaller `limit`.
- AD-4: cache hit only when one complete snapshot covers the window and is under 24 hours old; no merging across snapshots; resolved Market records, fee schedules and price windows never expire; Domain labels keyed by (Market, source).
- AD-5: jobs table and one daemon worker thread started only by `liquidoracle run`; lookups run between any two Scan units; atomic claim; phases; states `queued/running/done/interrupted/stopped/failed`; `GET /jobs/<id>/progress`.
- AD-6: plain `sqlite3`, WAL, busy timeout, one connection per thread, `BEGIN IMMEDIATE`; one `schema.sql` with `PRAGMA user_version`; cache tables rebuilt on mismatch, Scans/results/referenced snapshots migrated; only `data/store.py` runs SQL.
- AD-7: resolved from Gamma; Cut-off Date = 00:00 UTC in one place; before part = Market resolved before; after part = first buy on or after the date in activity rows **and** positions-list `first_entry_at` not before it (changed 2026-10-23); fetch rules for both parts; `ACTIVITY_ROW_CAP` `[ASSUMPTION]` with the exact cap rule.
- AD-8: windows of 2,000 on each side (latest before, first after; lookup = latest overall), one client function `positions_near(wallet, cutoff, side, limit)`, cap before exclusions, window lines on the card.
- AD-9: candidates only from complete Market reads, always `sort_by=TIMESTAMP&sort_direction=ASC` (tested); `MARKET_ROW_CAP` `[ASSUMPTION]`; partial Markets not used; Wallets not fully read kept and flagged everywhere; only `PolymarketUnavailable` stops a job.
- AD-10: one source per number (positions lists; activity rows for shares held, first buy, fees, splits, sells; Gamma for resolution, fee schedule, start date; price history for the Copy Test).
- AD-11: one Position builder (`core/positions`) applying the exclusion reasons, returning window size, excluded per reason and tested count; thresholds use the tested count.
- AD-12: Own Fees from activity rows, checked against Gamma `feeSchedule` (listed rate or any whole-percent rate 1-10%, Story 2.8); failed fees stored, counted as 0, shown; never `entry_fees_usdc`.
- AD-13: one frozen settings object (flag > `.env` > default); Offline Mode gives `OfflineClient`, `TemplateModel` and `instance/offline.db`; live uses `instance/live.db`; Mock LLM Mode gives `TemplateModel`; no other mode branches; mode indicators on the page.
- AD-14: Sample Dataset = JSON of `records` types by one serializer; the generator writes fills first; coin-flippers regenerated by `load-sample`; synthetic anchor Markets so the offline funnel finds the expected Wallets; `load-sample` always writes `instance/offline.db` through the normal pipeline; round-trip test; price windows [t − 2 min, t + 32 min] per fill, packed ≤ 14 days; 50 MB test (25 MB until Story 2.6); **the committed set is rebuilt by one script from the raw capture, never trimmed by hand** (changed 2026-10-23).
- AD-15: explicit Seed; sort before drawing; per-unit generators from `SeedSequence` with a sha256 spawn key; never `hash()`, `random` or numpy global state; subprocess test with different `PYTHONHASHSEED`; Seed stored and shown.
- AD-16: model interface (`AnthropicModel`, `TemplateModel`); `LLM_MODEL` default `claude-haiku-5-5`, effort low; structured output limited to the Domain list; labels stored per (Market, source); the 80% gate; FR-24 check in `services`.
- AD-17: `--disable-socket` by default; online tests in `tests/online/`, never in CI; CI matrix plus the README-commands job; 1,000-repetition checks marked `slow`, in full on Linux 3.14, 100 repetitions elsewhere, with the determinism checks and a golden result on every job (Edvard, 2026-10-24).
- AD-18: server-rendered Jinja2 pages complete without JavaScript; SVG luck chart; plain JS files `theme.js`, `chart.js`, `copy-address.js`, `progress.js`, no bundler; IBM Plex Serif 600/700 WOFF2 with the OFL licence, `font-display: swap`.
- AD-19: Wallet fetches as complete snapshots (`fetch_id`, visible in one final step); per-Wallet fetch lock; a Scan freezes its snapshots and an as-of time.
- AD-20: one random draw per Market across all Wallets in a test; negative-risk events and ladders share a draw; undetected links measured and shown above 20%; planted ladder test; Copy Test shared-Markets count and planted gate.
- AD-21: the fixed Scan funnel and what the Scan page states.
- AD-22: every result carries a scope (`lookup`, `scan_whole`, `scan_before`, `holdup_after`, `…/domain:x`), `scan_id`, cut-off, Seed and `fetch_id`; pages read by the full key.
- AD-23: serving rules (127.0.0.1, `PORT` 8044, no debug or reloader, `load_dotenv=False`); in the container the same, behind a forwarder on port 8080 (Story 9.1).
- AD-24: one price-history client function (old CLOB route with 1-minute data, else `/v2/prices-history` with `bucket_seconds=60`; never coarser); `price_at(points, t)` = last point at or before t, at most 2 minutes old; windows never expire.
- AD-25: every number phrase from `core/phrases.py`; Domain phrases use the Bonferroni-adjusted p; `core` returns chart bins and the exact marker count.
- Conventions: Glossary names in code; lower-case proxy address, `condition_id`, `token_id`; UTC epoch seconds; money as float rounded only for display, tests to the cent; typed errors turned into EXPERIENCE.md messages; one progress JSON contract; settings never read deep in the code; standard logging, never the key; one banned-words list.
- From the Sample Dataset capture (2026-10-21 to 23, `spike/FINDINGS.md`), **approved by Edvard (2026-10-23) and now in the spine** (AD-3, AD-9, Conventions › Money):
  - P-1: a Market's position list contains Polymarket's own protocol contracts, which `/v2/positions?user=` refuses with 400 "protocol contract address". The Scan must drop them as candidates (not count them as "not fully read").
  - P-2: Gamma answered an empty 404 on every route during a 2-minute outage. AD-3 now retries an empty Gamma 404 on a list route like a 503, with all retries capped at 3 tries with back-off, then a clean `PolymarketUnavailable` that stops the job as resumable.
  - P-3: the p-value count "Simulations with PnL ≥ Real PnL" must count exact ties. Float sums in different order differ by tiny amounts (the AI's own estimate turned p ≈ 0.74 into 0.0002). The Skill Test should compare in whole cents (integers), which refines the "money as float" convention for the Skill Test's comparison.
- Also settled by the capture: a Market-anchored read with `sort_by=TIMESTAMP&sort_direction=ASC` works (100 Markets read; spine *Deferred* item); `/v2/activity` filters by Market with `condition` (`market` is refused) and accepts `end` with `sort_direction=DESC`.
- Sample Dataset inputs: the raw capture (about 1 GB; zip outside the repository with a SHA-256 file) is the source for the trim script; the committed dataset must be rebuilt from it by script (AD-14). CI checks only the committed set.

### UX Design Requirements

Stage marks as in EXPERIENCE.md. A page or element of a later stage is absent until that stage is built.

**Foundation (S1)**
- UX-DR1: Design tokens from DESIGN.md as CSS custom properties: every colour with its dark twin, typography roles, spacing scale, radii, breakpoints (900, 640, 400 px), component tokens; no other breakpoints; no green, no red for losses, no gradients.
- UX-DR2: Light and dark theme: starts in the dark theme (Edvard, 2026-11-20; was: the system setting); toggle button named "Dark theme" with a pressed state, 40 px round, moon/sun icon; the choice stored in the browser; still switches if storage is blocked (`theme.js`).
- UX-DR3: Bundled IBM Plex Serif (600, 700, WOFF2, OFL file beside it), first in the serif stack with the system serif fallbacks; nothing loaded from the internet.
- UX-DR4: Top bar on every page: logo and serif brand linking to *Check a wallet*; section links *Check a wallet* (S1) and *Scan wallets* (S2, absent until built), active one in accent with underline; theme toggle; Offline pill when Offline Mode is on. Below 640 px links wrap and tools move to their own row.
- UX-DR5: "Skip to content" as the first Tab stop on every page.
- UX-DR6: Logo and favicon from `mockups/logo/` (one colour, 32 px in the top bar, 16 px favicon that switches to the dark-theme blue).
- UX-DR7: Every surface has its own URL (`/`, `/wallet/0x…`, `/scans`, `/scans/<id>/watchlist`, `/scans/<id>/hold-up`, `/scans/<id>/copy-test`; the last two were written `/hold-up` and `/copy-test` here until 2026-12-12, the app has had them under their Scan since Stories 5.2 and 6.4, as EXPERIENCE.md says); unknown or malformed addresses show *Page not found* with a link to *Check a wallet*; browser back always works.
- UX-DR8: Page titles per surface, page name first ("Check a wallet · LiquidOracle", "Verdict · 0x7c3a…d3f5 · LiquidOracle", Scan pages with the Cut-off Date); page declares English; one main heading, headings in order; focus moves to the main heading on page change.
- UX-DR9: Interaction states: only clickable things react; hover and keyboard focus look the same plus the focus ring (2 px accent, 3 px offset); 120 ms transitions; buttons lift 1 px; one primary button per page; buttons never disabled in a way that drops focus.
- UX-DR10: Responsive: the three breakpoints' behaviour from EXPERIENCE.md; usable at 200% zoom and 320 px wide without sideways page scrolling; wide tables scroll inside a focusable, named scroll area.
- UX-DR11: Reduced motion: no fetching animation, button lift, chart build-up or marker drop; the chart shown complete.
- UX-DR12: Windows High Contrast: chart bars, evidence dots and progress fill keep their shape in system colours (`CanvasText`, `Highlight`).
- UX-DR13: Accessible forms and messages: visible labels tied to fields; error sentence under its field, tied as description, field marked invalid, read with a hidden "Error:"; focus to the first field in error; warnings read with a hidden "Warning:"; icons hidden from screen readers; polite live announcements only.
- UX-DR14: Number and phrase rules from one module (AD-25): odds phrase per FR-8; money `$12,340` / `−$1,240` with a real minus and no colour; Follower Return with one decimal and sign; counts in words and digits; the largest-bet sentence with its three edge cases.
- UX-DR15: On-screen words: "replay" for Simulation (except the FR-9 marker label), "bet"/"resolved bet" for Position/Resolved Position; Glossary terms capitalised; banned and avoided words list with its test (NFR-8).

**Lookup and Verdict page (S1)**
- UX-DR16: Lookup page: eyebrow "SKILL OR LUCK", title "Check a wallet", lede; address field card (label "Wallet address", monospace 48 px field, primary button "Check wallet", hint), 720 px column, focus in the field on open; spaces trimmed; errors "Enter a wallet address." and "This is not a valid wallet address. It should start with 0x and have 42 characters."; focus stays in the field.
- UX-DR16a (added 2026-12-12 by Edvard, as the one exception to the code freeze of 1 December; built on its own branch, not as a story): Lookup page picture: a still picture of an oracle in the sea behind the Lookup page only, night in the dark theme and day in the light theme, both served by the app; pinned to the window's bottom right; the whole staff with the logo shows in a maximised laptop window; the oracle is never behind the eyebrow, title or lede; cards over it stay solid; no picture below 1000 px or in Windows High Contrast; decoration only, nothing for a screen reader. It is the one exception to UX-DR1's "no gradients" (its edge fade) and it adds no layout breakpoint. Rules: DESIGN.md › Components › *Lookup page picture*.
- UX-DR17: Sample Wallets list (Offline Mode only): a card with two groups, *Real Wallets* (short monospace addresses) and *Synthetic Wallets* (names with the "synthetic" tag); full-width 48 px link rows with a chevron.
- UX-DR18: Offline pill "Offline Mode · sample data only" on every page in Offline Mode; "Not available offline. In Offline Mode only the Sample Wallets below can be checked."
- UX-DR19: Verdict page order: Verdict card, Explanation (S3), chart card, honesty notes card, Domain table (S3).
- UX-DR20: Verdict card: eyebrow "Wallet analysis", the Verdict hero as main heading (dots hidden from screen readers, read as "Verdict: …"; four variants including the dashed *Not enough data*), the odds phrase in the lede style, the address card on the right, a rule, the stats line ("212 resolved bets · Real PnL $40,180", "Data stored …"), the Exit PnL warning beside the stats when Exit PnL < 0; stacks below 900 px.
- UX-DR21: Address card with copy button (`copy-address.js`): "Copied" for 2 s and an announced status line; on failure the error "Copy failed. Select the address and press Ctrl+C." (⌘C on a Mac), announced, address text selected.
- UX-DR22: Fetching state: heading "Checking 0x7c3a…d3f5", pulsing dots (static with reduced motion), "Fetching trades from Polymarket…"; the page polls job progress (`progress.js`) and replaces the block with the Verdict, moving focus to the Verdict heading.
- UX-DR23: Verdict page states: no history (heading, sentence, link back); Polymarket not answering (heading; "Show stored data from …" only for a snapshot of the same view, else "Try again in a few minutes."); *Not enough data* ("12 resolved bets; at least 30 are needed for a Verdict (18 more)", no odds, no chart, honesty notes still shown); p above 0.5.
- UX-DR24: Chart card: title "Simulated results (10,000 replays with no edge)"; "About this chart" disclosure (in place, closed by default, three sentences); a hint line; the always-visible text alternative box with Real PnL and the odds phrase (plus "That is below all 10,000 replays." when the Real PnL is below every Simulation).
- UX-DR25: Luck chart as server-rendered SVG: centred on $0; axis always includes the Real PnL; end bins labelled "−$195,000 or less" / "$195,000 or more"; 3 px accent marker with dot and "This Wallet: $40,180" label; "above/below all 10,000 Simulations" when beyond; about 240 px tall (200 px below 640); short axis labels below 640 px, end labels hidden below 400 px; bars and axes hidden from screen readers.
- UX-DR26: Chart explore (`chart.js`): bar tooltip with range and count, stays on hover and 300 ms after, Esc hides (WCAG 1.4.13), never covers the marker; bars as one keyboard slider "Replays by result" (Left/Right, Page Up/Down by ten, Home/End) with a spoken value per bar.
- UX-DR27: Wallet marker button: highlights the tail bars and shows the tail label with the exact count ("2,500 of 10,000 replays did this well or better"; "No replay …"; "All 10,000 replays …"); click or Enter pins and announces "Highlight on", second click, Esc or slider unpins ("Highlight off").
- UX-DR28: Chart build-up once per view: bars grow left to right, then the marker drops in, under a second; skipped with reduced motion; complete without JavaScript.
- UX-DR29: Honesty notes card "What this test can't see": three columns (largest-bet share; "N of M positions held to resolution" and Exit PnL; fixed limits and "This is not financial advice."); then the "Left out of the test" line with counts per reason, fees not counted with total, and FR-11's sentences when they apply; then "Computed on … · Seed 44". Always shown, never collapsed; stacks below 900 px.

**Scan pages (S2)**
- UX-DR30: Scans page: New Scan form (Cut-off Date and Number of Wallets 10 to 500 `[ASSUMPTION]`, hints, "Start Scan"); errors "Choose a Cut-off Date.", "The Cut-off Date must be in the past.", "Enter a whole number from 10 to 500."; the "very few bets after this date" warning when the Cut-off Date is less than 90 days ago (Edvard, 2026-10-24); a rough time estimate under the Number of Wallets, computed from the planned request count; in Offline Mode the fields are read-only with an info box; while a Scan runs, an info box and an unavailable but focusable button; "No Scans yet …" empty state.
- UX-DR31: Scan list: run date, Cut-off Date, Wallets, Watchlist size, status text (Finished, Waiting to start, Running with step, Interrupted at, Stopped at …: Polymarket did not answer, Failed, Data rebuilt, cannot resume), under the heading "Your Scans" (Story 4.4); "Resume Scan (Cut-off Date …)" buttons with unique names for interrupted and stopped Scans; unfinished results not shown.
- UX-DR32: Scan progress: a real progress bar read as "84 of 200 Wallets checked", text naming the current step (Reading Markets, Fetching Wallets, Ranking, Hold-up Test, Copy Test with price counts); announcements at most every 10% and at the end; tab title "84/200 · Scan · LiquidOracle" while running (`scans.js`); the favicon progress ring slipped to deferred work (Edvard, 2026-11-26, Story 4.4).
- UX-DR33: Scan header and tabs: eyebrow "WALLET SCAN", title "Scan of N Wallets", ledes with Cut-off Date, run date, population, "N of 100 Markets used", Seed; a third line "Shortlist of about 600 by a quick profit estimate · 4 Wallets not fully read"; Scan summary card; a disclosure listing Markets "not used: partial"; tabs *Watchlist* · *Hold-up Test* · *Copy Test* as links in a navigation region named "Scan" with the current page marked (not an ARIA tab list).
- UX-DR34: Watchlist: table "Wallets rated Skilled (high confidence)" with Wallet (in-app link named "Open Verdict for Wallet …"), Verdict pill, Odds, Resolved bets, Real PnL; no rank column; caption on the sort; "Not fully read" tag with its tooltip; the Minimum Luck Passes info box; whole-row hover with the address as the one link; empty Watchlist sentence.
- UX-DR35: Hold-up Test: two group cards (Verdict pill, odds phrase, resolved bets counted, Real PnL, Wallets in group, dropped, not fully read), the note under them, the dropped-share warning above, and the states for no Passers, empty Comparison Group and a group too small.
- UX-DR36: Copy Test: Random Group Check first (Copy Verdict pill without dots, the Copy p-value phrase, shared-Markets line, not-fully-read count), then the per-Wallet table (1, 5, 30 min with "Extra information" tags on 1 and 30, caption "These per-Wallet numbers are not luck-checked …"), left-out counts per delay, the upper-bound sentence; *Not enough data* with its reason. (Since 2026-11-28: no Copy Verdict but *Not enough data* is shown while the shared-Markets gate fails, FR-18b. Planned again with Story 6.4 (Edvard, 2026-11-28 and 2026-11-29): the Copy p-value phrase is not on the page in any wording; the first card gives the Copy Pool's size, the Passers in it, the shared-Markets line and the not-fully-read count; the caption and the upper-bound sentence are the ones in Story 6.4's acceptance criteria; the "Run Copy Test" button is on the tab.)
- UX-DR37: Back link on the Verdict page when opened from a Watchlist or Copy Test: "← Back to Watchlist (Cut-off Date 1 July 2025)"; Verdict pages opened from a Scan show that Scan's result for that scope (AD-22), with the two-window line and "Computed on 1,234 bets around the Cut-off Date 1 July 2025 · Seed 44" in the honesty notes (Edvard, 2026-11-26, Story 4.5).

**Stage 3 additions**
- UX-DR38: Flag: compact warning box under the odds phrase, "⚠ Likely market maker (heuristic, may be wrong)"; never changes the Verdict.
- UX-DR39: Explanation card directly under the Verdict card, at most 60 words, "Template text" info tag whenever template text is shown.
- UX-DR40: Domain table with Domain, Resolved bets, Domain Verdict pill; note "Each Domain's odds are adjusted for testing several Domains."; info tag naming the label source; *Not enough data* rows; "Domains are not available: the language model did not answer." when the model fails.

### FR Coverage Map

| FR | Epic | What |
|---|---|---|
| FR-1 | 1, 2 | Lookup form and address checks (1); "no Polymarket history" from live data (2) |
| FR-2 | 2 | Fetch, 24-hour cache, Polymarket not answering, pacing |
| FR-3 | 1, 2 | Positions from fills, shares held, resolved rule, fully sold left out (1); both position lists and every exclusion reason on real data (2) |
| FR-4 | 1, 2 | Real PnL on Synthetic Wallets (1); independent reference calculations on three real Wallets, one with fees (2) |
| FR-5 | 1 | 10,000 Simulations, p-value, the five checks |
| FR-6 | 1 | Verdict thresholds, 29 vs 30 |
| FR-7 | 1 | Seed, identical results |
| FR-8 | 1 | Verdict card and odds phrase |
| FR-9 | 3 | Luck chart |
| FR-10 | 1 | Not enough data view |
| FR-11 | 3 | Honesty notes |
| FR-12 | 1, 2 | Synthetic part and size test (1); real Wallets, trim script, default Cut-off Date (2); real Wallets' before and after windows (4, Story 4.7) |
| FR-13 | 1, 4, 5, 6, 7, 8 | S1 types (1); steady sharp, forecaster, speed trader, anchor Markets (4); lucky streak (5); forecaster and speed-trader price paths used (6); split-domain (7); market maker (8) |
| FR-14 | 1 | Offline Mode |
| FR-15 | 7 | Mock LLM Mode |
| FR-16 | 4 | Scan and Watchlist |
| FR-17 | 5 | Hold-up Test |
| FR-18a | 6 | Follower PnL and Follower Return |
| FR-18b | 6 | Random Group Check |
| FR-18c | 6 | Price history and the insurance-pool fallback |
| FR-19 | 7 | Classify Markets |
| FR-20 | 7 | Domain Verdicts |
| FR-21 | 7 | Domain table |
| FR-22 | 8 | Flag |
| FR-23 | 8 | Explanation |
| FR-24 | 8 | Explanation check |

## Epic List

### Epic 1: Check a synthetic Wallet offline (S1, target 5 to 10 Nov)
The examiner clones the repository, runs the three README commands, picks a Synthetic Wallet in Offline Mode and sees a correct Verdict card; the tests pass in CI on Windows, macOS and Linux. The Skill Test, the riskiest part, is built and proven first, on Wallets with known answers.
**FRs covered:** FR-1 (form and checks), FR-3 (basic), FR-4 (synthetic), FR-5, FR-6, FR-7, FR-8, FR-10, FR-12 (synthetic part), FR-13 (S1 types), FR-14

### Epic 2: Check a real Wallet (S1, target 11 to 13 and 17 to 19 Nov)
The user pastes any Polymarket address and gets a Verdict from live data; a second lookup is instant, outages are handled, and the 10 real Sample Wallets work offline.
**FRs covered:** FR-1 (no history), FR-2, FR-3 (all exclusions), FR-4 (independent reference calculations), FR-12 (real Wallets)

### Epic 3: A Verdict you can trust (S1, target 20 to 23 Nov)
The user sees the luck chart with the Wallet's marker and its text alternative, and the honesty notes; the page works by keyboard and screen reader, in both themes and at any width. Stage 1 is done: all tests pass and the README is updated.
**FRs covered:** FR-9, FR-11

### Epic 4: Scan for skilled Wallets (S2, target 24 to 26 Nov)
The user chooses a Cut-off Date, runs a Scan that can be left, interrupted and resumed, and sees the Watchlist with the Minimum Luck Passes and the population tested.
**FRs covered:** FR-16, FR-13 (S2 types)

### Epic 5: Does the skill last? Hold-up Test (S2, target 27 to 28 Nov)
The user compares the Before-Cut-off Passers with the Comparison Group on the bets after the Cut-off Date. Epics 4 and 5 are the stage 2 minimum (PRD §6.1).
**FRs covered:** FR-17

### Epic 6: Could a late follower have profited? Copy Test (S2, target 29 Nov to 1 Dec)
The user sees Follower PnL and Follower Return at 1, 5 and 30 minutes and the Random Group Check; a Copy Test on real data is run and reported (SM-5). Stage 2 is done. Beyond the stage 2 minimum (PRD §6.1).
**FRs covered:** FR-18a, FR-18b, FR-18c

### Epic 7: Where is the edge? Domain Verdicts (S3, parked 20 Nov: picked back up only if all of stage 2 is done before 1 Dec)
The user sees a Domain table on the Verdict page, with or without a model key.
**FRs covered:** FR-15, FR-19, FR-20, FR-21

### Epic 8: Bots and plain-language explanations (S3, parked 20 Nov: only after Epic 7, if all of stage 2 is done before 1 Dec)
The user sees a market-maker Flag where it applies and a checked Explanation of at most 60 words.
**FRs covered:** FR-22, FR-23, FR-24

### Epic 9: Start it the same way anywhere (added 28 Nov, before Story 6.3)
A reader with Docker and nothing else builds one image and starts the app in Offline Mode, the same on any machine. Outside the stages: it adds no feature of the app and changes no code under `src/`.
**NFRs covered:** NFR-1 (second way), NFR-3

## Epic 1: Check a synthetic Wallet offline

The examiner clones the repository, runs the three README commands, picks a Synthetic Wallet in Offline Mode and sees a correct Verdict card; the tests pass in CI on Windows, macOS and Linux. The Synthetic Wallets with known answers are built before the Skill Test that must match them (Edvard, 2026-10-24). If the epic runs late, only the polish in Story 1.7 moves later within stage 1; Story 1.5 stays before 1.7, because the Verdict card needs its phrases, and Story 1.4's checks are never cut.

### Story 1.1: Project skeleton that starts

As the examiner,
I want to install and start the app with a few documented commands,
So that I can see it run on my own machine before anything else is built.

**Acceptance Criteria:**

**Given** a fresh clone with uv installed
**When** I run `uv sync` and `uv run liquidoracle run`
**Then** a placeholder *Check a wallet* page is served at `http://127.0.0.1:8044`, bound to 127.0.0.1 only, with debug and the reloader off and `load_dotenv=False` (AD-23, NFR-3)
**And** the repository follows the spine's Structural Seed: `src/liquidoracle/` with `records`, `web`, `services`, `core`, `data`, `__main__.py` (commands `run`, `load-sample`, `make-synthetic`; the last two report "not built yet"), `pyproject.toml`, `uv.lock`, `.python-version`, `.env.example`, `tests/`, `tests/online/`, with the pinned stack versions.

**Given** the app starts
**When** settings are read
**Then** one frozen settings object is built once, with priority command-line flag, then `.env`, then the default (AD-13), holding at least `PORT` (8044), `SEED`, `POLYMARKET_REQUESTS_PER_SECOND` (5), `OFFLINE` and `ANTHROPIC_API_KEY`
**And** a `POLYMARKET_REQUESTS_PER_SECOND` above 5 stops the start with a plain message (NFR-6)
**And** `.env.example` lists every key, and no code outside `__main__` and `settings` reads the environment.

**Given** the test suite
**When** it runs
**Then** every test runs with sockets blocked (`--disable-socket`), a planted test that opens a socket fails, and `tests/online/` is marked and excluded (AD-17)
**And** the import-rule test parses every module and fails on a planted forbidden import, such as `requests` inside `core` (AD-1).

**Given** a push to GitHub
**When** CI runs
**Then** `uv sync --locked` and `uv run pytest` run on Windows, macOS and Linux with Python 3.12 and 3.14, and a failure on any of them fails the build (NFR-2)
**And** each test names the FR or AD it checks in its docstring or marker (Conventions, NFR-7)
**And** a `slow` marker exists: marked checks run their full 1,000 repetitions on Linux with Python 3.14 and 100 repetitions on the other five jobs, set by one option, never by skipping (AD-17)
**And** if the course organisation blocks GitHub Actions, this is found on the first push and raised with Edvard (open risk from architecture).

**Given** the README
**When** a new reader opens it
**Then** it states the prerequisite (uv), the install line, the start command and the address to open.

### Story 1.2: Positions from fills

As a user checking a Wallet,
I want its fills combined into bets by one set of rules,
So that the Verdict rests on the bets the Wallet really held to resolution.

**Acceptance Criteria:**

**Given** the shared record types (`Position`, `ActivityRow`, `Market`, `PricePoint`) in `records`, with no app imports (AD-1)
**When** several BUY fills of the same outcome in the same Market are built
**Then** they form one Position whose Entry Price is the share-weighted average price of its BUY fills, which sells do not change (FR-3; AD-10, Edvard, 2026-11-11)
**And** shares held at resolution = Σ bought − Σ sold for that token, from activity rows; REDEEM rows are never a share source (AD-10).

**Given** a Market
**When** the builder decides whether it is resolved
**Then** it is resolved only when the Market data says closed, its outcome prices are exactly {0, 1}, and it has a resolution time; anything else is left out as "unclear resolution" (AD-7).

**Given** Positions with sells
**When** they are built
**Then** a fully sold Position is left out as "sold before resolution" and counted (FR-3)
**And** a partly sold Position enters with the shares still held at the original Entry Price, and its sold shares count toward Exit PnL = Σ shares sold × (sell price − p) (Glossary)
**And** a Position whose shares held are not within 0 < s ≤ shares bought is left out as "not explained" (AD-11)
**And** a Position with less than 1% of its bought shares and fewer than 1 share held is a Sliver: returned apart, its money kept for Real PnL and the Simulations, and counted neither as tested nor as left out (PRD Glossary, AD-11; Edvard, 2026-11-11).

**Given** a Market where the Wallet has a SPLIT, MERGE or CONVERSION row
**When** it is built
**Then** that Market's Positions are left out as "split or merged" (AD-11; planted rows in the test).

**Given** a buy fill in a Market with fees
**When** its Own Fee is computed
**Then** it is cash paid − shares × price (AD-12); the check against the Market's fee schedule is added in Epic 2.

**Given** any set of fills
**When** the builder runs
**Then** `core/positions` is the only code that builds Positions, and it returns the window size, the excluded count per reason, the tested count and the tested Positions (AD-11)
**And** it is a pure function with a test for each rule above.

### Story 1.3: Synthetic Wallets with known answers

As the examiner,
I want made-up Wallets whose correct Verdict is known in advance,
So that the Skill Test can be checked against answers fixed before it was written.

**Acceptance Criteria:**

**Given** `uv run liquidoracle make-synthetic`
**When** it runs
**Then** it generates the stage 1 types of FR-13: hand-check (10 bets at 0.50, all won), coin-flipper (1,000 Wallets of 100 bets, prices uniform from 0.10 to 0.90, outcomes drawn at those prices), favourite buyer (100 at 0.90, exactly 90 won), sharp trader (100 at 0.50, exactly 70 won), thin wallet (29 Resolved Positions), stop-loss trader (100 at 0.50 with no edge; the price moves fairly and bets that fall to 0.25 are sold there: 67 sold, 17 of them in Markets their side later won, and 33 held, all won; Edvard, 2026-11-13), with the price paths these need
**And** it writes fills (activity rows) first and derives the positions lists and Markets from them with the one serializer, using its own fixed constant, not the `SEED` setting (AD-14)
**And** every tested synthetic Position has its own Market.

**Given** the generator
**When** it runs twice
**Then** the output files are byte-identical (FR-13).

**Given** each generated Wallet
**When** it goes through the Story 1.2 builder
**Then** a test confirms the intended bets: sharp trader 100 Resolved Positions at 0.50 with exactly 70 won; favourite buyer 100 at 0.90 with exactly 90 won; hand-check 10 won at 0.50; thin wallet 29; stop-loss trader 33 held, all won, and 67 sold at 0.25, each with negative Exit PnL
**And** each type's expected Verdict and p-value range from the FR-13 table is stored as a fixture next to it, before the Skill Test exists.

**Given** the 1,000 coin-flippers
**When** the repository is committed
**Then** they are not in it; only the small Synthetic Wallets are, and the coin-flippers are regenerated on load (FR-12, Story 1.6).

### Story 1.4: The Skill Test

As a user,
I want a Wallet's result compared with 10,000 replays of pure luck,
So that the Verdict says how often a trader with no edge would do as well.

**Acceptance Criteria:**

**Given** a set of Resolved Positions
**When** the Skill Test runs
**Then** Real PnL = Σ s · (o − p) − Own Fees over the tested Positions and the Slivers (FR-4), equal to the Synthetic Wallets' hand values to the cent; Slivers are simulated too but never counted toward the 30 minimum (Story 1.2; Edvard, 2026-11-11)
**And** each of 10,000 Simulations draws one uniform U per Market, shared by every Position in that Market (one side wins when U < p, the other when U > 1 − p), so each Position wins with probability equal to its Entry Price (AD-20)
**And** for the p-value only, win and loss amounts are rounded to whole cents once, with Own Fees left out, and the real result and every Simulation sum those integers, so p = (1 + number of Simulations ≥ the real result) / 10,001 counts ties exactly (FR-5; Conventions › Money, P-3)
**And** the Real PnL shown and stored is the exact sum, never the rounded one, and a test on a Wallet with many small fractional amounts shows the two differ while the exact one matches its hand value to the cent (FR-4; Edvard, 2026-11-05).

**Given** the Story 1.3 fixtures
**When** the checks run
**Then** hand-check p is between 0.0003 and 0.002, checked on the engine directly because its 10 bets are below the 30-bet minimum (FR-13); sharp trader p < 0.01; favourite buyer p ≥ 0.05; across the 1,000 coin-flippers p < 0.05 for at most 7% and p < 0.01 for at most 2% (FR-5)
**And** adding a fixed fee to every Position of a Synthetic Wallet lowers Real PnL by exactly the total fee and leaves the p-value and Verdict unchanged for the same Seed (FR-5)
**And** a Wallet whose bets all won at prices near 1 gets a p-value within sampling error of the product of its prices (the tie test).

**Given** a p-value
**When** the Verdict is chosen
**Then** p < 0.01 gives *Skilled (high confidence)*, p < 0.05 *Likely skilled*, otherwise *No evidence of skill*; 29 Resolved Positions give *Not enough data* and no p-value, 30 give a Verdict (FR-6).

**Given** the engine-level path the hand-check uses to skip the 30-bet minimum
**When** any code outside the tests runs a Skill Test
**Then** it can only call the public Skill Test function, which always applies the minimum and has no parameter or setting that turns it off; the engine-level function is private to `core/skilltest` and only the tests call it
**And** a rule test fails if any module outside `core/skilltest` and the tests references the engine-level function; it covers `services` and `web` as soon as they exist (Edvard, 2026-10-24).

**Given** the same data and Seed
**When** the test runs again, also in two subprocesses with different `PYTHONHASHSEED` values
**Then** the p-value and Verdict are identical (FR-7)
**And** a stored golden result, the exact count of Simulations at or above the Real PnL for fixed Synthetic Wallets and a fixed Seed, is reproduced exactly on every CI job, so a system that sums differently fails (AD-17)
**And** the 1,000 coin-flipper check is marked `slow`; on the other jobs it runs on 100 coin-flippers with the same 10,000 Simulations each, and the determinism checks are never reduced (AD-17)
**And** Positions are sorted by (`condition_id`, `token_id`) before drawing, each random unit gets its own generator from `SeedSequence(SEED, spawn_key=core.rng.spawn_key(purpose, id))`, and neither `random`, numpy's global state nor `hash()` is used (AD-15).

**Given** `core/skilltest`
**When** the import-rule test runs
**Then** it imports only `records`, the standard library and numpy (AD-1)
**And** a result stores its Seed, scope `lookup`, counts, the chart bins and the exact count of Simulations at or above the Real PnL (AD-22, AD-25), and the time for a 1,000-Position Wallet is measured and noted (NFR-10).

### Story 1.5: Number phrases in one place

As a user,
I want odds and money written the same way everywhere,
So that the card, the chart and later the Explanation never disagree.

**Acceptance Criteria:**

**Given** `core/phrases.py` (AD-25)
**When** a p-value is phrased
**Then** it gives "about 1 time in N" with N = 1/p to 2 significant figures and a whole number below 10, so never a decimal (0.0033 gives "about 1 time in 300", 0.0099 "about 1 time in 100", 0.25 "about 1 time in 4", 0.45 "about 1 time in 2", 0.11 "about 1 time in 9"), "fewer than 1 time in 10,000" when no Simulation reached the Real PnL and for 1/10,001, and "more than half the time" above 0.5 (FR-8)
**And** money is written `$12,340` and `−$1,240` with a real minus sign (UX-DR14)
**And** the *Not enough data* sentence reads "12 resolved bets; at least 30 are needed for a Verdict (18 more)" (FR-10).

**Given** later stories that need a number phrase
**When** they add one
**Then** they add it to this module, which the templates, the FR-24 check and the tests all use.

### Story 1.6: Offline Mode and loading the Sample Dataset

As the examiner,
I want to load the Sample Dataset and run the app with no network and no keys,
So that I can check it without Polymarket or our accounts.

**Acceptance Criteria:**

**Given** `uv run liquidoracle load-sample`
**When** it runs
**Then** it always writes `instance/offline.db` (git-ignored), whatever the flags, through the normal fetch pipeline with `OfflineClient` (AD-14), and regenerates the 1,000 coin-flippers into `instance/` from the generator's constant
**And** `OfflineClient` returns the same `records` types through the same client interface the live client implements in Epic 2 (AD-2).

**Given** the store
**When** data is saved
**Then** only `data/store.py` runs SQL, with plain `sqlite3`, WAL mode, a busy timeout, one connection per thread and `BEGIN IMMEDIATE` (AD-6, NFR-4)
**And** `schema.sql` creates only the tables this epic needs, with `PRAGMA user_version`
**And** a Wallet's data is written as a snapshot with a `fetch_id` that becomes visible in one final step (AD-19).

**Given** Offline Mode (`--offline` or `OFFLINE=true`)
**When** the app runs
**Then** services get `OfflineClient` and `instance/offline.db`, nothing else branches on the mode (AD-13), and looking up an address outside the Sample Dataset raises `NotAvailableOffline` (FR-14).

**Given** the round-trip test
**When** generator → `OfflineClient` → pipeline → Skill Test runs with sockets blocked
**Then** every Synthetic Wallet gets its intended bets and its expected Verdict from the Story 1.3 fixtures (AD-14)
**And** a test fails if the committed Sample Dataset exceeds 25 MB (FR-12); raised to 50 MB in Story 2.6.

### Story 1.7: Check a wallet and see its Verdict card

As the examiner,
I want to pick a Sample Wallet on the start page and see its Verdict card,
So that I can see the app's answer for a Wallet whose correct answer I know.

**Acceptance Criteria:**

**Given** the *Check a wallet* page (UX-DR16)
**When** it opens
**Then** it shows the eyebrow "SKILL OR LUCK", the title, the lede and the address field card, with focus in the field
**And** an empty submit shows "Enter a wallet address.", a wrong format shows "This is not a valid wallet address. It should start with 0x and have 42 characters.", nothing is fetched, the field is marked invalid with the error tied to it, and focus stays in the field (FR-1, UX-DR13)
**And** leading and trailing spaces are removed, and a valid address opens `/wallet/0x…` in lower case.

**Given** Offline Mode
**When** any page opens
**Then** the top bar shows the Offline pill "Offline Mode · sample data only" (UX-DR18), and the Lookup page shows the Sample Wallets list with the *Synthetic Wallets* group, each tagged "synthetic" (UX-DR17; the *Real Wallets* group arrives in Epic 2)
**And** an address outside the Sample Dataset shows "Not available offline. In Offline Mode only the Sample Wallets below can be checked." (FR-14).

**Given** a Sample Wallet with a Verdict
**When** its Verdict page opens
**Then** the Verdict card shows the eyebrow, the Verdict hero as the page's main heading read as "Verdict: …" with the dots hidden from screen readers (all four variants), the odds phrase from `core/phrases`, and the stats line "N resolved bets · Real PnL $X" with "Data stored …" (FR-8, UX-DR20)
**And** the sharp trader shows *Skilled (high confidence)* and a coin-flipper the tests expect not to pass shows *No evidence of skill* (UJ-3).

**Given** the thin wallet
**When** its Verdict page opens
**Then** it shows the dashed *Not enough data* hero and "29 resolved bets; at least 30 are needed for a Verdict (1 more)", with no odds phrase and no chart (FR-10, UX-DR23)
**And** this proves Story 1.4's bypass is off on the normal path: the hand-check Wallet (10 bets) and the thin wallet (29) get *Not enough data* and no p-value through the lookup service and their Verdict pages (Edvard, 2026-10-24).

**Given** any page
**When** it renders
**Then** it is complete without JavaScript (AD-18), declares English, has one main heading, "Skip to content" as the first Tab stop, the top bar with the logo and the *Check a wallet* link, and its tab title (UX-DR4, UX-DR5, UX-DR8)
**And** the logo (32 px in the top bar) and the favicon come from `mockups/logo/`, one colour, the favicon switching to the dark-theme blue in a dark browser (UX-DR6)
**And** a bad address such as `/wallet/abc` shows *Page not found* with a link to *Check a wallet* (UX-DR7)
**And** colours, type and spacing come from the DESIGN.md tokens, and IBM Plex Serif 600/700 is served locally with its OFL licence, with nothing loaded from the internet (UX-DR1, UX-DR3)
**And** a test over every template and fixed text fails on a banned or avoided word (NFR-8).

**Given** a fresh checkout
**When** CI runs the README's three commands (`uv sync`, `uv run liquidoracle load-sample`, `uv run liquidoracle run --offline`) and requests the sharp trader's Verdict page
**Then** the page contains "Skilled (high confidence)" (NFR-1, AD-17)
**And** the README lists these commands, the prerequisites and the address to open.

**Polish that may move later within stage 1 if Epic 1 runs late:** the dark theme and its toggle (UX-DR2), hover and lift states (UX-DR9), and the responsive details (UX-DR10). They are then done in Epic 3. **Moved to Story 3.4** (Edvard, 2026-11-20, at the stage 1 checkpoint: Epic 1 ran late). Story 1.7 keeps a plain focus ring, because that is accessibility, not polish. **Later the same day Edvard pulled the dark theme and its toggle (UX-DR2) back into Story 1.7**, dark by default: no dark theme was a dealbreaker for him. Hover and lift (UX-DR9) and the responsive details (UX-DR10) stay in Story 3.4.

## Epic 2: Check a real Wallet

The user pastes any Polymarket address and gets a Verdict from live data; a second lookup is instant, outages are handled, and the 10 real Sample Wallets work offline. Also holds the two items moved from Epic 1: ladders and the measured share of undetected links (AD-20). If the epic runs late, ladder detection in Story 2.4 slips first, because the measured share then reports ladders as possibly linked and nothing becomes wrong; negative-risk coupling never slips (Edvard, 2026-10-24).

### Story 2.1: Polymarket client, read-only and polite

As a user,
I want the app to read Polymarket's public data carefully and never anything else,
So that lookups work, outages are handled, and the app never touches a wallet or overloads the service.

**Acceptance Criteria:**

**Given** `data/polymarket.py`
**When** any code needs Polymarket data
**Then** only this module makes the request, as a GET to a public Data API v2 or Gamma endpoint with no keys, never Data API v1 (AD-2, NFR-11); a test fails on a v1 URL or a non-GET request
**And** it returns `records` types, and nothing above `data/` sees raw JSON.

**Given** a cursor-paged list
**When** the client walks its pages
**Then** every page is requested with identical parameters apart from the cursor (AD-2, tested)
**And** a page that times out mid-walk restarts the walk with a smaller `limit`; if that also fails, the read is marked partial (AD-3).

**Given** two threads making requests
**When** they run at the same time
**Then** one process-wide limiter guarded by a lock keeps the combined pace at or below `POLYMARKET_REQUESTS_PER_SECOND` (AD-3, NFR-6, tested with a fake clock).

**Given** a timeout, 429, 503, a Gamma or CloudFront 403, or an empty Gamma 404 on a list route, or a 500, 502, 504 or failed connection (Edvard, 2026-11-20)
**When** it happens
**Then** the request is retried at most 3 tries in all; a `Retry-After` header is waited out exactly instead of the client's own back-off, unless it is longer than 60 s, which raises `PolymarketUnavailable` at once (Edvard, 2026-11-20); after the third try `PolymarketUnavailable` is raised (AD-3, the one retry policy)
**And** any other 4xx raises `PolymarketBadRequest` and is logged; a 400 "protocol contract address" is raised as its own kind, for the Scan in Epic 4 (AD-9)
**And** all of this is tested against a fake transport, with sockets blocked.

**Given** `tests/online/`
**When** a developer runs it by hand
**Then** one smoke test fetches a known Sample Wallet's first page live; it never runs in CI (AD-17).

### Story 2.2: A Wallet's bets as one complete snapshot

As a user,
I want the app to fetch a Wallet's latest 2,000 bets in resolved Markets in one complete piece,
So that the Verdict never rests on a half-finished fetch or on bets from the wrong time.

**Acceptance Criteria:**

**Given** a lookup with no Cut-off Date
**When** `positions_near(wallet, cutoff=None, side, limit=2000)` runs (AD-8, the one client function)
**Then** it reads the OPEN list in full and the CLOSED list newest-first by `TIMESTAMP` with no `end` bound, stopping when a page's oldest `last_event_at` is earlier than the 2,000th-latest resolution time collected (AD-7)
**And** the window is the latest 2,000 Positions in resolved Markets by resolution time, with the cap applied before exclusions (AD-8).

**Given** the window's Markets
**When** their data is fetched
**Then** Gamma is asked for 20 Markets per request with `include_tag=true`, and resolution, resolution time (`closedTime`, never `last_event_at`), outcomes, fee schedule, start date and event tags come only from Gamma (AD-7, AD-10; tags used from Story 7.1; AI's proposal, Edvard confirmed, 2026-11-05)
**And** this read is not run on the Sample Wallets until Edvard's definitions and labels are committed, because it would fetch tags for the events behind his 50 hand-label Markets (FR-19; Edvard's rule, 2026-11-05)
**And** records of resolved Markets and their fee schedules never expire once stored; records of open Markets expire with the Wallet lists (AD-4).

**Given** the window
**When** its activity is read
**Then** the read uses types TRADE, REDEEM, SPLIT, MERGE, CONVERSION, sends `start` and `limit` explicitly, drops `is_combo` rows, and covers the earliest Gamma start date to the latest `closedTime` among the window's Markets (AD-7, AD-10)
**And** on reaching `ACTIVITY_ROW_CAP` (150,000 rows, the Sample Dataset capture's cap; Edvard, 2026-11-20), exactly the Positions whose Market `closedTime` lies after the last row read are left out as "not fully read" (AD-7, AD-11)
**And** identical-looking rows are kept as separate fills, never de-duplicated.

**Given** a fetch
**When** it writes to the store
**Then** it is a snapshot with a `fetch_id` that becomes visible in one final step, readers see only complete snapshots, and a per-Wallet lock shared by web threads and the worker allows one fetch of a Wallet at a time (AD-19)
**And** the new tables this needs are added to `schema.sql` with a raised `user_version` (AD-6)
**And** the rules are tested on small fixtures cut from the real capture by a script, through a fake transport.

### Story 2.3: Every exclusion and fee on real data

As a user,
I want every bet the test cannot judge fairly left out, counted and named,
So that the Verdict is honest about what it rests on.

**Acceptance Criteria:**

**Given** real data
**When** the builder runs
**Then** it also leaves out, with one stored reason each: a token found only in activity rows; a Position whose share gap between the positions list and activity is above 1% `[ASSUMPTION]`, storing the gap's size; a Position left unread by a capped or refused read ("not fully read"); a Market with unclear resolution (FR-3, AD-11)
**And** the same rules apply before and after the Cut-off Date (tested on both sides).

**Given** a buy fill in a Market with fees enabled
**When** its Own Fee is checked against the Market's Gamma `feeSchedule` (rate and exponent) with a rounding tolerance
**Then** a fee that passes counts in Real PnL; a maker fill's fee of 0 passes; a negative Own Fee fails (moved here from Story 2.2, Edvard, 2026-11-20; since Story 2.3 the Skill Test also refuses one); a fee that fails is stored with its value, counts as 0, keeps its Position in the test, and is counted with its recorded total for the card (AD-12)
**And** v2's `entry_fees_usdc` is never used.

**Given** fixtures cut from the real capture
**When** the tests run
**Then** 0x729806's split and merge Markets are left out as "split or merged", 0x94884d's unredeemed losers from the OPEN list count as losses, and the fee Wallets' fees pass the schedule check, except fees paid before Polymarket lowered a Market's rate (Gamma shows only today's rate): 0x091596's $44.31 at 5% in a Market now at 3%, and 7 of 0x0f4b0a's fees ($0.28) at 4-5% in Markets now at 1%. These fail, count as 0 and are counted (Edvard, 2026-11-21: the check stays strict; reversed in Story 2.8 on 2026-11-23)
**And** the share of Positions left out is available to the card, with the over-10% flag (FR-11).

### Story 2.4: Linked bets on real data

As a user,
I want bets that depend on the same result to win and lose together in the replays,
So that a Wallet is not credited with independent evidence it does not have.

**Acceptance Criteria:**

**Given** the Markets of one negative-risk event (only one can win)
**When** the Skill Test simulates them
**Then** they share one uniform U split into disjoint intervals by price, each Market keeps a win chance equal to its price, and at most one wins per Simulation (AD-20; tested on a planted event of three Markets); this extends Story 1.4's per-Market draw and never slips
**And** a CONVERSION row, which names the event rather than a Market, is kept in the window and leaves out every Position of its event as "split or merged" (AD-11; Edvard, 2026-11-21).

**Given** a ladder (same underlying, same resolution date, different thresholds)
**When** it is detected
**Then** its Markets share one U with nested intervals ordered by price, and a planted ladder Wallet has a test (AD-20)
**And** if this part slips, ladders are simply counted in the measured share below. (Slipped, Edvard, 2026-11-21: Gamma gives no threshold number, so detection would mean parsing question text.)

**Given** a result
**When** it is stored
**Then** it stores the share of tested Positions whose Gamma event holds another tested Position not coupled above, for the FR-11 note over 20% `[ASSUMPTION]` (AD-20)
**And** the share is computed for the fixture Wallets and noted, whatever it comes out as; the 10 real Sample Wallets' share moves to Story 2.6, which first builds their Gamma records (Edvard, 2026-11-21).

### Story 2.5: Look up a live Wallet

As a user,
I want to paste any Polymarket address and get its Verdict, quickly the second time,
So that I can check a Wallet before copying it, even when Polymarket is having trouble.

**Acceptance Criteria:**

**Given** an address with no fresh stored snapshot
**When** the user looks it up
**Then** a `job` row is inserted (`queued`) and the Verdict page shows the fetching state: the heading "Checking 0x7c3a…d3f5", the fetching indicator and "Fetching trades from Polymarket…" (UX-DR22)
**And** one daemon worker thread, started only by `liquidoracle run`, claims the job with one atomic update checking `rowcount == 1`, and runs waiting lookups before anything else (AD-5)
**And** `progress.js` polls `GET /jobs/<id>/progress` (`{status, phase, done, total, message}`); when the job is done the Verdict replaces the block and focus moves to the Verdict heading; without JavaScript a plain link reloads the page
**And** a job left `running` at startup becomes `interrupted`.

**Given** a lookup of the same Wallet within 24 hours of a complete snapshot that covers the window
**When** it runs
**Then** it makes 0 network calls, counted through the fake transport (FR-2, AD-4)
**And** the card shows "Data stored …" with the snapshot's date.

**Given** a valid address with no Polymarket history
**When** it is looked up
**Then** the page shows the heading "No Polymarket history found", "No Polymarket history found for this address.", the hint to use the address on the Polymarket profile page, and a link back to *Check a wallet* (FR-1, UX-DR23).

**Given** Polymarket not answering (`PolymarketUnavailable`)
**When** a lookup needs it
**Then** the page shows the heading "Polymarket did not answer" and the button "Show stored data from …" only when a snapshot of the same view exists, otherwise "Try again in a few minutes."; a snapshot of another view is never offered (FR-2, AD-4)
**And** no page ever shows a raw exception.

**Given** a 1,000-Position Wallet's stored data (made up for the test: the real Sample Wallets arrive in Story 2.6; Edvard, 2026-11-21)
**When** its Verdict is computed
**Then** it returns its Verdict within 10 seconds, measured and noted (NFR-10); Story 2.6 measures the real Wallets again.

Notes (Story 2.5, 2026-11-21): "no history" means both positions lists are empty (Data API v2 answers an unused address with 200 and empty lists, checked live); a Wallet with only open bets gets the normal *Not enough data* Verdict. Offline Mode queues no jobs: its stored snapshots never go stale, since there is nothing to refresh them from.

### Story 2.6: Real Wallets in the Sample Dataset

As the examiner,
I want the 10 real Wallets in the Sample Dataset, built in a way I can repeat,
So that I can check real results offline and see how the committed data was made.

**Acceptance Criteria:**

**Given** the raw capture zip and its additions file (both kept outside the repository)
**When** the build-sample script runs on them
**Then** it first checks each against its SHA-256 file and refuses to run on a mismatch
**And** it reads the 10 Sample Wallets named in `spike/FINDINGS.md` (not the spares; the zip's own pick file was zipped before the 23 October swap, so it is not read; Edvard, 2026-11-23) and writes their positions lists, activity rows and Gamma Markets as `records` JSON with the one serializer into `sample_data/` (AD-14).
**And** the additions file holds what the capture lacks, fetched once, read-only, with the app's own client: the Gamma records of every Market the windows read (the capture holds none), and 0xd218e4's newest CLOSED pages (the capture kept only its oldest 60,000 CLOSED rows), so that Wallet's data comes from two dates, 23 October and 23 November 2026 (Edvard, 2026-11-23, Story 2.6).

**Given** the capture
**When** the windows are built
**Then** the lookup window (latest 2,000) is built by the app's own rules (AD-7, AD-8, AD-11), and the default Cut-off Date, 1 July 2025, is stored with the Sample Dataset (FR-12); Story 4.7 extends this same script with the before and after windows around it, once Story 4.1 exists
**And** whatever the capture lacks is left out by the normal rules, as "not fully read" for the two largest Wallets, never patched by hand (FR-12 one-way limitation); in the lookup window this leaves every Position of 0xd218e4, 0x63d43b and 0x729806 "not fully read" (Story 2.6, 2026-11-23)
**And** price windows are not included yet; Epic 6 extends this same script to add the Copy Sample's windows.

**Given** the same zip
**When** the script runs twice
**Then** the output is identical, the committed Sample Dataset stays under 50 MB (raised from 25 MB: the 10 real Wallets' needed rows come to about 35 MB; Edvard, 2026-11-23), and nothing in `sample_data/` is edited by hand (AD-14)
**And** the README says the raw capture is not in the repository and that the committed set was built by this script.

**Given** Offline Mode
**When** the examiner opens the Lookup page
**Then** the Sample Wallets list shows the *Real Wallets* group with shortened addresses, and each of the 10 can be looked up with sockets blocked (FR-12, FR-14, UX-DR17)
**And** each real Wallet's Verdict is recorded in a note next to the pick's estimate, whatever it comes out as, and nothing is tuned to match (NFR-13)
**And** each real Wallet's uncoupled share (AD-20, moved here from Story 2.4) is recorded in the same note.
**And** the Verdict time from stored data for the largest real Wallets (NFR-10, within 10 seconds), and the live lookup time including the Polymarket fetch for at least one of them, are measured and noted; the fetch time has no 10-second target, since NFR-10 covers stored data (Edvard, 2026-11-21, Story 2.5).

### Story 2.7: Real PnL checked independently

As the examiner,
I want the app's Real PnL for three real Wallets checked against numbers that do not come from the app,
So that a mistake in the app's maths cannot pass its own test.

**Acceptance Criteria:**

**Given** 0x29306d (23 bets)
**When** a fresh AI helper works out its Real PnL step by step, given only the PRD and the Wallet's file in the Sample Dataset and never the app's code, following FR-3, FR-4 and the Glossary (resolved Markets only, fully sold left out, partly sold at shares held, Own Fees subtracted)
**Then** its working is committed as CSV, one row per Position, before any test compares it with the app (Edvard, 2026-11-23; this replaces his own spreadsheet, planned on 2026-10-24).

**Given** 0x0f4b0a (fees $0.60) and 0x091596 (fees $1,138; its Romania event is left out because of a CONVERSION, Story 2.4)
**When** their reference values are computed
**Then** they come from a separate small script written from the PRD's definitions alone (Real PnL = Σ s · (o − p) − Own Fees; shares held = bought − sold; Own Fee = cash paid − shares × price), without reading the app's code, so the check cannot copy the app's mistake (Edvard, 2026-10-24)
**And** the script imports nothing from `liquidoracle`, and a rule test enforces that.

**Given** the three reference values
**When** the test runs
**Then** the app's Real PnL for each equals its reference to the cent (FR-4)
**And** the test file says which number came from where: the fresh helper's calculation for 0x29306d, the independent script for the other two
**And** if a value differs, the cause is found and logged (app, script or helper's calculation) and the expected value is never changed to match without a written reason.

### Story 2.8: The fee check accepts an earlier rate

As a user,
I want fees that were real when they were paid to count in Real PnL,
So that a Wallet's Real PnL does not look better just because Polymarket changed a Market's rate later.

**Acceptance Criteria:**

**Given** a buy fill in a Market with fees enabled and a fee schedule
**When** its Own Fee is checked (AD-12)
**Then** it passes if it equals shares × rate × (p × (1 − p))^exponent within the $0.0001 tolerance, with the listed exponent and either the listed rate or any whole-percent rate from 1% to 10% `[ASSUMPTION]` (FR-4; Edvard, 2026-11-23, reversing the strict check of Story 2.3)
**And** a negative fee, a fee that fits no such rate, a fee above the 10% rate, and a non-zero fee in a Market with no schedule still fail, count as 0 and are counted for the card.

**Given** the 9 fees that failed in Story 2.7 (7 on 0x0f4b0a, 2 on 0x091596)
**When** the reference Wallets are computed again
**Then** all 9 pass, and the independent script's fee rule is changed to the same FR-4 sentence without reading the app's code
**And** the new reference values are the script's own "failed fees counted as recorded" totals from Story 2.7 (0x0f4b0a −188.77, 0x091596 −49,615.70), the app equals them to the cent, and 0x29306d's value is checked again
**And** every Sample Dataset Wallet's stored result that changes is noted.

## Epic 3: A Verdict you can trust

The user sees the luck chart with the Wallet's marker and its text alternative, and the honesty notes; the page works by keyboard and screen reader, in both themes and at any width. Stage 1 is done at the end: all tests pass and the README is updated. If the epic runs late, the chart's build-up animation slips first, then the tooltip details in Story 3.2; the text alternative and the honesty notes never move (Edvard, 2026-10-24).

### Story 3.1: The luck chart

As a user,
I want to see where the Wallet's result sits among 10,000 replays of luck,
So that I can see with my own eyes how unusual it is.

**Acceptance Criteria:**

**Given** a Verdict with a p-value
**When** the Verdict page renders
**Then** the chart card shows the title "Simulated results (10,000 replays with no edge)", the luck chart as server-rendered SVG, a one-line hint and the always-visible text alternative "This Wallet made $X on N resolved bets. In 10,000 replays with no edge, a result this good came up {odds phrase}.", followed by "That is below all 10,000 replays." when the Real PnL is below every Simulation (Edvard, 2026-11-25, at Story 3.5) (FR-9, UX-DR24, PRD §8)
**And** the chart is centred on $0, its dollar axis always includes the Real PnL, the end bars hold everything beyond the axis and are labelled "−$195,000 or less" / "$195,000 or more" style, and the marker is a 3 px accent line with a dot and the label "This Wallet: $X" (UX-DR25)
**And** the bins and the marker count come from the stored result (AD-25), not recomputed in the template.

**Given** a Real PnL above every Simulation (or below every one)
**When** the chart renders
**Then** the axis stretches to include it and the marker label reads "above all 10,000 Simulations" (or "below …"); a planted test checks both the range and the label (FR-9).

**Given** the chart card
**When** the user opens "About this chart"
**Then** it opens in place, closed by default, with the three plain sentences of UX-DR24.

**Given** a screen reader or a narrow window
**When** the chart is shown
**Then** bars and axes are hidden from screen readers and the text alternative carries the meaning; below 640 px the axis uses short labels and below 400 px the end labels are hidden (UX-DR25)
**And** the whole card is complete without JavaScript (AD-18), and *Not enough data* shows no chart card (FR-10).

### Story 3.2: Exploring the chart

As a user,
I want to point at or step through the bars and highlight what did as well as this Wallet,
So that I can explore the evidence by mouse or keyboard.

**Acceptance Criteria:**

**Given** `web/static/js/chart.js`
**When** the user points at a bar
**Then** the tooltip shows the bar's range and number of replays, stays while the pointer moves onto it and for 300 ms after it leaves, hides on Esc, and never covers the marker's dot or label (UX-DR26, WCAG 1.4.13).

**Given** the keyboard
**When** the user focuses the bars
**Then** they are one slider named "Replays by result": Left/Right step one bar, Page Up/Down ten, Home/End jump to the ends, and each step is read ("$30,000 to $35,000: 289 replays") (UX-DR26).

**Given** the Wallet marker button
**When** it is pointed at, focused or clicked
**Then** the tail bars light up and the tail label shows the exact count of Simulations at or above the Real PnL, the same count the p-value uses and never summed from the bars, with the edge sentences "No replay did this well or better" and "All 10,000 replays did this well or better"; click or Enter pins it and announces "Highlight on", a second click, Esc or moving the slider unpins it and announces "Highlight off" (UX-DR27).

**Given** the chart scrolls into view the first time
**When** motion is allowed
**Then** the bars grow into the curve and the marker drops in, under a second in all, once per view; with reduced motion nothing moves and the chart is shown complete (UX-DR28, UX-DR11). This animation is the first thing to slip.

### Story 3.3: The honesty notes

As a user,
I want to see what the test cannot see, next to the Verdict,
So that I know how far to trust it.

**Acceptance Criteria:**

**Given** any Verdict, including *Not enough data*
**When** the Verdict page renders
**Then** the card "What this test can't see" is always shown and never collapsed, with three columns: the share of the Real PnL from the largest bet ("70% of the Real PnL came from the single largest bet.", or the amount when the Real PnL is $0 or below, or the over-100% sentence); "N of M positions held to resolution" with the Exit PnL; the fixed limits note and "This is not financial advice." (FR-11, UX-DR29, UX-DR14)
**And** under them the "Left out of the test" line with a count per reason, the fees not counted with their recorded total, and, when they apply, the over-10% sentence, the linked-bets note over 20%, and the window line ("Based on the latest 2,000 bets; older results are not included."; "first 2,000" for an after part; no total N, because the window stops reading at 2,000: Edvard, 2026-11-24)
**And** last, "Computed on … · Seed 44" with the result's own scope and Seed (FR-11, AD-22)
**And** the Verdict page keeps its fixed order: Verdict card, (Explanation in stage 3), chart card, honesty notes card, (Domain table in stage 3) (UX-DR19).

**Given** Exit PnL below zero
**When** the Verdict card renders
**Then** the warning box beside the stats reads "Positions this Wallet sold before resolution lost money in total. This Verdict covers only bets held to resolution.", read by screen readers with a hidden "Warning:" (FR-11, UX-DR15, UX-DR20)
**And** the stop-loss Synthetic Wallet shows the warning, and a Wallet with Exit PnL ≥ 0 or no early sales shows none (FR-11 check).

**Given** the honesty notes
**When** they are tested
**Then** every number comes from the one Position builder's record (AD-11) and every phrase from `core/phrases` (AD-25). This story never slips.

**Settled at spec time (Edvard, 2026-11-24):** "N of M held to resolution" counts the bets whose history was read in full (M) and those of them not sold before resolution or kept only as a Sliver (N); the Exit PnL sums the tested bets, Slivers and bets sold before resolution; About's JavaScript-only paragraph explains why the tail label's count and the odds differ (the +1, Story 3.2's note). Reasons in the PRD decision log.

### Story 3.4: Theme, copy and finish

As a user,
I want the page to feel calm and finished, in light or dark,
So that it is pleasant to use and works on any screen.

**Acceptance Criteria:**

The theme and its toggle (UX-DR2) were built in Story 1.7 (Edvard, 2026-11-20); this story keeps only the hover and focus states of the toggle.

**Given** the address card's copy button (`copy-address.js`)
**When** the user copies
**Then** it shows "Copied" for 2 seconds and announces "Address copied"; on failure it shows and announces "Copy failed. Select the address and press Ctrl+C." (⌘C on a Mac) and selects the address (UX-DR21).

**Given** any clickable element
**When** it is hovered or focused
**Then** only clickable things react, hover and focus look the same plus the focus ring, transitions take 120 ms, and buttons lift 1 px; with reduced motion nothing moves (UX-DR9, UX-DR11)
**And** the layouts follow the three breakpoints, two-column parts stack below 900 px, and anything that slipped from Story 1.7 is done here (UX-DR10).

**Settled at spec time (Edvard, 2026-11-24):** JavaScript gets browser tests (Playwright for Python, AD-17) driving the installed Chrome or Edge: the copy button, no sideways scroll at 320, 360, 600 and 900 px, no lift with reduced motion. On GitHub they must run and fail if they cannot (his addition); on a computer without Chrome or Edge they skip with a reason.

### Story 3.5: Accessibility check, and stage 1 done

As the examiner,
I want proof that the app works for keyboard and screen-reader users and that stage 1 is complete,
So that I can trust both the claims and the build.

**Acceptance Criteria:**

**Given** the stage 1 pages
**When** the automated checks run
**Then** tests confirm one main heading per page and headings in order, a label tied to every field, errors tied to their fields, `lang="en"`, the skip link first, the Verdict read as "Verdict: …", forced-colours rules present, and no page needing JavaScript (UX-DR8, UX-DR12, UX-DR13, NFR-9).

**Given** the short checklist below
**When** the browser tests walk it with the keyboard only and read what the browser hands a screen reader (each element's role, name and state, the reading order, and the text of the live regions), in Chrome or Edge
**Then** `docs/accessibility-check.md` is committed with the checklist, the test that checks each item, and what it actually found, pass or fail with what happened, including anything that failed, not just a line saying it passed
**And** each failure is either fixed (and re-checked) or listed with the reason it stays
**And** the document says what these tests cannot prove: the words NVDA itself speaks and its browse mode are not checked, since no screen reader runs in the tests.

(Edvard, 2026-11-24, at Story 3.5: replaces his own NVDA and keyboard walk-through, his call of 2026-10-24, with browser tests. Kept from that call: the checklist, and that what was found, failures included, is committed.)

Checklist:
1. First Tab stop is "Skip to content"; Enter jumps to the main content. On the Lookup page the focus starts in the address field (UX-DR16), so there the skip link is the first stop before the field, reached by Shift+Tab (Edvard, 2026-11-25).
2. Lookup: the field is read as "Wallet address"; an empty submit is read as "Error: Enter a wallet address." and focus stays in the field.
3. Verdict page: jumping by heading (H) reaches the main heading, read as "Verdict: …"; the dots are silent.
4. The odds phrase, stats and the chart's text alternative are read as plain text.
5. Chart slider "Replays by result": arrows, Page Up/Down and Home/End move and each step is read.
6. Wallet marker: its sentence is read; Enter says "Highlight on", Esc says "Highlight off".
7. Copy button: "Address copied" is announced.
8. The Exit PnL warning is read with "Warning:" first (stop-loss Synthetic Wallet).
9. "What this test can't see" is reachable by heading and read in order.
10. Theme toggle is read as "Dark theme, toggle button" with its pressed state.
11. Keyboard only: every action works, the focus ring is always visible, nothing traps focus.
12. At 200% zoom and in a 320 px wide window there is no sideways page scrolling.

**Also (Edvard, 2026-11-24, from Story 3.4):** the browser tests from Story 3.4 gain `chart.js` (tooltip, slider keys, marker pin and unpin, Esc, build-up, enhancing after the swap; the 45 checks Story 3.2 ran once in a throwaway script) and `progress.js` (polling, swapping in the result, focus on the new heading, giving up, and the copy button working on the swapped-in Verdict), plus a forced-colours run (Windows High Contrast) of the copy button's copied, hover and focus states.

**Built in two parts (Edvard, 2026-11-24):** part A is the browser tests for the scripts in the note above; part B is the accessibility checks and checklist above and closing stage 1 below. Story 3.5 is done only when part B is.

**Given** the end of stage 1
**When** it is closed
**Then** all tests pass in CI on the three systems, the README covers every stage 1 feature, the three commands, how keys are set in `.env`, and each JavaScript file and what it does (NFR-1, PRD §8), and SM-1 and SM-2 are checked and noted (NFR-12).

## Epic 4: Scan for skilled Wallets

The user chooses a Cut-off Date, runs a Scan that can be left, interrupted and resumed, and sees the Watchlist with the Minimum Luck Passes and the population tested. If the epic runs late, the favicon progress ring and the tab-title counter slip first; the funnel's leak rules (Story 4.2) and Resume (Story 4.3) never slip (Edvard, 2026-10-24).

### Story 4.1: Before and after the Cut-off Date

As a user,
I want a Wallet's bets split cleanly at the Cut-off Date,
So that the before part judges skill and the after part checks it, with no bet on the wrong side.

**Acceptance Criteria:**

**Given** a Cut-off Date
**When** it is converted
**Then** it means 00:00 UTC on that date, converted in one place (AD-7).

**Given** `positions_near(wallet, cutoff, side="before", limit=2000)`
**When** it runs
**Then** the before part is the latest 2,000 Positions whose Market resolved before the cut-off and whose Positions were all first entered before it (Edvard, 2026-11-25: no bet made after the date), by Gamma resolution time, fetched by the AD-7 rule (OPEN in full, CLOSED newest-first with the stop rule) (AD-8).

**Given** `positions_near(wallet, cutoff, side="after", limit=2000)`
**When** it runs
**Then** the after part is the first 2,000 Positions, by the positions list's `first_entry_at`, in Markets resolved on or after the cut-off whose Positions were all first entered on or after it; their activity is read oldest-first from the cut-off (AD-7, AD-8; Edvard, 2026-11-25, Story 4.1 review: first entry, not first buy, so Markets entered by a split or conversion are counted)
**And** a Position bought before the date and resolved after it is in neither part (Glossary, Cut-off Date).

**Given** fixtures cut from the real capture
**When** the tests run
**Then** tokens that look new in a capped activity read but have an earlier `first_entry_at` are kept out of the after part, as found in the capture (165, 46 and 20 on three Wallets)
**And** the same exclusion rules apply on both sides (AD-11).

### Story 4.2: The Scan funnel

As a user,
I want the Scan to pick Wallets using only what happened before the Cut-off Date,
So that the Hold-up Test is not rigged by results it is meant to check.

**Acceptance Criteria:**

**Given** a new Scan with a Cut-off Date and size N
**When** the Market set is chosen
**Then** it is the Markets resolved in the 90 days before the cut-off, the top 100 by volume `[ASSUMPTION]`, chosen without looking at outcomes and stored with the Scan (AD-21, FR-16).

**Given** each Market in the set
**When** its candidates are read
**Then** they are the union of `/v2/positions?condition=…` with `status=CLOSED` and `status=OPEN`, and the Market-anchored client function takes no sort argument and always sends `sort_by=TIMESTAMP&sort_direction=ASC`; a test fails if a Market-anchored request is built otherwise (AD-9)
**And** a read that hits `MARKET_ROW_CAP` `[ASSUMPTION]` or times out after the retries contributes no candidates and is stored as "not used: partial" (AD-9).

**Given** a candidate refused as a protocol contract address
**When** it is met
**Then** it is dropped from the candidates and counted in the Scan record, not flagged "not fully read" (AD-9, P-1).

**Given** the candidates
**When** the shortlist and ranking run
**Then** the shortlist is 3 × N `[ASSUMPTION]` by the pre-filter Σ CLOSED `realized_pnl` + Σ OPEN (resolved value − cost) on their Market-anchored rows, so unredeemed losers count (AD-21)
**And** each shortlisted Wallet's before part is fetched in full and ranked by Real PnL from the AD-10 sources; the top N are kept (FR-16)
**And** a test proves that changing outcomes after the cut-off cannot change which Wallets are scanned (FR-16, FR-17)
**And** a Wallet whose read is refused or capped is kept and flagged "not fully read" everywhere it is counted (AD-9).

### Story 4.3: The Scan as a resumable job

As a user,
I want a long Scan to run in the background and survive closing the app or an outage,
So that I never lose an hour of work.

**Acceptance Criteria:**

**Given** a started Scan
**When** it runs
**Then** it is a `job` with the phases ranking, Skill Tests, Hold-up Test and Copy Test (the last two arrive in Epics 5 and 6); the progress JSON carries `phase`, and a Scan is finished only when every phase is done (AD-5)
**And** between any two units of work (one Market with both its lists, one Wallet fetch, one price request) the worker runs any waiting lookup first (AD-5; a whole Market, not one list page: Edvard, 2026-11-26).

**Given** a Scan
**When** its Wallets are fetched
**Then** it stores the `fetch_id` used for each Wallet and an as-of time, and resume and later phases read only those snapshots (AD-19)
**And** it stores the results `scan_whole` (the Watchlist) and `scan_before` (the Passers) with `scan_id`, cut-off, Seed and `fetch_id` (AD-22).

**Given** the app closed mid-Scan, or Polymarket not answering after the 3 tries
**When** the Scan stops
**Then** it is `interrupted` or `stopped`, and Resume continues without fetching finished Wallets again (FR-16, AD-5, AD-3)
**And** an unexpected error makes it `failed` (logged, no Resume), and a Scan whose snapshots were rebuilt shows "Data rebuilt, cannot resume" (AD-6)
**And** the Scan's tables are added to `schema.sql` with a raised `user_version`; on a version mismatch the cache tables are rebuilt while Scans, Watchlists, results and every snapshot they refer to are migrated and kept (AD-6)
**And** a Scan with a different Cut-off Date is a new Scan; Market records are never fetched twice, and a Wallet's before or after part is reused for the same Cut-off Date and side when under 24 hours old, and fetched again at another date (FR-16, AD-4; Edvard, 2026-11-26).

### Story 4.4: The Scans page

As a user,
I want to start a Scan, watch it, and come back to earlier ones,
So that I can run Scans without guessing what is going on.

**Acceptance Criteria:**

**Given** the Scans page (top bar link *Scan wallets*, now shown)
**When** it opens
**Then** it shows the New Scan form (Cut-off Date, Number of Wallets default 200, "Start Scan") and the Scan list, or "No Scans yet. A Scan checks the top Wallets by profit made before a date you choose." (UX-DR30, UX-DR4).

**Given** the form
**When** it is submitted
**Then** a missing date shows "Choose a Cut-off Date.", a date today or later "The Cut-off Date must be in the past.", a number outside 10 to 500 "Enter a whole number from 10 to 500.", and nothing starts (UX-DR30, UX-DR13)
**And** a Cut-off Date less than 90 days ago shows the warning "Very few bets were resolved after this date, so the Hold-up Test and Copy Test may have too little to test." and the user can still start (Edvard, 2026-10-24)
**And** under the Number of Wallets a rough time estimate updates with the number, computed from the planned request count (Market reads, the 3 × N shortlist and the N after parts at the typical requests per Wallet part) at the set pace, labelled rough, and recalibrated once a real Scan has run (Edvard, 2026-10-24); Copy Sample prices are added by Epic 6 with the Copy Test phase, since the estimate counts only what a Scan does today (Edvard, 2026-11-26, Story 4.4).

**Given** Offline Mode or a running Scan
**When** the form shows
**Then** in Offline Mode the date is fixed to 1 July 2025 and the number to the whole Sample Dataset, read-only, with an info box saying so (from Story 4.6, "Start Scan" there starts a Scan of the whole Sample Dataset with that date; before it, "Start Scan" was unavailable with "Offline Scans are not ready yet."); while a Scan runs, an info box says "A Scan is running (84 of 200). You can start a new one when it finishes." and "Start Scan" is unavailable but focusable (UX-DR30).

**Given** the Scan list
**When** Scans exist
**Then** it shows run date, Cut-off Date, Wallets, Watchlist size and status text, a "Resume Scan (Cut-off Date …)" button for interrupted and stopped Scans, and no results of an unfinished Scan (UX-DR31)
**And** while a Scan runs, the progress bar is read as "84 of 200 Wallets checked" and names the current step, announcements come at most every 10% and at the end, and the tab title shows progress (UX-DR32). The favicon ring slipped to deferred work (Edvard, 2026-11-26: Epic 4 ran past its target, and the plan let the ring slip first).

### Story 4.5: The Watchlist

As a user,
I want to see which scanned Wallets passed, sorted by the strength of the evidence,
So that I know which ones to look at more closely, and how many would pass by luck alone.

**Acceptance Criteria:**

**Given** a finished Scan
**When** its Watchlist opens
**Then** the Scan header shows the eyebrow "WALLET SCAN", "Scan of N Wallets", the Cut-off Date and run date, the population line ("Markets resolved in the 90 days before the Cut-off Date, top 100 by volume · 97 of 100 Markets used · Seed 44"), the shortlist line ("Shortlist of about 600 by a quick profit estimate · 4 Wallets not fully read"; (Edvard, 2026-11-26, Story 4.5)), the summary card, and a disclosure listing Markets "not used: partial" by short condition ID, volume and resolution date (UX-DR33, AD-21)
**And** the Scan tabs are links in a navigation region named "Scan", with the current page marked; the Hold-up Test and Copy Test tabs appear when Epics 5 and 6 add them (UX-DR33).

**Given** the Watchlist table "Wallets rated Skilled (high confidence)"
**When** it renders
**Then** it has the columns Wallet (an in-app link named "Open Verdict for Wallet …"), Verdict pill, Odds, Resolved bets, Real PnL, no rank column, the caption on the sort by p-value, and the "Not fully read" tag where it applies (FR-16, UX-DR34)
**And** above it an info box shows the Minimum Luck Passes sentence from `core/phrases` ("At least about 2 of the 200 Wallets with a Verdict would pass by luck alone, probably more, because these Wallets were picked for high profit.", a whole number, and below 100 Wallets the rate instead: "About 1 in 100 Wallets would pass by luck alone, probably more, because these Wallets were picked for high profit. With only 37 Wallets with a Verdict, even one passing could be luck." (Edvard asked for small numbers to read the way a person says them; the AI chose the wording, 2026-11-26); only Wallets that got a Verdict count (Edvard, 2026-11-26, Story 4.5); left out when none did (Edvard, 2026-11-26, Story 4.5 review)) (FR-16, AD-25)
**And** an empty Watchlist says "No Wallet in this Scan was rated *Skilled (high confidence)*." as a valid result (SM-C2)
**And** the Watchlist is stored in the database with its Scan date and Cut-off Date and is never sent anywhere (FR-16).

**Given** a Wallet opened from the Watchlist
**When** its Verdict page opens
**Then** it shows that Scan's `scan_whole` result, recomputed from its frozen snapshots so it equals the Watchlist row, with "← Back to Watchlist (Cut-off Date …)" (UX-DR37, AD-22)
**And** a Wallet whose Watchlist row is flagged shows the info tag "Not fully read" with its tooltip beside the stats, and when its after part could not be read the window line is "Based on the latest 2,000 bets resolved before the Cut-off Date; the bets bought after it could not be read." (no line when nothing was read) (Edvard, 2026-11-26, Story 4.5 review)
**And** otherwise its honesty notes always show "Based on two windows around the Cut-off Date: up to the latest 2,000 bets resolved before it and up to the first 2,000 bought after it. Bets bought before the date and resolved after it are in neither." and "Computed on 1,234 bets around the Cut-off Date 1 July 2025 · Seed 44" (FR-11, AD-8; (Edvard, 2026-11-26, Story 4.5)).

### Story 4.6: Offline Scan with Synthetic Wallets

As the examiner,
I want an offline Scan of the Sample Dataset to find the Synthetic Wallets it should,
So that I can check the Scan without the network.

**Acceptance Criteria:**

**Given** the generator
**When** it runs
**Then** it also makes the stage 2 types steady sharp (100 at 0.50 winning 70 before the cut-off, the same after), forecaster (buys at 0.50, wins 70%, price drifts slowly towards the outcome over hours) and speed trader (buys at 0.50 seconds before the price jumps to the outcome), with their price paths (FR-13)
**And** the Wallets FR-16 expects on the offline Watchlist hold one small, fully sold Position in each of a fixed set of synthetic anchor Markets with high volume inside the default funnel window, so the normal funnel finds them while the exclusion rules keep those Positions out of every Skill Test; there is no offline branch (AD-14)
**And** the 1,000 coin-flippers hold the same anchor Positions, so the offline Scan also tests Wallets with no skill and shows some passing by luck (Edvard, 2026-11-27, Story 4.6).

**Given** Offline Mode and the default Cut-off Date 1 July 2025
**When** a Scan of the Sample Dataset runs
**Then** at least the sharp trader, steady sharp, forecaster and speed trader are on the Watchlist (FR-16)
**And** the round-trip test is extended to the offline Scan (AD-14).

### Story 4.7: The real Wallets around the Cut-off Date

Split out of Story 4.6 while planning it (Edvard, 2026-11-27): rebuilding the real Wallets' data is a separate job from the offline Scan, and Story 5.2 needs it, so it comes right after 4.6 and before Epic 5.

As the examiner,
I want the real Sample Wallets' bets before and after the default Cut-off Date in the Sample Dataset,
So that the offline Scan and Hold-up Test can use real Wallets without the network.

**Acceptance Criteria:**

**Given** the capture zip
**When** the build-sample script runs
**Then** the build-sample script from Story 2.6 is extended to write the real Wallets' before and after windows around 1 July 2025 with Story 4.1's rules, and re-run on the capture zip (AD-14).

**Given** Offline Mode and the default Cut-off Date
**When** a Scan of the Sample Dataset runs
**Then** it finds the 8 real Wallets in the Scan through the capture's own funnel list and their holder rows as Polymarket listed them, and the build stops if any of those rows could hold information from after the Cut-off Date (AD-14, AD-21).

Open items, decided while planning (Edvard, 2026-11-27, the AI's recommendations): 0xd218e4 and 0x63d43b, whose capture holds activity only from May 2025, stay lookup-only and outside the offline Scan (their before part would read as wholly "not fully read", and both windows would add an estimated 60 to 130 MB); the other 8 are in it. The offline Scan finds them through the capture's funnel list (Gamma volumes) with the holder rows copied as Polymarket listed them; Edvard added the check that nothing in those rows comes from after the Cut-off Date. The 50 MB limit stays.

## Epic 5: Does the skill last? Hold-up Test

The user compares the Before-Cut-off Passers with the Comparison Group on the bets after the Cut-off Date. Stories 5.1 and 5.2 close the stage 2 minimum (PRD §6.1; Edvard, 2026-11-18) and never slip; if they run late, Epic 6 starts later and stage 3 shrinks (Edvard, 2026-10-24). Story 5.3, a live Hold-up run, is beyond the minimum.

### Story 5.1: The two groups and their test

As a user,
I want the Wallets that passed before the Cut-off Date tested again on their later bets, next to a fair comparison group,
So that I can see whether their skill lasted or was a lucky streak.

**Acceptance Criteria:**

**Given** a finished Scan's `scan_before` results
**When** the groups are formed
**Then** the Before-Cut-off Passers are the Wallets rated *Skilled (high confidence)* on the before part, the Comparison Group those rated *Likely skilled* or *No evidence of skill*, Wallets with *Not enough data* are in neither, and no Wallet is in both (FR-17)
**And** no Position from after the Cut-off Date decides who is in either group, and a Wallet that passes only when after Positions are included is not a Passer (FR-17; tested by changing after-part outcomes).

**Given** each group
**When** its after part is tested
**Then** a Wallet counts only with at least the Minimum After-bets (10 `[ASSUMPTION]`) tested Positions in its after part (first 2,000), by the same rule in both groups, and each result shows Wallets in the group, Wallets dropped for too few after bets, Resolved Positions counted, and Wallets "not fully read" (FR-17, AD-11)
**And** the pooled after part is simulated with one draw per Market shared across all the group's Wallets, the test itself being the random unit (AD-20, AD-15)
**And** a group with fewer than 30 Resolved Positions after the cut-off shows *Not enough data*, and results are stored as `holdup_after` with `scan_id`, cut-off and Seed (FR-17, AD-22).

**Given** the share of Wallets dropped in each group
**When** they differ by more than 20 percentage points `[ASSUMPTION]`
**Then** the result carries the FR-17 message flag; a planted example with 60% and 10% dropped sets it, and equal shares do not (FR-17).

**Given** the generator
**When** it runs
**Then** it also makes a separate lucky-streak group from the coin-flipper rules, with bets on both sides of the default Cut-off Date and fair odds after it, so Epic 1's coin-flippers and their golden result stay unchanged (FR-13)
**And** the steady-sharp Synthetic Wallets are rated *Skilled (high confidence)* on their after part, and the lucky-streak Wallets that passed before are rated *No evidence of skill* on theirs (FR-17).

**Given** 1,000 planted runs in which 7 coin-flipper Passers hold the same side of the same 40 Markets
**When** the Hold-up Test runs on each
**Then** p < 0.05 in at most 7% of them (FR-17, AD-20)
**And** this check is marked `slow`: in full on Linux 3.14, 100 runs elsewhere, with the determinism checks unchanged on every job (AD-17).

Open items, decided while planning (Edvard, 2026-11-27): the lucky-streak group is 1,000 Wallets for the checks only, built by the generator in the tests and not loaded into the Sample Dataset or the offline Scan (the AI's recommendation; in the Scan they would drown the real Wallets in the Comparison Group). They are not written to disk either: Edvard dropped the files after the review, because they came to about 200 MB that nothing reads. The coin-flippers already in the offline Scan have no bets after the Cut-off Date, so all 1,000 are dropped and the dropped-share flag is set offline; Edvard decided the warning is right and stays, and Story 5.2 explains it. A group's "not fully read" count covers every Wallet in the group whose before or after part was not fully read; the Hold-up result is stored when the Scan finishes, so a Scan finished earlier has none (the AI's choices, shown at the spec checkpoint).

### Story 5.2: The Hold-up Test page

As a user,
I want the two groups side by side with what was counted and dropped,
So that I can judge the comparison myself.

**Acceptance Criteria:**

**Given** a finished Scan
**When** the user opens the *Hold-up Test* tab (now shown in the Scan tabs)
**Then** two group cards, *Before-Cut-off Passers* and *Comparison Group*, each show the Verdict pill on the after part, the odds phrase, resolved bets counted, Real PnL, Wallets in the group, Wallets dropped for too few bets after the Cut-off Date, and Wallets not fully read (FR-17, UX-DR35)
**And** under the cards: "Each Wallet's bets after the Cut-off Date are capped at its first 2,000. Bets in the same Market are simulated together, not as separate evidence."; and the Seed (FR-11, FR-17).

**Given** the dropped-share flag
**When** it is set
**Then** a warning box above both cards reads "More Wallets were dropped in one group than in the other. Wallets that stop betting may be the ones that lost, so the group with more dropped Wallets may look better than it is." (FR-17).

**Given** the edge cases
**When** they occur
**Then** no Passers shows "No Wallet passed on its bets before the Cut-off Date, so the Hold-up Test and Copy Test have nothing to test."; an empty Comparison Group card says "No Wallets in this group: every scanned Wallet passed or had *Not enough data* before the Cut-off Date."; a group too small shows *Not enough data* with its count (UX-DR35)
**And** the page title is "Hold-up Test · {Cut-off Date} · LiquidOracle" and the page works without JavaScript (UX-DR8, AD-18).

**Given** an offline Scan of the Sample Dataset with the default Cut-off Date
**When** this story is done
**Then** the Hold-up result that covers the 8 real Sample Wallets in the offline Scan is written into the README whichever way it comes out, with its limits: only 8 Wallets (0xd218e4 and 0x63d43b stay outside the Scan, Story 4.7), picked for the Sample Dataset, not a full Scan (PRD §6.1; Edvard, 2026-11-18)
**And** its limits also say what Story 5.1 measured: no real Wallet is among the Passers (none passed before the date; the Passers that are tested are made-up Wallets), and the Comparison Group's result rests on 3 real Wallets, 307 of its 409 bets from one of them (NFR-13; Story 5.1 review, 2026-11-27)
**And** it says why the dropped-share warning shows on the offline Scan, so it does not look like a bug: the 1,000 coin-flippers have no bets after the Cut-off Date, so nearly the whole Comparison Group is dropped (70% of the Passers against nearly all of the Comparison Group); the rule is not changed to hide it (Edvard, 2026-11-27, Story 5.1)
**And** the stage 2 minimum is closed: all tests pass in CI on the three systems and the README covers the Scan and the Hold-up Test (PRD §6.1, NFR-12).

Open items, decided while planning (Edvard, 2026-11-27): the reason for the offline warning is said in the README and on the page, in an info box under the warning that shows only in Offline Mode (the AI's recommendation; rejected: the README only). Edvard added that the box must also say the Passers tested offline are made-up Wallets, so the card does not read as a real skilled trader found, and, at approval, that a test must fail if "no real Wallet passed before the Cut-off Date" stops being true. A Scan with no Passers shows the sentence in the Passers card and still shows the Comparison Group's result (the AI's recommendation; rejected: the sentence alone). The AI's choices, which he accepted: five figures per card as this story lists them (DESIGN.md said four and is corrected), the cards reuse the Verdict card's odds sentence, and the limit that Wallets on opposite sides of one Market each keep their own price as win chance goes into the README, not onto the page. The page's address is `/scans/<id>/hold-up`; a Scan finished before Story 5.1 has no stored result, so it gets no tab (Story 5.1). After the review: each sentence of the offline box is left out when it would describe nothing (no Passer tested; the warning set because the Passers were dropped more), and the figures go to one column wherever two would be too narrow for a nine-digit amount (the AI's choices, shown to Edvard). A reviewer missed a word on who is in each group; Edvard had a line added under each card's title (2026-11-27, the AI's recommendation): "Wallets rated *Skilled (high confidence)* on their bets before the Cut-off Date." and "Wallets rated *Likely skilled* or *No evidence of skill* on their bets before the Cut-off Date."

### Story 5.3: Hold-up Test on a live Scan

Beyond the stage 2 minimum (PRD §6.1): done only if time allows. Moved out of Story 6.6 on 2026-11-18 so a real-data Hold-up result does not depend on the Copy Test, which needs price history.

As the examiner,
I want to see what the Hold-up Test says on a full Scan of real Wallets, whatever it is,
So that I can judge the method on reality, not only on made-up Wallets and the 10 Sample Wallets.

**Acceptance Criteria:**

**Given** the app online
**When** a real Scan with the default Cut-off Date runs
**Then** its Hold-up Test result, the Scan size, Markets used and Wallets not fully read are written into the README and the reflection notes, whichever way they come out (SM-5 for the Hold-up Test, NFR-13, SM-C2)
**And** the Scan is kept, so Story 6.6 can run the Copy Test on the same Scan.

**Given** the 1 December hard stop
**When** this story runs after it
**Then** that is allowed, because it runs the app and writes up results and adds no new code (same rule as Story 6.6).

Open items, decided while planning (Edvard, 2026-11-27, the AI's recommendations): the Scan that counts is 200 Wallets, the app's default, with Cut-off Date 1 July 2025 and Seed 44 (rejected: 50, where the Passers may end at *Not enough data*, and 500). No live Scan had been run before this story, so a trial Scan of 10 Wallets runs first, to find live-only faults while a fix is still allowed and to measure the time and disk use; its result is reported in the README in one line (NFR-13), and the 200-Wallet Scan was named as the result before either ran, so the result cannot be picked afterwards (rejected: straight to the big Scan). The AI runs the trial; Edvard starts the 200-Wallet Scan in his own terminal, so it does not depend on a chat session. No other Seed, date or size is run to get a nicer result. If the app fails on live data, the fix is its own small change with a test, not part of this story. The finished database is copied outside the repository with a SHA-256 file, so Story 6.6 can use the same Scan.

How it went (2026-11-27, written up 2026-11-28): the trial Scan of 10 Wallets took 2 hours 20 minutes against the app's estimate of about 10 minutes, and was stopped once by Polymarket (three 503 answers after 39 minutes on one very large Wallet, 0xd218e4) and resumed. After it Edvard chose, of three ways to handle stops in the long Scan, a small script outside the repository that presses *Resume Scan* (rejected: pressing by hand overnight, and changing the app to retry by itself, which would be new code). The 200-Wallet Scan then ran from 19:24 to 22:08 in one run, with no stop, and reused the trial's 39 stored Wallet parts. Result as the app shows it: Before-Cut-off Passers *Skilled (high confidence)*, fewer than 1 time in 10,000, on 4,161 bets (9 Wallets, 2 dropped, 1 not fully read); Comparison Group *No evidence of skill*, about 1 time in 20 (p = 0.0503), on 26,431 bets (62 Wallets, 10 dropped, 3 not fully read); 77 of 100 Markets used, 7 of the 200 Wallets not fully read, 10 Wallets on the Watchlist. It is in the README under *The Hold-up Test on a live Scan*, with what it can and cannot tell. No code changed. The database copy for Story 6.6 is `live-scan-200-cutoff-2025-07-01.db` in the data folder outside the repository, with its SHA-256 file. Found on live data and not fixed here (listed in `.logs/edvard-tokle/issues.md`): the time estimate was wrong both ways (about 10 minutes for the trial that took 2 hours 20 minutes, then about 25 hours for the Scan that took 2 hours 44 minutes), and a 503 in the middle of a very large Wallet throws away that Wallet's work. Three reviewers read the write-up (26 findings, none of a wrong number in the result table); the README now also says how little profit many of the 200 had, that the largest Wallets could not be read in full, and that the Comparison Group's label could flip with another Seed.

## Epic 6: Could a late follower have profited? Copy Test

The user sees Follower PnL and Follower Return at 1, 5 and 30 minutes and the Random Group Check; a Copy Test on real data is run and reported (SM-5). Stage 2 is done. Beyond the stage 2 minimum (PRD §6.1). If the epic runs late, Story 6.4's table polish slips first; Story 6.6 may run after 1 December, because it is running the app and writing up, not new code; the checks in Stories 6.2 and 6.3 are never cut (Edvard, 2026-10-24). The old price route is checked daily by a scheduled workflow, and a 50-Wallet insurance pool was captured in advance (spine AD-24, PRD FR-18c).

A finished Scan can get its Copy Test afterwards (Edvard, 2026-11-28): the live Scan of Story 5.3 is not to be redone. A finished Scan that has no Copy Test shows a "Run Copy Test" button, which queues a job for that Scan that runs only the Copy phase on the snapshots the Scan froze; the app never starts it by itself (rejected: starting it automatically when the app finds such a Scan, because the user should decide when about 10,000 price requests start). A new Scan runs the Copy Test as its last phase. The button and the phase are built in Stories 6.2 to 6.4; Story 6.1 keeps prices by token, not by Scan, and proves on a duplicate of the real database that the schema change keeps the Scan.

### Story 6.1: Price history

As a user,
I want the app to find the market price a few minutes after each of a Wallet's buys,
So that the Copy Test can price what a late follower would have paid.

**Acceptance Criteria:**

**Given** one client function for price history (AD-24)
**When** it is asked for a token and window
**Then** it uses the old CLOB `/prices-history` route at `fidelity=1` while that route answers with one-minute points, else `/v2/prices-history` with `bucket_seconds=60` sent explicitly, and never silently returns a coarser grain (FR-18c)
**And** windows of one token are packed into requests of at most 14 days, only the points inside the short windows [t − 2 min, t + 32 min] are stored, and stored windows never expire (AD-14, AD-4).

**Given** `price_at(points, t)` (pure, in `core`)
**When** a Copy Delay is priced
**Then** it returns the last point at or before t that is at most 2 minutes old, the same rule live and offline (AD-24)
**And** a buy with no such point is left out of that Copy Delay and counted (FR-18a, FR-18c).

**Given** the daily route-check workflow
**When** this story is done
**Then** its classes and the client's one-minute test agree (the same 40-point and 90-second rule), so a "coarse" or "gone" alert means the client would also stop using the old route.

**Given** an answered price request (added with the story's planning and review, 2026-11-28)
**When** it is stored
**Then** only a definitive answer is stored: an outage, an unreadable answer or a block stores nothing and stops the job with Resume, and a request refused for itself is stored as a window with no points (AD-3, AD-24)
**And** a stored window is never asked for again, each stored window names its route, and stored prices and every Scan with its frozen snapshots are kept at a schema change (AD-4, AD-6, AD-19).

Decided while planning (2026-11-28; the AI's choices unless Edvard is named):
- Measured the same day: the old route still gives one-minute points (60 for the check's hour, 19,615 for a 14-day window). The replacement route is `data-api.polymarket.com/v2/prices-history` with `token_id`, `start`, `end` and `bucket_seconds`; each row carries `timestamp`, `price` and `resolution_seconds`; it refuses `market=` with 400 and gives an empty list for July 2025. So if the old route goes, a Scan with the default Cut-off Date gets no prices and Story 6.6 falls back to the insurance pool, as planned.
- How the client knows the old route still gives one-minute prices: before using it it sends the daily check's own request and classifies the answer by the check's rule, and sends it again after an hour or 200 price requests, whichever comes first (an answer of 0 or 1 points proves nothing about the grain, and a whole Copy phase fits inside an hour). Any class but one-minute sends it to the replacement route. The old route is left only on that rule: an answer of two or more points with a median gap above 90 seconds, or a 404 or 410, only makes the client send the check's request again (unless it was sent in the last minute). If the check then fails, the answer is not used and the replacement route is asked; if it still passes, a thin answer is used as it is and a 404 is a refusal of that one request. Found by the story's own tests and its review: otherwise one odd token would send every later token to a route that has no old prices, and their empty answers would be stored for good. A test runs the workflow's own script and the client's rule on the same answers.
- On the replacement route, rows whose `resolution_seconds` is above 60 are dropped.
- Only a definitive answer is stored. When Polymarket does not answer, answers something the client cannot read (also on the check's request), or does not let the client in (401, 403, 407, 451: a block, not an answer about a token), nothing is stored and the job stops with Resume, as for every other read. A request Polymarket refuses for itself (400, or a 404 while the route is fine) is stored as a window with no points, so one odd token does not end a long run. Each asked window is its own stored row and names the route it came from (`clob`, `v2`, `sample` or `refused`), so a later, wider request never relabels an earlier answer.
- The URL guard lets the CLOB host through for the path `/prices-history` only, so nothing else on the trading host can be called.
- The store's schema rises to version 8 with two price tables, both kept at every later schema change. Before the app is started on the live database with the new code, a duplicate of the kept copy is converted and checked against the README's numbers (Edvard, 2026-11-28: the Copy Test must run on the Scan that exists). Done 2026-11-28: about a minute, every Scan row identical, the file about twice as large. After the review: only a snapshot the new schema refuses marks a Scan "data rebuilt"; any other failure during the copy (a full disk) rolls the whole change back and leaves the file as it was.
- The Scan phase that fetches the prices, and the Copy Sample that says which buys need one, are Story 6.2.

### Story 6.2: Follower PnL

As a user,
I want to see what a follower copying each of a Passer's buys 1, 5 or 30 minutes late would have made, after fees,
So that I can tell forecasters from speed traders.

**Acceptance Criteria:**

**Given** a Wallet's after part
**When** its Copy Sample is drawn
**Then** it is all Resolved Positions if at most 100 `[ASSUMPTION]`, otherwise 100 drawn with the Seed by one rule for every Wallet; the same Seed gives the same sample, and a Wallet with 250 after Positions shows "priced 100 of 250" (FR-18a, AD-15). (Since Story 6.4, 2026-11-29: the N on the page is the sampled Positions that got a price at 5 minutes, so that Wallet reads "priced 100 of 250" only when all 100 are priced.)

**Given** each buy fill of a Copy Sample Position
**When** it is copied at its own time plus the Copy Delay
**Then** Follower PnL = Σ (s · (o − p_delay) − Follower Fee), where s is that fill's share of the shares held at resolution and p_delay is `price_at` plus the Spread Allowance of half a cent (capped at 1); the Follower Fee is s · rate · p · (1 − p) from the Market's fee schedule, 0 where none; Follower Return = Follower PnL ÷ Σ (s · p_delay + Follower Fee) (Glossary, FR-18a).

**Given** the Synthetic Wallets from Epic 4
**When** they are copied
**Then** the speed trader has Follower PnL ≤ 0 at 5 minutes and the forecaster Follower PnL > 0 at 30 minutes (FR-18a).

**Given** a Scan that finished before it had a Copy Test (Edvard, 2026-11-28: the live Scan of Story 5.3 is not redone)
**When** a Copy Test job is queued for it
**Then** only the Copy phase runs, on the snapshots the Scan froze and with prices fetched by token (Story 6.1); no Wallet is fetched again, the Scan's other results do not change, and a stop can be resumed (AD-5, AD-19).

**Given** a hand-made set of three Positions in a Market with a fee, including a Position bought in more than one fill
**When** a fresh AI helper works out its Follower PnL and Follower Return step by step, given only the PRD and the set's data and never the app's code, including the Spread Allowance (same rule as FR-4: its calculation is committed before the test compares it)
**Then** the app's numbers equal the helper's to the cent, and the test file says the reference values are the helper's calculation (FR-18a; Edvard, 2026-11-23, replacing his own hand calculation planned on 2026-10-24).

Decided while planning (2026-11-28; the AI's choices unless Edvard is named):
- A Position is priced at a Copy Delay only when every one of its buy fills has a price at that delay; otherwise the whole Position is left out of that delay and counted (Edvard, 2026-11-28: FR-18a's wording; rejected: leaving out only the fills without a price, which would set a full bet's outcome against part of its cost). Story 6.1's "a buy with no such point is left out" means this.
- A partly sold Position's held shares are split over its buy fills in proportion to their size (300 and 100 bought, 100 sold: copied as 225 and 75). The Glossary's "that fill's share of the shares held at resolution" did not say how a sell is spread; this is the reading FR-3 implies (a partly sold Position is tested at the Entry Price over all its buys), and the fresh helper chose it too. Rejected: taking the sell off the first or the last fill, which moves the reference set's Follower PnL by about one to four dollars. The Glossary now says it (the AI's choice, 2026-11-28, put to Edvard with the review).
- A copy time after the Market closed gets no rule of its own: the Position is priced if a price was recorded then and left out and counted if none was (the plan as written; found by the review). A Wallet that buys just before the close is then mostly copied at about 1.00 for a profit of about $0, which pulls its Follower Return towards 0. Whether such buys should be left out instead is a question for Story 6.3 or 6.6 if the real data shows many of them.
- The Follower Fee uses the Market's listed rate and exponent, which is the rate Gamma gives today: s · rate · (p(1 − p))^exponent at the price the follower pays, the same formula as the Own Fee check (AD-12). The README says it is today's rate (Edvard, 2026-11-28; rejected: the rate the copied Wallet's own fill fitted, which is only known where the Wallet paid a taker fee). This settles the item deferred from Story 2.8.
- The Copy Sample is drawn from the tested Positions of the Wallet's after part as the Scan froze it, cut to the Scan's as-of time (AD-19), sorted by (condition, token); its random purpose is `copysample` with the Wallet as the unit (AD-15). Slivers are not sampled: every threshold uses the tested count (AD-11).
- Priced are every Before-Cut-off Passer, and every other top-N Wallet with at least the Minimum After-bets tested after Positions. A Wallet with fewer can never be in the Copy Pool (FR-18b), so it gets no price requests and no Copy rows. On the live Scan of Story 5.3 that is 118 of 200 Wallets and at most 9,644 Positions.
- What is stored for each priced Wallet: its after Positions (M) and sampled Positions (N), and for each Copy Delay the Positions priced and left out, the Follower PnL, the money spent and the Wallet's own Real PnL on the Positions priced at that delay, so the page compares like with like when Positions are left out. The Follower Return is the Follower PnL ÷ the money spent, and there is none when nothing was priced.
- The Copy phase is the last phase of a new Scan: its results are stored in the transaction that finishes the Scan, so a Scan that stops while fetching prices is not finished and resumes like any other stop; stored prices are not asked for again (AD-5, AD-4). A Scan that was already finished keeps its state: a job of its own kind (`copy`) runs only the Copy phase for it and adds the Copy rows; if that job stops, a new one goes on from the stored prices. One Scan or Copy Test job at a time.
- An unexpected error in the Copy phase of a new Scan (a bug, not an outage) does not fail the Scan: it is logged and the Scan finishes without a Copy Test, which a Copy Test job can add later (Edvard, 2026-11-28, after the review; rejected: failing the Scan like any other phase, which has no Resume and would lose a long Scan at its last step). An outage still stops the job with Resume.
- The schema rises to version 9: the Scan row says when it got its Copy Test, and two Copy tables are kept at every later schema change. Proven on a duplicate of the kept live database before the app is started on the live file, as in Story 6.1.
- The time estimate on the Scans page gains the price requests: 50 per Wallet `[ASSUMPTION]`, from the 9,644 Positions measured on the live Scan at about one request per token. It is calibrated on the last finished Scan's time with the price requests counted only when that Scan has a Copy Test.
- The reference set is one hand-made Wallet file (`tests/reference/follower-pnl-set.json`): two Markets with a fee, because a Market has two outcomes and so at most two Positions of one Wallet; a Position bought in three fills, the two outcomes of one Market, a Position partly sold before resolution, and a price that reaches the cap. The helper gets the PRD, the file and a note saying what each field is.
- One real Passer is copied live on the duplicate to prove the path. Only its counts are read (requests, Positions priced, left out); its Follower numbers are not looked at before Story 6.6, so the real result is not seen before the Random Group Check exists.
- No route or button in this story: the job is started from the code and the tests; the "Run Copy Test" button is Story 6.4.

### Story 6.3: The Random Group Check

As a user,
I want the Passers' copy result compared with random groups of Wallets from the same Scan,
So that I know whether following them beat picking at random, or was luck.

**Acceptance Criteria:**

**Given** a Scan's Copy Pool (every Wallet with at least the Minimum After-bets priced at the Main Copy Delay, Passers included)
**When** the Random Group Check runs at 5 minutes
**Then** the Passers' score is their average Follower Return, each Wallet counting equally; 10,000 random groups of the same size are drawn from the Pool with no Wallet twice in one group; Copy p-value = (1 + groups scoring ≥ the Passers) / 10,001; Copy Verdict *Beat random picks* below 0.05, else *No better than random picks* (FR-18b)
**And** *Not enough data* when no Passer is in the Pool or fewer than 1,000 `[ASSUMPTION]` different groups can be drawn; a Pool of 6 with 3 Passers (20 groups) shows it (FR-18b)
**And** the same data and Seed give the identical Copy p-value, and only the Main Copy Delay gives a Copy Verdict (FR-18b, AD-15).

**Given** the planted checks
**When** they run
**Then** a Scan of 10 forecaster Passers and 100 coin-flippers gets a Copy p-value < 0.01, and across 1,000 planted Scans of 110 coin-flippers with 10 picked at random as Passers the Copy p-value is < 0.05 in at most 7% (FR-18b)
**And** the shared-Markets gate holds: across 1,000 planted Scans where 10 coin-flipper Passers hold the same side of the same 40 Markets, the Copy p-value is < 0.05 in at most 7%; if it fails, no Copy Verdict is shown and the Random Group Check goes back to the plan (FR-18b, AD-20)
**And** both 1,000-run checks are marked `slow`: in full on Linux 3.14, 100 runs elsewhere, determinism checks unchanged on every job (AD-17).

Decided while planning (2026-11-28; the AI's choices unless Edvard is named):
- If the shared-Markets gate fails, the check is still built and stored, no Copy Verdict is shown, and the README says why (Edvard, 2026-11-28; rejected: redesigning the check to account for shared Markets, a PRD change that does not fit before the code freeze of 1 December). He was told before anything was built that it will probably fail: AD-20 had estimated about 27% instead of 5%, and a rough simulation outside the repository on 28 November (not the app's code, 1,000 runs per line) gave 5.0% for Passers picked at random and 21.8% to 38.4% for 10 Passers sharing 40 Markets.
- The gate's result must be a real test in the repository, not only that simulation (Edvard, 2026-11-28). If the gate fails, the test asserts the failure with the measured share, and fails if the Copy Verdict is switched on while the gate still fails (rejected: a test marked "expected to fail", which would sit in the test summary as a line of its own). What it asserts must make sense on the short run of 100 planted Scans too, not only on the 1,000 (Edvard, 2026-11-28, at the approval).
- Offline, the Copy Pool stays too small (only the forecaster and the speed trader have prices), so the check says *Not enough data* there; whether the offline coin-flippers get bets after the Cut-off Date is decided in Story 6.5 (Edvard, 2026-11-28).
- The planted Scans' design is fixed before anything is measured and is not tuned afterwards. A planted coin-flipper has 40 bets after the Cut-off Date by the coin-flipper rules (whole-cent prices from 0.10 to 0.90, won when a draw is below the price) and the price recorded 5 minutes after each buy is the buy price, so copying gives no edge; 40 for every one of them, so the gate's Passers differ from the other Wallets only in sharing their Markets. A planted forecaster has 100 bets at 0.50 with 70 won and the forecaster's price path. In the gate's Scans the 10 Passers buy the same outcome of the same 40 Markets at the same time and price. The planted Scans are built from Positions, fills and price points and run through the app's own follower and check code, not as 1,000 Scans through the store; one planted Scan run by the worker covers the wiring.
- The check's random purpose is `randomgroup` (code 4) and its unit is the check itself, with the Pool in address order (AD-15). Group scores are compared as exact sums, so a drawn group that is the Passers themselves always ties with them, whatever order it was drawn in. The 10,000 groups are always drawn, also when only a little over 1,000 different ones exist.
- The shared-Markets count is taken over the Copy Samples of every Before-Cut-off Passer, by Market: two Passers on opposite sides of one Market share it. That is FR-18b's wording ("the Passers' Copy Sample Markets"); it also counts a Passer that is outside the Copy Pool, so it can cover more Wallets than the score beside it (the review asked; kept as the plan says).
- In the Copy Pool a Wallet also needs a Follower Return at 5 minutes: one with nothing spent has no return to average. The follower's price is never below half a cent, so no Wallet is expected to be left out by this (the AI's choice; now in the Glossary).
- Stored per Scan, with the Copy rows and in the same transaction: the Pool's size, the Passers in it, their score, the groups drawn and how many scored at or above them, the Copy p-value (none for *Not enough data*), the shared Markets and the Passers' Markets, and the Pool Wallets not fully read. The Copy Verdict is not stored as text; it follows from the p-value by one rule in the core, and one switch there says whether it is shown.
- The schema rises to version 10. A Scan has a Copy Test only when it has the check: a Scan copied by Story 6.2's code loses its Copy rows at the schema change, which says so in the log. Nothing works them out again by itself: a Copy Test job does, and it asks for no price that is already stored. The live Scan of Story 5.3 has no Copy Test yet and is not touched by this; the change is proven on a duplicate of the kept live database first, as in Stories 6.1 and 6.2.

Measured while building (2026-11-28, with the app's own follower and check code; `tests/test_randomgroup.py`):
- 10 forecaster Passers and 100 coin-flippers: no random group of 10,000 scored at or above the Passers, a Copy p-value of 1/10,001.
- 110 coin-flippers with 10 picked at random as the Passers: the Copy p-value is below 0.05 in 53 of 1,000 planted Scans (5.3%), within the 7%. In the first 100 it is 8.
- **The shared-Markets gate fails:** with 10 coin-flipper Passers holding the same 40 Markets the Copy p-value is below 0.05 in 301 of 1,000 planted Scans (30.1%), and in 25 of the first 100. So, by Edvard's decision above, no Copy Verdict is shown: the switch in `core/copytest` is off, and the gate's test asserts the failure and fails if the switch is on. *Not enough data* is still said, because it claims nothing about the Passers (the AI's choice). Story 6.4's top of the page ("the Copy Verdict pill") has to be planned again from this when that story starts.
- What the two repeated checks assert on the short run (Edvard, 2026-11-28, "yes to the short run rule": the AI's proposal, put to him with the story after he had asked that the gate test make sense on 100 runs too): 100 planted Scans cannot hold a 7% line, since a check working at its designed 5% shows 8 or more of 100 in about 1 run set of 8, and these 100 are such a set. So below 1,000 runs both checks use the line a gate just holding (a true 7%) stays at or under in all but 1 of 1,000 run sets: 16 of 100. The random-Passers check must stay at or under it (8) and asserts the 7% as written on the full 1,000 (53); the gate's test must be above it on either run count (25 of 100; 301 against 96 of 1,000). Never fewer than 100 planted Scans are run. Rejected: asserting 7% on 100 runs (fails by chance), and running 1,000 on every job (about two and a half minutes more on each).
- Offline, the Sample Dataset's Scan has a Copy Pool of 2, the forecaster and the speed trader, both Passers: one possible group, *Not enough data*. The Passers' Copy Samples hold 300 Markets, none shared.
- Found by a planted bug: a check row the store refuses (a count that breaks a rule of the table) was refused when the Scan was finished, one step after the Copy phase, and failed the whole job of a new Scan. It is now treated like any bug in the Copy phase (Edvard's rule of 2026-11-28, Story 6.2): logged, and the Scan finishes without a Copy Test (AD-5). After the review, only a refusal of the Copy Test's own rows counts: a database that is locked or full, or a refusal about another table, fails the job as before, so a sound Copy Test is never dropped for it.
- After the review both repeated checks also assert the measured counts themselves on the two run counts the suite uses (8 and 25 of 100; 53 and 301 of 1,000), so the numbers in the README and the plan cannot drift from the code; the worker-run Scan is checked under a Seed that is not the default; and the check's two shared-Markets counts have no default value.
- The two repeated checks take about 8 seconds each on 100 planted Scans and about 77 seconds each on 1,000. The change to schema version 10 took 61 seconds on a duplicate of the kept live database (version 7, 1.14 GB): every Scan row identical, no miss against the README's numbers, the kept copy's checksum unchanged.

### Story 6.4: The Copy Test page

As a user,
I want what the Random Group Check can say first, and the per-Wallet numbers clearly marked as not luck-checked,
So that I do not mistake a single lucky Wallet for evidence.

**Acceptance Criteria:**

**Given** a finished Scan
**When** the user opens the *Copy Test* tab (shown in the Scan tabs of every finished Scan)
**Then** the first card is the Random Group Check at 5 minutes, and it always shows: Wallets in the Copy Pool, Passers in it, "N of the Passers' M Markets are shared by two or more Passers." and how many Pool Wallets are not fully read (FR-18b, UX-DR36, AD-25)
**And** no Copy Verdict pill is shown except *Not enough data*, with its reason; when the check drew its groups, one sentence says that the check gives no verdict and that the README says why (FR-18b: the shared-Markets gate fails, Story 6.3)
**And** the Copy p-value is shown nowhere on the page, in no wording, and neither is the Passers' average Follower Return (Edvard, 2026-11-28).

**Given** the per-Wallet table
**When** it renders
**Then** it has one row per Before-Cut-off Passer, ordered by Wallet address, never by profit, with "priced N of M" (N of the Wallet's M bets after the Cut-off Date got a price at 5 minutes) and, at 1, 5 and 30 minutes, Follower PnL and Follower Return next to the Wallet's own Real PnL on the same Positions; the 1- and 30-minute columns are tagged "Extra information" (FR-18a, UX-DR36)
**And** its caption is "These per-Wallet numbers are not luck-checked, and the Random Group Check above gives no verdict: nothing on this page says a result was more than luck."
**And** under it stand the positions left out per delay and "Follower PnL adds half a cent per share for the spread and ignores the follower's own price impact. The half cent comes from large liquid Markets; thin Markets were not measured and may cost more. So it is still an upper bound."
**And** in Offline Mode the page says: "On the Sample Dataset, every Passer listed here is a made-up Wallet, not a real trader: no real Wallet passed before the Cut-off Date. Some are coin-flippers that passed by luck."
**And** a Wallet opens its Verdict page with "← Back to Copy Test (Cut-off Date …)" (UX-DR37), and the page shows the Seed (FR-11); the table polish is what slips first.

**Given** a finished Scan that has no Copy Test (Edvard, 2026-11-28)
**When** the user opens its *Copy Test* tab
**Then** the tab says so, says about how many price requests a Copy Test makes and roughly how long it takes, and has a "Run Copy Test" button; the app never starts it by itself
**And** a press queues the Copy Test job and lands on the Scans page, where the progress is; the Scan's row there says "Finished · no Copy Test" until it has one
**And** while another Scan or Copy Test is queued or running, the button is visible and unavailable, with a line saying why; a second press starts nothing new; Offline Mode behaves like a live run; a Scan whose data was rebuilt has no button and one sentence saying that a Copy Test cannot be run for it; after a Copy Test job that stopped, was interrupted or failed, the tab and the Scan's row say so and the button is offered again.

Decisions when the story was planned (2026-11-28 and 2026-11-29):

- **The luck number is not on the page** (Edvard, 2026-11-28): "a % sitting next to a list of traders reads like proof no matter what the box above it says, n people skip warning boxes. the readme is where someone actually reads the reasoning so it can live there". Rejected: the AI's recommendation, the number inside a warning box with the shared-Markets count right under it. The README carries what the number means and what the planted tests measured.
- The Passers' average Follower Return is not shown over the table either: it is the same kind of number (the AI's choice, by Edvard's reasoning; listed to him before he approved the spec).
- **The button sits on the Copy Test tab only** (Edvard, 2026-11-28, the AI's recommendation; rejected: the Scan list, or both): the tab has room to say what starts, and one place means fewer states.
- **The button's states** are those of the last criterion (Edvard, 2026-11-28, as the AI proposed them).
- **The table is ordered by Wallet address** (Edvard, 2026-11-28, the AI's proposal), so it does not read as a ranking.
- **The caption** (Edvard, 2026-11-29, the AI's recommendation; rejected: the earlier "Only the Random Group Check above is.", which points at a result the page does not show).
- **The upper-bound sentence** (Edvard, 2026-11-29, the AI's recommendation; rejected: keeping the earlier wording). The earlier wording said Follower PnL "ignores the spread", which has been wrong since Story 6.2 added the Spread Allowance; the AI found it while writing the spec.
- **The Offline Mode note** (Edvard, 2026-11-29, the AI's recommendation; rejected: no note). First approved as the sentence he added to the Hold-up page in Story 5.2; the code review showed that sentence is not true here (it says the Passers were "built to have skill", and six of the ten rows offline are coin-flippers that passed by luck), so the page has a sentence of its own (Edvard, 2026-11-29, after the review; rejected: keeping the Hold-up page's sentence).
- **"priced N of M" counts what was priced** (Edvard, 2026-11-29, after the review, the AI's recommendation; rejected: N as the size of the drawn sample, the PRD's first wording): N is the bets that got a price at 5 minutes. With the sample's size, a Wallet with no recorded prices read "priced 100 of 100" beside a row of dashes. FR-18a says so now.
- **The table lists every Passer, also one with nothing priced** (Edvard, 2026-11-29, after the review; rejected: only the Wallets with something priced). The approved spec's scenario table had said "two table rows" for the offline Scan; it has ten. The AI's mistake, found when the app was run.
- **Two lines the AI added after the review, accepted by Edvard** (2026-11-29): who a Passer is, under the table's title, and that a row opens the Wallet's Verdict for the whole Scan.
- The AI's choices, listed to Edvard: the table shows the Passers only (FR-18a); the tab is on every finished Scan, so a Scan without a Copy Test has a place for its button; the estimate beside the button is left out in Offline Mode, where nothing is requested; the no-verdict sentence reads "The Random Group Check gives no verdict, because in the app's own tests it passed by luck too often when Passers share Markets; the README says why."; the Scan list's status texts are "Finished"; "Finished · no Copy Test"; "Finished · Copy Test waiting to start"; "Finished · Copy Test running"; "Finished · Copy Test stopped at 1,200 of 18,000: Polymarket did not answer"; "Finished · Copy Test interrupted at 1,200 of 18,000"; "Finished · Copy Test failed"; while a Copy Test job is queued or running the Scans page's box says "A Copy Test is running (…). You can start a new Scan when it finishes."; a test fails if the verdict switch (`COPY_VERDICT_SHOWN`) is turned on, so that turning it on plans this page again.

### Story 6.5: Copy windows in the Sample Dataset

As the examiner,
I want the Copy Test to run offline on the real Sample Wallets,
So that I can check it without the network.

**Acceptance Criteria:**

**Given** the build-sample script from Story 2.6
**When** it is extended and run on the raw capture zip (checked against its SHA-256 first)
**Then** it adds, for each real Wallet the app prices in the offline Scan (at least 10 tested bets after the Cut-off Date: 4 of the 10, see below), the price points inside the windows of its Copy Sample as drawn by the core rule with the default Seed, as `records` JSON (AD-14); the forecaster's and the speed trader's price paths are already in their files (Epic 4)
**And** the committed Sample Dataset stays under 50 MB, the output is identical on a re-run, and nothing is edited by hand (AD-14)
**And** an offline Scan with the default Cut-off Date shows a Copy Test page with sockets blocked
**And** stage 2 is closed: all tests pass in CI on the three systems and the README covers the Scan, Hold-up Test and Copy Test (NFR-12).

**Decisions made when the story was planned (2026-11-30):**

- **Checked first: the capture covers the windows.** The raw capture's own price files (one per Wallet, fetched from the old route on 21 to 23 October 2026 with the same window rule) hold one-minute points for the Copy Samples: no token marked coarse, no failed request, median gap 60 seconds. So the story is built from the capture alone, with no new download.
- **Which real Wallets get prices** (Edvard, 2026-11-30, the AI's recommendation; rejected: all 8 Wallets of the offline Scan, about 0.2 MB that the app would never read): the ones the app itself prices, with at least 10 tested bets after the Cut-off Date. That is 4 of the 10: 0x0f4b0a (89 later bets), 0x29306d (10), 0x736483 (13) and 0xd3a6e5 (307, of which 100 are drawn). 0xd218e4 and 0x63d43b are not in the offline Scan (Story 4.7); 0x091596, 0x729806, 0x94884d and 0xcf0d7f have fewer than 10 later bets. The first wording, "each of the 10 real Wallets", was written before the offline Scan existed.
- **The coin-flippers get no bets after the Cut-off Date and no price paths** (Edvard, 2026-11-30, the AI's recommendation; rejected: adding them so the Random Group Check draws offline). It would change every offline Hold-up number in the README and its tests the day before the code freeze, and the page would still show no verdict. Offline the check says *Not enough data*; the planted Scans in the tests are where it draws. This settles the question left open on 2026-11-28 (Story 6.3).
- **The steady sharp keeps no price path** (Edvard, 2026-11-30, the AI's recommendation; rejected: a flat path, which FR-13 does not give it). Its row stays "priced 0 of 100" with the left-out line: the one place offline where that rule shows.
- **Seven sampled bets have no price in the capture and are left out and counted** (Edvard, 2026-11-30, the AI's recommendation; rejected: fetching them from Polymarket now, with new fetch code on a route that may not answer). The capture priced only the Markets it had as resolved, and these were not: six resolved in November 2026, one on 21 October, the capture's first day. One of 0x0f4b0a's bets, six of 0xd3a6e5's. (Corrected after the review, 2026-11-30: it first said all seven "resolved after the capture was made", and did not mention an eighth bet, of 0xd3a6e5, that has captured prices with a hole at the 1- and 5-minute copy times and is left out at those two delays. So 8 sampled real bets are left out at 5 minutes, 7 at 30.)
- **The Wallet on the line** (Edvard's own check before the expected numbers were locked, 2026-11-30): 0x29306d has exactly 10 tested later bets, and the Copy Pool needs 10 priced at 5 minutes, so one bet without a price would put it out of the Pool (5 Wallets, 10 possible groups). Checked with the app's own functions on the capture's points: all 10 are priced at every delay. A test pins it and the README names it.
- **What the offline page then shows:** a Copy Pool of 6 (forecaster, speed trader, the four real Wallets) with 2 Passers in it, *Not enough data*, "Only 15 possible groups; at least 1,000 are needed.". The table is as before: it lists Passers only, and no real Wallet passed before the Cut-off Date.
- The AI's choices, listed to Edvard: `load-sample` drops the stored price windows with route `sample`, so an offline database that ran a Copy Test before this story asks the files again; a captured token marked coarse or with a failed request is not stored, only counted; `dataset.json` records the Seed and, per Wallet, what the capture had for each sampled bet (with prices, asked but without a point, not in the capture, asked for too short a window, coarse or failed: the five counts add up to the sampled bets); the build reads every written window back through `OfflineClient` and refuses to finish unless it gives the capture's points; no real Wallet's follower number is printed, pinned in a test or written into the README in this story (Story 6.6 reports real data).

### Story 6.6: Real data, reported either way

As the examiner,
I want to see what the Copy Test says about real Wallets, whatever it is,
So that I can judge the method on reality, not only on made-up Wallets.

Beyond the stage 2 minimum (PRD §6.1). The live Hold-up run moved to Story 5.3 (2026-11-18).

**Acceptance Criteria:**

**Given** the old price route still answers (the daily check says one-minute)
**When** the Copy Test runs on Story 5.3's real Scan with the default Cut-off Date (or a new one, if Story 5.3 was not done)
**Then** its Copy Test results (since 2026-11-28 without a Copy Verdict: the shared-Markets gate fails, FR-18b; the check's numbers and the shared-Markets count are reported with that said), the Scan size, Markets used and Wallets not fully read are written into the README and the reflection notes, whichever way they come out (SM-5, NFR-13, SM-C2).

**Given** the old route is gone at that time
**When** the real-data run is made
**Then** the Copy Test runs on the frozen 50-Wallet insurance pool (`spike/INSURANCE-RULE.md`, captured October 2026) with the app computing Passers, Copy Samples and the Random Group Check as usual, and the page and README state its limits: a pool of 50 fixed in advance, not the app's Scan; ranked by the spike's estimate, not the app's final Real PnL; *Not enough data* with fewer than 2 Passers, reported as it comes out (PRD FR-18c fallback)
**And** the Hold-up Test still runs on a real Scan (Story 5.3), because it needs no prices.

**Given** the 1 December hard stop
**When** this story runs after it
**Then** that is allowed, because it runs the app and writes up results and adds no new code (Edvard, 2026-10-24).

Open items, decided while planning (Edvard, 2026-11-30, "1a 2 yes 3a 4 yes 5 yes 6a 7 yes 8 yes", each the AI's recommendation), before any real Wallet's follower number was read:

- **The Scan and the file.** The Copy Test runs on Scan 2 of Story 5.3 (200 Wallets, Cut-off Date 1 July 2025, Seed 44), started with the app's own *Run Copy Test* button, in `instance/live.db` itself. That file holds the same two Scans and row counts as the kept copy (checked 30 November), and the kept copy stays the untouched original (rejected: a second duplicate outside the repository).
- **A trial first.** The Copy Test of Scan 1, the 10-Wallet trial Scan, runs first: it has no Passers, so no follower row can be read from it, and it shows a fault on live data while a fix is still allowed. One line in the README. Scan 2's Copy Test is the result, named before either starts; no other Seed, date or Scan is run to get a nicer result. The AI runs the trial; Edvard starts the app in his own terminal and presses the button for Scan 2.
- **The reporting rule is fixed first.** What the README reports, and the sentence that follows the Random Group Check's count for each way it can come out (under 5% of the draws, 5% or more, *Not enough data*), are written in the story's spec (`_bmad-output/implementation-artifacts/spec-6-6-real-data-reported-either-way.md`, *Reporting rule*). The commit with that spec is pushed before any run, so GitHub's time shows the order (rejected: a local commit only, which Story 5.3's review called thin proof). Every Passer's row is reported with all three delays, in address order, none picked out; the check's count is reported with the Passers' average return, and never as a verdict.
- **Buys just before a Market closes** (open since 28 November: copied at about 1.00 for about $0, which pulls the Follower Return towards 0) are counted by a script outside the repository that calls the app's own functions. The rule, fixed now: a sampled bet with at least one fill whose follower price at 5 minutes is 0.99 or more. The README gives the count as a limit, marked as worked out and not shown by the app (rejected: one sentence with no count).
- **Stage 3 stays parked.** PRD §6.1 says stage 3 is picked up if all of stage 2 is done before the code freeze on 1 December. A run that finishes on 30 November meets that with hours left, which is no time to build it. README and PRD §6.1 will say so.
- **Found while planning:** the plan's fallback, the 50-Wallet insurance pool (FR-18c), has no code in the app. If the old price route stops giving one-minute prices before the run, the run stops and Edvard decides; using the pool would be new code. On 30 November the route answered the daily check's request with 60 points one minute apart. The Resume helper of Story 5.3 does not fit a Copy Test job (it presses a Scan's Resume); after a stop the button is pressed again by hand.

How it went (2026-11-30): the plan commit with the reporting rule was pushed at 12:38:33 Norwegian time by the PC's record of the push (commits 995722c and 38645c7; Edvard had cut one sentence of the AI's from the decision log before the push); GitHub's test run for that push was created at 12:38:36. The app was first started at 12:38:46, the trial at 12:40:10. That start changed `instance/live.db` to the current layout in about a minute, with every Hold-up number of Story 5.3 unchanged. The trial, the Copy Test of the 10-Wallet Scan, made 546 price requests in 1 minute 51 seconds and said *Not enough data* (a Copy Pool of 5, no Passer); the button had said "up to about 500". Edvard then started the app in his own terminal and pressed *Run Copy Test* for the 200-Wallet Scan: 12:47 to 13:14, 26 minutes 42 seconds in one run, 8,240 price requests on the bar, no stop, every price from the old one-minute route. Result as the app stored it: 112 of the 200 Wallets priced, a Copy Pool of 110 with 7 of the 9 Passers in it, 16 of the Passers' 614 Markets shared by two or more Passers; the Passers' average Follower Return at 5 minutes 20.0%, and 17 of the 10,000 random groups did at least as well. By the rule fixed in advance that count is reported with the sentence for "under 5%", which says it is not a verdict (the shared-Markets gate fails, FR-18b). Edvard's own check when the run was finished: one row read nothing priced at every delay. There are two such rows, and both are right: one Passer stopped trading before the Cut-off Date, the other only sold after it, in Markets the app leaves out because of conversions; they are the two Wallets the Hold-up Test counts as dropped. Buys just before a Market closes, by the rule fixed in advance: 115 of the Passers' 612 bets priced at 5 minutes, 1,275 of 8,180 in the whole Copy Pool. It is in the README under *The Copy Test on a live Scan*, with what it can and cannot tell, and in the reflection notes; the reflection report itself is still to be written. No code changed. Stage 2 is closed with one known exception: the shared-Markets check of FR-18b fails, so not all of milestone 2c's checks pass (PRD §6.1), and the planning note above that the run "meets" the rule for stage 3 holds only with that exception. A copy of the database with the Copy Test lies in the data folder outside the repository (`live-scan-200-copy-test-2026-11-30.db`, with its SHA-256 file). Found on live data and not fixed (listed in `.logs/edvard-tokle/issues.md`): the button's estimate is not a ceiling (546 requests against "up to about 500"); Edvard chose a README sentence over a fix the day before the freeze. After the review he also decided (2026-11-30, "1a 2a 3a 4 yes"): the README keeps its explanation of the two empty rows; it gets a limit saying that how far the 30.1% applies at this Scan's level of shared Markets was not measured; and Story 6.6 and Epic 6 are set to done in this pull request.

## Epic 7: Where is the edge? Domain Verdicts

**Parked, not built** (Edvard, 2026-11-20 and 2026-11-30; PRD §6.1). None of the stories below was started. They are kept as planned, for a later version; "the user sees" below describes the plan, not the app. (Marked here 2026-12-12.)

The user sees a Domain table on the Verdict page, with or without a model key. Stage 3 is likely to be partial, so its stories are ordered so that stopping after any one still leaves something that works and can be demoed, and no story only makes sense once a later one lands (Edvard, 2026-10-24).

### Story 7.1: Domain Verdicts with tag labels

As a user,
I want to see in which Domains a Wallet's edge is, even without a model key,
So that "skilled" is not one blended number.

**Acceptance Criteria:**

**Given** Mock LLM Mode for Domains (on by default with no key, or `--mock-llm`)
**When** a Market needs a Domain
**Then** `TemplateModel`'s tag rules map the event tags on the stored Market record to exactly one of politics, sports, crypto, macro, other, written from Edvard's committed Domain definitions, with a Market whose tags are all off the map going to *Other*; the label is stored with source `tag-rules` and its date, keyed by (Market, source), and reused (FR-15, FR-19, AD-16; tag rules: Edvard, 2026-11-05; one Domain per Market and the *Other* rule: AI's proposal, Edvard confirmed)
**And** the tag rules are checked on a small set of Markets kept apart from the 50 hand-labelled ones, and they are never run on those 50 before Edvard's labels are committed (FR-19).

**Given** the raw capture, which holds no tags
**When** the Sample Dataset is rebuilt for Domains
**Then** a one-off script reads the Sample Wallets' event tags once from Gamma and saves them next to the capture zip with their own SHA-256 file, and the build-sample script from Story 2.6 is extended to add them to the Market records, with nothing edited by hand (AD-14; AI's proposal, Edvard confirmed, 2026-11-05)
**And** the script leaves out the events behind the 50 hand-label Markets, and adds them only once Edvard's definitions and labels are committed (FR-19; Edvard, 2026-11-05).

**Given** a Wallet's tested Positions
**When** the Domain Verdicts run
**Then** each Domain with at least 30 Resolved Positions gets its own Skill Test, its p-value multiplied by the number of Domains tested (capped at 1) before the Verdict is chosen; Domains under 30 show *Not enough data* and do not count toward the multiplier; *Other* is a Domain like the rest (FR-20)
**And** each result's scope is its base set plus the Domain, keyed with the label source (AD-22), and its phrases use the adjusted p-value (AD-25).

**Given** the generator
**When** it runs
**Then** it also makes the split-domain trader (60 bets at 0.50 in crypto with exactly 42 won; 60 at 0.50 in sports with exactly 30 won), which gets crypto *Skilled (high confidence)* and sports *No evidence of skill* (FR-13, FR-20).

**Given** the Verdict page
**When** a Wallet has Domain results
**Then** after the honesty notes the Domain table shows Domain, Resolved bets and a Domain Verdict pill per row, the note "Each Domain's odds are adjusted for testing several Domains.", and the tag "Labels: Polymarket tags" (FR-21, UX-DR40, AD-13)
**And** in Offline Mode the table uses the stored tag labels only and never calls a model (FR-14; Edvard, 2026-10-24).

**If stage 3 stops here:** the Domain table works fully online and offline with tag labels, and the split-domain check passes.

### Story 7.2: Model labels with the 80% gate

As a user,
I want Domains labelled by a language model whose accuracy was checked against a person,
So that the Domain table is trustworthy when a key is set.

**Acceptance Criteria:**

**Given** the 50 Markets in `sample_data/hand_labels/markets.csv` (drawn by `spike/hand_label_draw.py`: 5 per Sample Wallet, seeded, resolved Markets only)
**When** Edvard labels them
**Then** in one sitting he first writes a one-line definition of each Domain, saying where the overlap cases go (the AI suggests none), then labels blind: the file shows only each Market's question, with no tag-rule label, model label, category or tag field (Edvard, 2026-10-24)
**And** the definitions and the labels are committed together before either labeller (tag rules or model) runs on these 50, and are never edited afterwards (FR-19, AD-16); done 2026-11-05, with the definitions in `sample_data/hand_labels/domain-definitions.md`.

**Given** a key in `.env`
**When** a Market needs a Domain online
**Then** the key is read only from `.env` through the settings object and never logged (NFR-5), and `AnthropicModel` in `data/model.py` asks `LLM_MODEL` (default `claude-haiku-5-5`, effort low) with Edvard's Domain definitions quoted word for word in the prompt and structured output limited to the five Domains; the label is stored with the model ID and date and reused; classifying again is an explicit command, never a side effect (FR-19, AD-16).

**Given** the gate command, run by hand with a key
**When** it labels the 50 Markets with the model
**Then** agreement with Edvard's labels is computed (case-insensitive), and the result is written to a committed report (SM-6)
**And** below 80% `[ASSUMPTION]` the model setting is raised to a larger model, the check is re-run, and both results are reported (FR-19)
**And** tests run against a fake model with sockets blocked; the real model is called only by this command and in normal online use (AD-17).

**Given** the Verdict page online with model labels
**When** the Domain table renders
**Then** its tag reads "Labels: Claude Haiku 5.5" (or the model actually used); if the model does not answer, the table is replaced by "Domains are not available: the language model did not answer." (UX-DR40); with no key, Story 7.1's tag labels are used and tagged as such.

**Given** a model call for a Market's Domain
**When** it fails or answers with anything other than one of the five Domains
**Then** it is tried at most 3 times in all; an answer outside the five Domains is never stored and counts as a failure; a Wallet with any Market still unlabelled gets the "Domains are not available" message instead of the table, and no Market is put in *Other* by default (FR-19; Edvard, 2026-11-18, rejecting the feedback's "Other with source fallback" because it would skew the *Other* Domain)
**And** a test with a fake model that answers "finance" checks that nothing is stored and the message is shown (FR-19)
**And** the README states how many model calls the Sample Dataset needs (one per Market, stored and reused) and an estimate of their cost (FR-19).

**If stage 3 stops here:** the same table with model labels and a measured agreement rate; without a key it falls back to Story 7.1.

## Epic 8: Bots and plain-language explanations

**Parked, not built** (Edvard, 2026-11-20 and 2026-11-30; PRD §6.1). None of the stories below was started. They are kept as planned, for a later version; "the user sees" below describes the plan, not the app. (Marked here 2026-12-12.)

The user sees a market-maker Flag where it applies and a checked Explanation of at most 60 words. Ordered by the same stop-anywhere rule as Epic 7. If time runs short, Story 8.3 slips first, then 8.2; Story 8.1 is cheap pure rules and goes last (Edvard, 2026-10-24).

### Story 8.1: The market-maker Flag

As a user,
I want to be warned when a Wallet looks like a bot or market maker,
So that I do not read its profit as forecasting skill.

**Acceptance Criteria:**

**Given** a Wallet's activity rows (AD-10)
**When** `core/flags` runs
**Then** it Flags the Wallet when at least 2 of 3 rules hold: it bought both outcomes in at least 30% of the Markets it traded; it sold at least 80% of the shares it bought; the median time from buy to sell, over the shares it sold, is under 1 hour `[ASSUMPTION: starting values]` (FR-22).

**Given** the generator
**When** it runs
**Then** it also makes the synthetic market maker (many small buys and sells on both sides of the same Markets, flat inventory), which is Flagged; the coin-flipper and sharp-trader Synthetic Wallets are not (FR-13, FR-22).

**Given** a Flagged Wallet
**When** its Verdict page renders
**Then** a compact warning box under the odds phrase reads "⚠ Likely market maker (heuristic, may be wrong)", read with a hidden "Warning:", and the Verdict is unchanged (FR-22, UX-DR38).

**If stage 3 stops here:** the Flag works on its own, with no key.

### Story 8.2: Template Explanation, checked

As a user,
I want a short plain-language sentence or two explaining the Verdict,
So that I understand it without reading the statistics.

**Acceptance Criteria:**

**Given** any Verdict (and the Domain Verdicts when Epic 7 is built)
**When** the Verdict page renders
**Then** directly under the Verdict card an Explanation of at most 60 words `[ASSUMPTION]` is built from templates that take every number and phrase from `core/phrases`, with the info tag "Template text" (FR-23, FR-15, UX-DR39, AD-25).

**Given** the Explanation check in `services` (FR-24, AD-16)
**When** any Explanation is about to be shown
**Then** code checks that it names the same Verdict and the same odds phrase as the card and contains none of the banned or avoided words; a failing Explanation is replaced by the template and the replacement is counted (FR-24)
**And** the words come from the one list in the code, copied from EXPERIENCE.md *Voice and Tone* (banned plus "also avoided"), and the test plants each word on the list in an Explanation and checks it is replaced (FR-24)
**And** across every Sample Dataset Wallet and Domain Verdict the template replacement count is 0, because a template that fails the check is a bug (SM-7).

**If stage 3 stops here:** every Verdict has a checked Explanation, with no key.

### Story 8.3: Model-written Explanations

As a user,
I want the Explanation written by the language model when a key is set, and only when it is correct,
So that it reads naturally without ever claiming more than the test shows.

**Acceptance Criteria:**

**Given** a key in `.env` and the app online
**When** an Explanation is needed
**Then** `AnthropicModel` writes it (at most 60 words), it passes through the Story 8.2 check, and a failing one is replaced by the template with the "Template text" tag and counted (FR-23, FR-24, AD-16)
**And** a planted Explanation with a wrong Verdict is replaced by the template (FR-24)
**And** if the model does not answer, the template is shown with its tag (UX-DR39).

**Given** Offline Mode
**When** an Explanation is needed
**Then** the model is never called, even with a key set; the template is used (FR-14, AD-13).

**Given** the Sample Dataset's Wallets and Domain Verdicts run online with the model
**When** the replacement rate is measured
**Then** the share of Explanations replaced is reported in the README, whichever way it comes out, with no target (SM-7, SM-C3).

**If stage 3 stops here:** the full stage 3.

## Epic 9: Start it the same way anywhere

Added on 28 November 2026 at Edvard's request, before Story 6.3: "a dockerfile so anyone can start the app the same way on a clean machine, offline mode by default", tested from scratch. It is a second, optional way to start the app (PRD §8); the three uv commands stay the first, and nothing under `src/` or `tests/` changes. It was built before the code freeze of 1 December.

### Story 9.1: Run in a container

As an examiner with Docker and nothing else installed,
I want to build one image and start the app with one command,
So that it starts the same way on my machine as on the author's, with no Python or uv to set up.

**Acceptance Criteria:**

**Given** a fresh checkout and Docker
**When** `docker build -t liquidoracle .` and then `docker run --rm -p 127.0.0.1:8044:8080 liquidoracle` are run
**Then** http://127.0.0.1:8044 shows the app in Offline Mode with the Sample Dataset loaded, and the sharp trader's Verdict page says "Skilled (high confidence)" (NFR-1, FR-14)
**And** a CI job runs these two commands as written in the README on every push and checks that page (AD-17)
**And** an offline Scan started in the container finishes, covers the 1,000 coin-flippers, and its Watchlist and Hold-up Test open; the CI job checks this too (FR-16, FR-17; review, 2026-11-28: a Scan also finishes on half a Sample Dataset, so its size is checked).

**Given** the container
**When** the app starts in it
**Then** it still binds 127.0.0.1 only; a forwarder in the container passes the published port to it, and the README's command publishes that port on the reader's own computer only (AD-23, NFR-3; Edvard, 2026-11-28: rejected a `--host` flag)
**And** the README states the limit: the forwarder listens on every address of the container, so publishing the port without `127.0.0.1:` opens the app to the network, and other containers on the same Docker network can reach it (review, 2026-11-28)
**And** a POST from another site is refused as outside the container (Story 4.4)
**And** Ctrl+C and `docker stop` stop it within a few seconds.

**Given** the image
**When** its files are listed
**Then** only `pyproject.toml`, `uv.lock`, `.python-version`, `README.md`, `src/` and `sample_data/` came from the repository: no `.env`, no `instance/`, no git history (NFR-5); a `.env` or local notes saved inside `src/` or `sample_data/` stay out too, and the CI job plants such files and checks (review, 2026-11-28)
**And** its packages are the lockfile's, without the test-only ones, and the app runs as a user that is not root.

**Given** the README
**When** the container section is read
**Then** it gives the prerequisite, the two commands, the address, how to stop, how to use another port, how to keep Scans between starts (and how to reload the Sample Dataset into a kept volume after a newer build), how to start live mode, how to give the container a `.env`, and that pages show UTC unless a time zone is given
**And** it says what was tried and what was not: built and started on Linux (CI on an x86 and on an ARM runner, and Docker inside WSL on the author's PC), not with Docker Desktop on Windows or macOS (Edvard chose WSL over Docker Desktop, and after the review added the ARM runner, 2026-11-28).

**Given** this story
**When** it is done
**Then** `git diff` against main shows no change under `src/` or `tests/`, and all tests pass as before.


