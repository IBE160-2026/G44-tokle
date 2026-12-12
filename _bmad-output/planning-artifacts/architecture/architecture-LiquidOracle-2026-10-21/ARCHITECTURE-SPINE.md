---
name: 'LiquidOracle'
type: architecture-spine
purpose: build-substrate
altitude: initiative
paradigm: 'layered, functional core / imperative shell'
scope: 'LiquidOracle v1, stages 1-3: the whole local app (FR-1 to FR-24, PRD s8)'
status: final
created: '2026-10-21'
updated: '2026-11-21'
binds: [FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8, FR-9, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21, FR-22, FR-23, FR-24]
sources:
  - _bmad-output/planning-artifacts/prds/prd-LiquidOracle-2026-10-12/prd.md
  - _bmad-output/planning-artifacts/prds/prd-LiquidOracle-2026-10-12/addendum.md
  - _bmad-output/planning-artifacts/ux-designs/ux-LiquidOracle-2026-10-16/EXPERIENCE.md
  - _bmad-output/planning-artifacts/ux-designs/ux-LiquidOracle-2026-10-16/DESIGN.md
  - spike/FINDINGS.md
companions: []
---

# Architecture Spine — LiquidOracle

## Design Paradigm

One Python program in layers: a **functional core** of pure functions inside an **imperative shell** that does all input and output.

| Layer | Package | Holds |
| --- | --- | --- |
| records | `liquidoracle.records` | The shared record types (`Position`, `ActivityRow`, `Market`, `PricePoint`, …). No app imports |
| web | `liquidoracle.web` | Flask routes, Jinja2 templates, static files (CSS, JS, fonts) |
| services | `liquidoracle.services` | Workflows: fetch, build, test, save; the job worker; the Explanation check |
| core | `liquidoracle.core` | Position building, Skill Test, Hold-up and Copy Test maths, Flags, number phrases. Pure functions |
| data | `liquidoracle.data` | Every outside system: Polymarket client, SQLite store, language model, offline stand-ins |

```mermaid
flowchart TD
  web --> services
  services --> core
  services --> data
  core --> records
  data --> records
  services --> records
  web --> records
  data --> PM[(Polymarket Data API v2, Gamma, price history)]
  data --> DB[(SQLite file)]
  data --> LLM[("Anthropic API (stage 3, parked: not built)")]
```

Arrows are the only allowed imports. `core` imports only `records`, the standard library and numpy.

## Invariants & Rules

### AD-1 — Layer imports point one way, and a test enforces it [ADOPTED]

- **Binds:** all
- **Prevents:** network, database, web or model code leaking into the tested core (PRD s8 Testable core); layers importing each other.
- **Rule:** imports follow the diagram above. One automated test parses every module of every layer and fails on any import the diagram does not allow, including any network, database, web or model library inside `core`.

### AD-2 — One client per outside system, typed records out, read-only [ADOPTED]

- **Binds:** FR-1, FR-2, FR-3, FR-16, FR-18, FR-19, FR-23
- **Prevents:** field or endpoint changes spreading through the code (Data API v1 retires 2026-10-24); a filter silently dropped mid-walk; anything placing orders or holding keys.
- **Rule:**
  - Only `data/polymarket.py` calls Polymarket, with GET requests to public endpoints and no keys. It uses Data API v2, Gamma and the price-history routes (AD-24), never Data API v1.
  - It returns `records` types. Nothing above `data/` sees raw JSON.
  - A cursor walk sends identical parameters on every page, and a test enforces this.
  - Only `data/model.py` calls the language model. (Stage 3, parked: `data/model.py` was never written; see the note under the Stack table. Marked here 2026-12-12.)

### AD-3 — One shared, locked rate limiter; errors are classified [ADOPTED]

- **Binds:** FR-2, FR-16, FR-17, FR-18; PRD s8 Polite to Polymarket
- **Prevents:** two threads each thinking they are under the limit; a pace above the PRD's limit; unclassified errors reaching a page or killing a job.
- **Rule:**
  - Every Polymarket request passes one process-wide limiter guarded by a lock.
  - The pace is the setting `POLYMARKET_REQUESTS_PER_SECOND`, default 5 `[ASSUMPTION]`. Values above 5 are rejected at startup. (Published limits: docs.polymarket.com/api-reference/rate-limits.)
  - Timeouts, 429, 503, a Gamma or CloudFront 403, and an empty Gamma 404 on a list route (seen during a 2-minute Gamma outage, 2026-10-21) are retried, at most 3 tries in all. When the response carries a `Retry-After` header (usually a 429 or a 503, but on any retried answer), the client waits exactly that long instead of its own back-off, because that is what the header asks; otherwise it backs off. Each wait counts as one of the 3 tries. This is the one retry policy for every retried error (Edvard, 2026-10-24). A `Retry-After` longer than 60 s `[ASSUMPTION]` is not waited out: the client raises `PolymarketUnavailable` at once, because nobody waits minutes for a page. The 5xx answers 500, 502 and 504 and a failed connection (no internet, DNS) are retried the same way; any other answer that is not data or a 4xx (for example 501 or a redirect) raises `PolymarketUnavailable` without a retry, because to the user they are the same as an outage (Edvard, 2026-11-20, Story 2.1). After the third they raise `PolymarketUnavailable`, which stops the job cleanly as `stopped` (resumable, AD-5), so an outage pauses a Scan instead of hanging it. Any other 4xx raises `PolymarketBadRequest` and is logged. (Edvard, 2026-10-23.)
  - A page that times out mid-walk restarts the walk with a smaller `limit`, because the cursor fixes the page size. If that also fails, the read is partial.

### AD-4 — Cache: freshness belongs to a covered range [ADOPTED]

- **Binds:** FR-2, FR-18, FR-19
- **Prevents:** a lookup reusing a Scan's window, or the reverse, and showing a wrong Verdict with 0 network calls; re-fetching data that cannot change.
- **Rule:**
  - Freshness belongs to a snapshot (AD-19). A read is a cache hit only when **one** complete snapshot's own range covers the requested window and was fetched less than 24 hours ago `[ASSUMPTION]`. A snapshot's range is its window limit plus its Cut-off Date and side (none for a lookup), so a lookup never reads a Scan's part and a Scan never reads a lookup's window or a part at another date; a Scan's part is reused only for the same Wallet, Cut-off Date and side (Edvard, 2026-11-26, Story 4.3). Rows are never merged across snapshots, and a missing part is never fetched as a gap: the whole window is fetched again. One function in `data/store.py` answers "which snapshot serves this window".
  - When Polymarket does not answer (FR-2), the page offers stored data only from a snapshot whose range matches the view, labelled with its fetch date. Otherwise it says there is no stored data for this view.
  - Offline Mode never goes stale: it queues no jobs and serves its stored snapshots whatever their age, since the Sample Dataset is the only source (Story 2.5).
  - Gamma Market records, fee schedules and price-history windows never expire once the Market is resolved. Records of open Markets expire with the Wallet lists.
  - Domain labels are keyed by (Market, label source) (AD-16).

### AD-5 — Background work: one worker thread, lookups first [ADOPTED]

- **Binds:** FR-1, FR-2, FR-16, FR-17, FR-18
- **Prevents:** a 70-minute Scan inside a web request; a lookup waiting behind a Scan; two workers on one job; a crash that resumes for ever.
- **Rule:**
  - **Jobs.** A lookup that needs a fetch, and a Scan, are `job` rows. Starting one inserts the row (`queued`) and returns, and the page polls `GET /jobs/<id>/progress`.
  - **One thing at a time, lookups first.** One worker thread does the work. Between any two units of a Scan's work (one Market with both its lists, one Wallet fetch, one price request) it runs any waiting lookup first, then continues the Scan. A unit is a whole Market, not one list page: a Market unit is up to 30 pages, about 6 seconds at 5 per second (Edvard, 2026-11-26, Story 4.3). A Wallet unit reads that Wallet's whole part, so behind a big Wallet a lookup can wait longer (Story 4.3 review). In the Hold-up phase a unit is one group member's after part read from the store; each group's pooled test is then one unit of pure computing (measured: 22 seconds for a pool of 99,300 bets), so behind a large live Scan's Comparison Group a lookup can wait about that long, and the progress stays at "Hold-up Test" meanwhile (Story 5.1 review).
  - **Claiming.** The worker claims a job with one atomic `UPDATE … SET status='running' WHERE id=? AND status='queued'` and checks that `rowcount == 1`.
  - **Phases.** A Scan job runs ranking, Skill Tests, Hold-up Test and Copy Test as phases. The progress JSON carries `phase`, and a Scan counts as finished only when every phase is done.
  - **A finished Scan without a Copy Test** (Edvard, 2026-11-28) can get one: a "Run Copy Test" button queues a job for that Scan that runs only the Copy phase, on the snapshots the Scan froze (AD-19). The app never starts it by itself. The button sits on the Scan's Copy Test tab only, and a press lands on the Scans page, where the progress is (Edvard, 2026-11-28, Story 6.4). Built in Stories 6.2 to 6.4.
  - **The Copy phase (Story 6.2).** It reads the frozen after part of every tested Wallet (one unit each, so a lookup can run between two; the progress bar does not count these and says "Copy Test" meanwhile), then makes the price requests the Copy Samples still need (one unit each, through `services/prices`; these are what the bar counts), then computes. For a new Scan its results are stored in the transaction that finishes the Scan, so a Scan that stops while fetching prices is not finished and resumes like any stop; stored prices are never asked for again (AD-4). An unexpected error in the Copy phase (a bug, not an outage) is the one error that does not fail a Scan's job: it is logged, the Scan finishes without a Copy Test, and a Copy Test job can add one later, because the Scan's Watchlist and Hold-up results are already worked out by then (Edvard, 2026-11-28, after the Story 6.2 review; an error in any earlier phase still fails the job). The same holds one step later (Story 6.3, found by a planted bug): if the store refuses the Copy Test when the Scan is finished, because a count breaks one of its rules (`CopyTestRefused`), the refused attempt is rolled back whole, the refusal is logged, and the Scan is finished without a Copy Test. Any other error there (a locked or full database, a refusal about another table) fails the job as before, so a sound Copy Test is never dropped (review, 2026-11-28). For a finished Scan the job has its own kind, `copy`: the Scan keeps its state and only gains the Copy rows, and a stopped `copy` job is followed by a new one that goes on from the stored prices. One Scan or Copy Test job is queued or running at a time.
  - **States.** `queued`, `running`, `done`, `interrupted` (app closed), `stopped` (Polymarket did not answer; Resume offered), `failed` (unexpected error, logged; no Resume). At startup, a job left `running` becomes `interrupted`.
  - **Lookup jobs (Story 2.5).** A lookup while the Wallet already has a `queued` or `running` job joins that job. A lookup that finds no Polymarket history (both positions lists empty) ends `done` with the result `no_history` and stores no snapshot; a lookup job opened again after `interrupted` is queued afresh.
  - **Where it starts.** The worker is a daemon thread started only by `liquidoracle run` (AD-23), never by the app factory.

### AD-6 — SQLite access rules [ADOPTED]

- **Binds:** all that store data
- **Prevents:** "database is locked" and SQLITE_BUSY between the worker and page reads; uncontrolled schema drift.
- **Rule:**
  - Plain `sqlite3`, no ORM. WAL mode, a busy timeout, one connection per thread.
  - Every write transaction starts with `BEGIN IMMEDIATE` and stays short.
  - The schema lives in one `schema.sql`, and its version is `PRAGMA user_version`. On a version mismatch the cache tables are rebuilt; Scans, Watchlists, results, scan jobs, every snapshot a Scan or result refers to (with its rows), and the Market records those snapshots and the Scan's Market set name, are migrated and kept, copied by the columns the old and new tables share (Story 4.3). Such snapshots are never pruned. Stored price windows and their points are kept whole (Story 6.1, AD-24), and so are a Scan's Copy rows (Story 6.2). Only snapshots the new schema refuses (a constraint fails) are dropped; any other failure while they are copied, a full disk for one, rolls the whole change back and leaves the file as it was (Story 6.1 review). A Scan whose snapshots are gone anyway shows "data rebuilt, cannot resume".
  - Only `data/store.py` runs SQL.

### AD-7 — "Resolved", and before or after the Cut-off Date, come from Gamma and the Wallet's own buys [ADOPTED]

- **Binds:** FR-3, FR-16, FR-17, FR-18
- **Prevents:** Positions on the wrong side because v2's `last_event_at` is the Wallet's last event (0 to 85 hours after resolution); fetch bounds that drop only late-redeemed winners; 50-50 Markets distorting results.
- **Rule:**
  - **Resolved.** A Market is resolved when Gamma says it is closed, its outcome prices are exactly {0, 1}, and it has a `closedTime`. Anything else is left out as "unclear resolution" (AD-11).
  - **The Cut-off Date** means 00:00 UTC on that date, converted in one place: `data/window.cutoff_at(date)`. `positions_near` takes the date, never a number (Story 4.1).
  - **Before part:** Positions whose Market resolved before the cut-off and whose Positions were all first entered before it. A Market Gamma closed before the cut-off but with a Position first entered on or after it is in neither part, so no bet made after the date reaches the before part (Edvard, 2026-11-25, Story 4.1; 3 such Markets each on 0x729806 and 0xd218e4 in the capture). Noted: the positions list's share count is today's, so shares bought after a Market resolved can only make a before-part Position a share-gap exclusion (AD-11), never add one or change its result. **After part:** Positions first entered on or after it, by the positions list's `first_entry_at`, in Markets resolved on or after it. `first_entry_at` decides because an activity read that starts at the cut-off cannot see older buys (found in the Sample Dataset capture, 2026-10-23: 165, 46 and 20 tokens of three capped Wallets looked new but were first bought before the date). It is the same second as the first buy fill in 6,786 of 6,967 after-part Positions of the capture; the other 181 were entered earlier by a split or conversion, which a buy-only rule would lose (Edvard, 2026-11-25, Story 4.1 review).
  - **The window's unit** is "Positions in resolved Markets", countable at fetch time. A fully sold Position is an exclusion inside the window (AD-11), not outside it.
  - **Fetching the before part.** Read the OPEN list in full. Read CLOSED newest-first by `TIMESTAMP` with no `end` bound, and stop when a page's oldest `last_event_at` is earlier than the 2,000th-latest resolution time collected.
  - **Fetching the after part** (Story 4.1):
    - The positions lists come first: OPEN in full, CLOSED newest-first by `TIMESTAMP` until a page's oldest `last_event_at` is before the cut-off. A Position first entered on or after the cut-off has `last_event_at` ≥ `first_entry_at` ≥ the cut-off, so none is missed.
    - A Market counts when it is resolved on or after the cut-off and none of its listed Positions held at the cut-off has a `first_entry_at` before it. A Market with one side bought before the cut-off and the other after is in neither part as a whole, so the window never splits a Market (AD-20) (Edvard, 2026-11-25; rejected: only the later Position in the after part). A CLOSED Position whose `last_event_at` is before the cut-off was fully closed by then: it does not make its Market mixed, so the part is the same whatever the page size (Edvard, 2026-11-25, Story 4.1 review; rejected: reading every Wallet's whole CLOSED history to find such Positions).
    - Markets are ranked by their earliest `first_entry_at`, then condition id, and taken whole up to 2,000 listed Positions. Their activity is then read oldest-first from the cut-off to the latest `closedTime` among them, so every fill of the window is read and the usual cap rule applies.
  - **Activity covers the whole window.** Once the window is chosen, its activity read runs from the earliest Gamma start date among its Markets to the latest `closedTime` among them (no fill can come after resolution), so every buy and sell of every Position in the window is read.
  - The per-Wallet activity read has one cap, the setting `ACTIVITY_ROW_CAP`, 150,000 rows `[ASSUMPTION]`: the same cap as the Sample Dataset capture, so live and offline Wallets are cut the same way (about 30 s at 5 requests per second; Edvard, 2026-11-20, Story 2.2). A read that ends early because pages kept timing out (AD-3) is treated the same as a cap. On a cap, exactly the Positions whose Market `closedTime` lies in or after the second of the last row read are left out (AD-11); that second counts too, because a cap can cut inside a second (review, Story 2.2).

### AD-8 — Big Wallets: a window of 2,000 Resolved Positions on each side, capped before exclusions [ADOPTED]

- **Binds:** FR-1, FR-11, FR-16, FR-17
- **Prevents:** Scan, lookup and Hold-up Test capping differently; counts with two denominators.
- **Rule:**
  - Before part = the latest 2,000 Resolved Positions before the cut-off, by resolution time. After part = the first 2,000 after it, by first-buy time. A lookup with no cut-off = the latest 2,000 overall. `[ASSUMPTION: 2,000]`
  - One client function implements this: `positions_near(wallet, cutoff, side, limit)`. It lives in `data/window.py` and runs on any client's three raw reads (positions list, activity rows, Markets), so the live client and `OfflineClient` take the same path (AD-13; Story 2.2).
  - The cap applies first, then exclusions (AD-11). A Market whose Positions straddle the 2,000th place is left out of the window whole, so the window never splits a Market (AD-20 couples its sides) and never exceeds 2,000 (Story 2.2).
  - When the cap applies, the Verdict card says the result rests on a window: "latest 2,000" for the before part and lookups, "first 2,000" for the after part. A `scan_whole` result (AD-22) says it rests on both windows, and that Positions bought before the cut-off and resolved after it are in neither: "Based on two windows around the Cut-off Date: up to the latest 2,000 bets resolved before it and up to the first 2,000 bought after it. Bets bought before the date and resolved after it are in neither." (Edvard, 2026-11-26, Story 4.5). Two exceptions (Edvard, 2026-11-26, Story 4.5 review): when the after part could not be read, "Based on the latest 2,000 bets resolved before the Cut-off Date; the bets bought after it could not be read."; when nothing was read, no window line.

### AD-9 — Scan candidates come only from complete Market reads, sorted by time [ADOPTED]

- **Binds:** FR-16, FR-17
- **Prevents:** survivor bias returning through a profit sort, a capped read or a partial read (time order follows outcome: a winner's last event is its redemption); a Wallet silently skipped.
- **Rule:**
  - For each Market in the Scan's set (AD-21), candidates are the union of `/v2/positions?condition=…` with `status=CLOSED` and with `status=OPEN`.
  - The client function for Market-anchored lists takes no sort argument and always sends `sort_by=TIMESTAMP&sort_direction=ASC`. A test fails if a Market-anchored request is built otherwise.
  - A Market read has a row cap, the setting `MARKET_ROW_CAP` = 15,000 rows per list `[ASSUMPTION]`, the Sample Dataset pick's limit (77 of 100 Markets used on 1 July 2025) (Edvard, 2026-11-25, Story 4.2). A read that is partial (timed out after AD-3's retries, or capped) contributes no candidates. It is stored and shown as "not used: partial", the Scan page says "N of 100 Markets used", and the Scan goes on.
  - A Wallet whose read gets `PolymarketBadRequest` or hits a cap is kept and flagged "not fully read". Its unread Positions are left out with a stored reason (AD-11). The flag travels with the Wallet everywhere it is counted: Scan ranking, Watchlist row, Passers, Hold-up groups, Copy Pool. Every group result shows how many of its Wallets are not fully read. In the Scan ranking it is ranked on the Real PnL of what was read ($0 when nothing was), the same rule as every Wallet, and counted in the Scan record (Edvard, 2026-11-25, Story 4.2).
  - A candidate that `/v2/positions?user=` refuses as a protocol contract address (400, "protocol contract address") is one of Polymarket's own contracts, not a trader. It is dropped from the candidates and counted in the Scan record, not flagged "not fully read" (found in the Sample Dataset pick, 2026-10-21; Edvard, 2026-10-23).
  - Only `PolymarketUnavailable` stops the job (`stopped`, resumable). A Wallet is never skipped silently.

### AD-10 — One source per number

- **Binds:** FR-3, FR-4, FR-11, FR-16, FR-18, FR-22
- **Prevents:** a number changing because two builders read it from different places; unredeemed losers getting 0 shares.
- **Rule:**

| Number | Only source |
| --- | --- |
| Which Positions exist, shares bought | positions lists (`/v2/positions`, CLOSED and OPEN) |
| Which side of the Cut-off Date an after-part Position is on, and the after part's order | positions lists' `first_entry_at` (AD-7; Story 4.1 review) |
| Entry Price | activity rows: the share-weighted average of the Position's BUY fills. Never the positions list's `avg_price`, which moves when the Wallet sells (0x736483: 986 of 1,388 sold Positions differ; all 1,459 without sells match). (Edvard, 2026-11-11, Story 1.2.) |
| Shares held at resolution | activity rows: Σ buys − Σ sells per token. REDEEM rows are never a share source |
| First-buy time, Own Fees, splits, merges, conversions, sells, buy-to-sell times (FR-22) | activity rows (`/v2/activity`, types TRADE, REDEEM, SPLIT, MERGE, CONVERSION, `start` sent explicitly, `limit` always sent; `is_combo` rows dropped) |
| Resolution, resolution time, fee schedule, outcomes, Market start date, event tags (`include_tag=true`) | Gamma Market data |
| Copy Test prices | price history (AD-24) |
| Exit PnL; Copy Test fills (each buy fill is copied at its own time + Copy Delay, and Follower PnL sums over fills) | activity rows |

### AD-11 — Exclusions are counted, stored with values, applied the same on both sides, and reported together

- **Binds:** FR-3, FR-11, FR-17
- **Prevents:** a Verdict quietly built on part of a Wallet; the Hold-up Test comparing different kinds of Positions before and after the cut-off; a wrong share count entering the Skill Test looking normal.
- **Rule:**
  - **One builder.** `core/positions` is the only code that builds Positions and applies exclusions. Lookup, Scan, Hold-up Test and Copy Test all call it. It returns the window size, the excluded count for each reason, and the tested count, and pages print only from that record.
  - **Reasons.** A Position is left out of the Skill Test, with one stored reason, when it is (when several apply, the first in this list is the one stored; Story 2.3):
    - unread, because the Wallet's read was capped or refused (AD-7, AD-9);
    - in a Market with unclear resolution (AD-7);
    - in a Market where the Wallet did a SPLIT, MERGE or CONVERSION. A CONVERSION row names its negative-risk event (Gamma `negRiskMarketID`), not a Market, so it marks every Market of that event; the window keeps these rows (Edvard, 2026-11-21, Story 2.4);
    - a token found only in activity rows;
    - one whose share gap between positions list and activity is above 1% `[ASSUMPTION]` (the gap's size is stored, so the line can move without refetching). The gap is |activity bought − listed bought| ÷ the larger of the two; a listed Position with no buy fill has a gap of 1 (Story 2.3);
    - fully sold before resolution (PRD FR-3);
    - one whose shares held are not explained: not within 0 < s ≤ shares bought, or the running balance of its fills goes below zero at any point (it sold shares before buying them; buys counted first within one second). (Edvard, 2026-11-21, Story 2.3: 4 real bets of 0xd3a6e5 would otherwise enter the test with a wrong share count.)
  - **Every listed Position is counted.** Each Position on the positions lists in a window Market comes out of the builder as tested, a Sliver or left out, also one with no fill (Story 2.3). Its shares bought for the s ≤ shares bought check stay the activity rows' sum, so both sides of that check come from one source; the share-gap reason keeps the two sources within 1%.
  - **Slivers are not exclusions.** A Position with less than 1% `[ASSUMPTION]` of its bought shares and fewer than 1 share held at resolution is a Sliver (PRD Glossary): `core/positions` returns it apart from the tested Positions, its money stays in Real PnL and every Simulation, and it is in neither the tested count nor any left-out count. Shares are compared after rounding to 6 decimals, Polymarket's share precision. (Edvard, 2026-11-11, Story 1.2.)
  - **Both sides.** The same rules apply before and after the cut-off.
  - **Thresholds.** The 30 minimum, Minimum After-bets, the Copy Pool and the 10% rule all use the tested count.
  - **The note.** When more than 10% `[ASSUMPTION]` of the Positions in the window are left out, for any of these reasons together, the Verdict says plainly that only part of the Wallet's activity was judged.

### AD-12 — Own Fees come from activity rows, checked against the Market's own schedule

- **Binds:** FR-4, FR-5
- **Prevents:** using v2's `entry_fees_usdc` (wrong in 3 of 7 checks); a wrong fee counted as real; a bad fee knocking a sound Position out of the Skill Test.
- **Rule:**
  - Own Fee per fill = cash paid − shares × price (v2 activity equals v1 trade rows on all 25 fee fills checked), read only in Markets with fees enabled.
  - Each fee is checked against that Market's Gamma `feeSchedule` (rate and exponent) with a rounding tolerance of $0.0001 `[ASSUMPTION]` (real taker fees miss by at most $0.00001). The expected fee is shares × rate × (p × (1 − p))^exponent; every real schedule seen has exponent 1. The fee passes when it matches the listed rate or any whole-percent rate from 1% to 10% `[ASSUMPTION]`, with the listed exponent. A maker fill's fee of 0 passes and counts as exactly 0. Anything else fails, including a negative fee and any non-zero fee in a Market with no schedule (Story 2.3).
  - Gamma shows only a Market's current schedule, and Polymarket changes rates. Story 2.3 kept the check strict (Edvard, 2026-11-21), so a fee paid before a rate change failed. Story 2.7 showed that all 9 failing fees in the reference Wallets fit the formula at 4%, 5% or 7% instead of the listed 1% or 3%, so the whole-percent rule above replaces the strict one (Edvard, 2026-11-23, Story 2.8).
  - A fee that fails the check is stored with its value as a data-quality note. Its Position stays in the Skill Test, the fee counts as 0 in Real PnL and in the Scan ranking, and the Verdict card shows how many fees were left out and their recorded total.
  - Fees shift Real PnL and every Simulation equally, so the p-value and Verdict do not depend on this (PRD FR-5).

### AD-13 — Modes are swaps, set once at startup [ADOPTED]

- **Binds:** FR-14, FR-15, FR-19, FR-23
- **Prevents:** scattered `if offline:` checks; Offline Mode calling Anthropic because a key is in `.env`; sample data and live data mixing.
- **Rule:**
  - One settings object is built at startup, then frozen. Priority: command-line flag, then `.env`, then the default.
  - Offline Mode (`--offline` or `OFFLINE=true`) gives services an `OfflineClient` serving the Sample Dataset, and `TemplateModel` plus stored labels whatever the key, with its own database file `instance/offline.db`. Live runs use `instance/live.db`.
  - Mock LLM Mode (no `ANTHROPIC_API_KEY`, or `--mock-llm`) gives `TemplateModel`.
  - Nothing else branches on a mode, and `core` receives no settings.
  - The page shows each mode: the Offline pill, the "Template text" tag on Explanations, and a tag on the Domain table naming the label source actually shown. The Hold-up Test page's offline info box (Story 5.2) is shown the same way, by the template from the value that shows the pill: it explains a result only the Sample Dataset gives, and no service reads the mode for it.

### AD-14 — The Sample Dataset is serialized client records, loaded through the normal pipeline [ADOPTED]

- **Binds:** FR-12, FR-13, FR-14
- **Prevents:** offline data taking a different code path from live data; the generator and the loader disagreeing; a repository that needs Git LFS.
- **Rule:**
  - The Sample Dataset is plain JSON files of `records` types, written by one serializer (`data/sample_json.py`, Story 1.3).
  - The Synthetic Wallet generator (FR-13) writes fills (activity rows) first and derives every other list from them with the same serializer. It uses its own fixed constant, not the `SEED` setting. Large synthetic groups (the 1,000 coin-flippers) are regenerated by `load-sample` into `instance/` (git-ignored), not committed; `make-synthetic` writes them to `instance/synthetic/coin-flippers/` (Story 1.3).
  - Every tested synthetic Position has its own Market. The Synthetic Wallets that FR-16 expects on the offline Watchlist, and the coin-flippers (so the offline Scan also shows Wallets passing by luck; Edvard, 2026-11-27, Story 4.6), also hold one small, fully sold Position in each of a fixed set of synthetic anchor Markets with high volume inside the default funnel window, so the normal funnel (AD-21) finds them while AD-11 keeps those Positions out of every Skill Test. No offline branch.
  - **The lucky-streak group (Story 5.1; Edvard, 2026-11-27).** 1,000 Wallets by the coin-flipper rules with their own draws, each with 100 more bets bought from the default Cut-off Date on at fair odds. They are for the FR-17 checks only: the tests build them from the generator, and nothing writes them to disk (Edvard, 2026-11-27, after the review: the files would be about 200 MB that nothing reads); `load-sample` does not load them and they hold no anchor Positions, so the offline app and its Scan never see them. The coin-flippers' files do not change.
  - `liquidoracle load-sample` always writes `instance/offline.db`, whatever the flags, and runs the normal fetch pipeline with `OfflineClient`. A round-trip test checks that generator → `OfflineClient` → pipeline → offline Scan gives the intended bets, Verdicts and FR-16 Watchlist.
  - Price history is stored as one short window per buy fill, [t − 2 min, t + 32 min], merged where they overlap. Fetching packs the windows of one token into requests of at most 14 days, storing only the points inside the short windows (measured: 1.06 requests per token, the same as the spike's per-outcome estimate; one request per window would be 3.9).
  - A test fails if the committed Sample Dataset exceeds 50 MB `[ASSUMPTION]` (25 MB until Story 2.6: the 10 real Wallets' needed rows come to about 35 MB, 6 MB compressed in git; Edvard, 2026-11-23). No Git LFS: GitHub needs it only above 100 MB per file.
  - The committed Sample Dataset is rebuilt by one script from the raw capture (kept outside the repository, `spike/FINDINGS.md`), never trimmed by hand, so the trim is repeatable and reviewable. (Edvard, 2026-10-23.)
  - **Real Wallets (Story 2.6).** `liquidoracle build-sample` checks the capture zip and its additions file (Gamma records and 0xd218e4's newest CLOSED pages, fetched once; Edvard, 2026-11-23) against their SHA-256 files, runs `positions_near` on each picked Wallet over the whole capture, and keeps only the rows that window read; each file stores where the capture's activity stopped (`activity_from`, `activity_until`), so `OfflineClient` answers past it as a cut-short read and the normal "not fully read" rule applies. The build reads every file back and refuses to finish unless the window is identical.
  - **Real Wallets in the offline Scan (Story 4.7; Edvard, 2026-11-27).** For 8 of the 10 real Wallets the build also runs the before and after windows around the default Cut-off Date, keeps what all three walks read, and replays all three. It writes `sample_data/real/funnel-markets.json` from the capture's own funnel list (Gamma volumes) and Market lists: each completely read funnel Market held by one of the 8, with their rows as Polymarket listed them, so `OfflineClient` serves them as holders beside the synthetic rows it derives. The build stops unless each such Market resolved before the Cut-off Date with a final price of 0 or 1 and the Wallet has no trade, split, merge or conversion in it from the earlier of its resolution and the Cut-off Date on (no leak, AD-21). 0xd218e4 and 0x63d43b, whose capture holds activity only from May 2025, keep only their lookup window and are not in the offline Scan.
  - **Real Wallets' price points (Story 6.5; Edvard, 2026-11-30).** For each real Wallet the app prices in the offline Scan (at least 10 tested after Positions), the build draws the Copy Sample of its after part with the default Seed and keeps, from the capture's own price file for that Wallet, the points inside the windows of the sample's buy fills (AD-24's window rule). The `data` layer may not import `core` (AD-1), so the shell hands the build the rule as a function built on the Copy phase's own helper: one rule, used by the Scan and by the build. A token gets points only when the capture asked for every wanted window, answered at one-minute grain, with no failed request. `dataset.json` records the Seed and counts each sampled token under one of five outcomes that add up to the sample: with prices; asked, with no point inside its windows; not in the capture's price file; asked for too short a window; coarse or failed. Two prices for one second, in one captured entry or between two Wallets' files, stop the build. The rule holds the Seed once: the build draws with it and records it. The build reads every wanted window back through `OfflineClient.price_history` and refuses to finish unless it gives the capture's points.
  - **`load-sample` drops stored price windows with route `sample`** (Story 6.5): a stored window is final for Polymarket's history (AD-4), but the Sample Dataset can gain points, and an empty `sample` window would otherwise never be asked again. Only `instance/offline.db` holds such windows.

### AD-15 — Randomness comes from an explicit Seed, independent of order [ADOPTED]

- **Binds:** FR-5, FR-7, FR-13, FR-18
- **Prevents:** results that cannot be repeated; one Wallet's draws depending on which Wallets came first or on database row order.
- **Rule:**
  - `core` sorts Positions by (`condition_id`, `token_id`) and Wallets by address before any draw.
  - Each random unit gets its own generator from `numpy.random.SeedSequence(SEED, spawn_key=core.rng.spawn_key(purpose, id))`. That one function maps a purpose to a fixed integer code and an id to `int.from_bytes(sha256(id)[:8])`; Python's `hash()` is never used. The random unit of a single-Wallet test is the Wallet; the unit of a group test (Hold-up, Random Group Check) is the test itself, so all its Wallets share the per-Market draws of AD-20. The Hold-up Test's purpose is `holdup` (code 2) and its id is the group's name (`passers` or `comparison`), so its result depends on the data and the Seed only, not on the `scan_id`; a group's Wallets are pooled in address order (Story 5.1). The Copy Sample's purpose is `copysample` (code 3) and its unit is the Wallet: the 100 Positions are drawn without replacement from the Wallet's tested after Positions sorted by (`condition_id`, `token_id`) (Story 6.2). The Random Group Check's purpose is `randomgroup` (code 4) and its id is the fixed text `copy`: the unit is the check itself, the Copy Pool is in address order, and group scores are compared as exact sums (`math.fsum`), so the same Wallets give the same score in any order (Story 6.3). The `random` module and numpy's global state are never used.
  - The Synthetic Wallet generator (`data/synthetic.py`) sits in `data`, which may not import numpy (AD-1). Its draws are uniform numbers from sha256 of (its fixed constant, Wallet, bet, purpose), standard library only, so the generated files never change with a numpy upgrade. It still never uses `random` or `hash()`. (Edvard, 2026-11-13, Story 1.3.)
  - An FR-7 test runs the same test in two subprocesses with different `PYTHONHASHSEED` values and requires identical results.
  - `SEED` is a setting with one fixed default integer `[ASSUMPTION]`. Every stored result stores its Seed, and every results page (Verdict, Scan, Hold-up Test, Copy Test) shows it.

### AD-16 — The language model sits behind one interface; labels are stored, never silently redone [ADOPTED]

- **Binds:** FR-15, FR-19, FR-20, FR-23, FR-24
- **Prevents:** reruns giving different labels (Haiku 5.5 rejects `temperature 0`); tag-rule labels and model labels mixing; a test that tunes itself to its labels.
- **Rule:**
  - **Interface.** `data/model.py` has one interface (classify a Market, write an Explanation), implemented by `AnthropicModel` and `TemplateModel`.
  - **Model.** The setting `LLM_MODEL`, default `claude-haiku-5-5`, pinned as written, with `effort` set to `low` and stored with the model ID.
  - **Labels.** Structured outputs limited to the fixed Domain list. Labels are compared case-insensitively and stored under the canonical name, keyed by (Market, source), where the source is a model ID or `tag-rules`. They are reused, and classifying again is an explicit action. `TemplateModel` labels from the event tags on the stored Market record, so it makes no request of its own (AI's proposal, Edvard confirmed, 2026-11-05).
  - **The gate.** The FR-19 hand labels are made blind (Edvard sees only the 50 questions: no tag-rule label, model label, category or tag field) and committed before either labeller runs on those 50, and never edited (Edvard, 2026-10-24). The 80% check applies to a real model: if it fails, the model setting is raised and the check re-run, and both results are logged. Tag rules are written from Edvard's committed Domain definitions and checked on other Markets than the 50 hand-labelled ones. No tag is read for the events behind those 50 until his definitions and labels are committed (Edvard, 2026-11-05).
  - **Failures** (PRD FR-19, 2026-11-18). A Market's Domain call is tried at most 3 times in all; an answer outside the Domain list is never stored and counts as a failure; a Wallet with any Market still unlabelled gets no Domain table, only the UX message. A failed Market is never put in *Other* by default.
  - **The FR-24 check** runs in `services` on every Explanation from either implementation, with the one banned-words list (EXPERIENCE.md *Voice and Tone*, banned plus "also avoided").

### AD-17 — Tests run network-blocked, and CI proves the README [ADOPTED]

- **Binds:** all; PRD s8 Runs on Windows, macOS and Linux, Runnable from the README
- **Prevents:** a test that quietly calls Polymarket; an offline claim proven only on one laptop; a README that drifted from reality.
- **Rule:**
  - `pyproject.toml` sets `addopts = "--disable-socket"`, so every test runs with sockets blocked. Tests that go online live in `tests/online/`, are marked, and never run in CI.
  - GitHub Actions runs `uv sync --locked` then `uv run pytest` on every push, on Windows, macOS and Linux × Python 3.12 and 3.14.
  - One more job runs the README's three commands as shell steps on a fresh checkout, then requests one Sample Wallet's Verdict page and checks its expected Verdict text.
  - One more job builds the container image from a fresh checkout with the README's two Docker commands, starts it, and checks the same Verdict text (Story 9.1; Edvard, 2026-11-28). The tests do not run in the container. After the review the job also plants a `.env`, a database and private notes in the checkout and checks that none is in the image, that the test-only packages are not, that the app is not root, that an offline Scan of more than 1,000 Wallets finishes there, that a flag after `run` and another port work, and that `docker stop` ends the app within 5 seconds. The job runs on two runners, `ubuntu-latest` (x86) and `ubuntu-24.04-arm` (ARM, what Docker builds for on a newer Mac; Edvard, 2026-11-28, after the review).
  - `.python-version` names the Python that `uv` installs.
  - Browser tests live in `tests/browser/` (Playwright for Python, a dev dependency). They start the app on 127.0.0.1 and drive the Chrome or Edge already installed; sockets there are allowed to 127.0.0.1 only, never to the network, and every request a page makes outside the app is blocked and fails the test. With `CI` set (GitHub sets `CI=true`) a browser that cannot start fails the run; on a computer without `CI` the tests skip and say which browsers were tried. (Edvard, 2026-11-24, Story 3.4: a green check on GitHub must mean the browser tests ran.)
  - Checks that repeat a whole test 1,000 times (FR-5 coin-flippers, FR-17 and FR-18 planted runs) are marked `slow`. They run in full once per push on Linux with Python 3.14; the other five jobs run the same checks with 100 repetitions. Only the number of repetitions drops: each test still uses 10,000 Simulations, and the determinism checks run unchanged on every job (same Seed gives identical results; two `PYTHONHASHSEED` subprocess runs agree; and a stored golden result, the exact count of Simulations at or above the Real PnL for fixed Wallets and a fixed Seed, is reproduced on every system). Why: float ordering is exactly what differs between systems (the tie bug), so every system must prove it matches. (Edvard, 2026-10-24.)

### AD-18 — Pages are server-rendered; JavaScript only enhances [ADOPTED]

- **Binds:** FR-8, FR-9, FR-16; UX accessibility rules
- **Prevents:** a page that is blank without JavaScript; a build step; headlines that change per machine or go blank.
- **Rule:**
  - Flask renders every page with Jinja2, and the luck chart is server-rendered SVG. Every page is complete without JavaScript.
  - Plain JavaScript files in `web/static/js/` only enhance: `theme.js`, `chart.js` (build-up, explore, marker), `copy-address.js`, `progress.js` (job and lookup progress, tab title, favicon ring). No Node, no bundler. The README lists each file and what it does.
  - The serif is IBM Plex Serif, served unchanged: static WOFF2 at 600 and 700, with the OFL licence file beside them. It is served locally with `font-display: swap` and followed by the system serif stack from DESIGN.md.

### AD-19 — Wallet data is fetched as complete snapshots, and a Scan freezes its snapshots

- **Binds:** FR-2, FR-16, FR-17, FR-18
- **Prevents:** a half-finished fetch passing as fresh; a web lookup and the worker writing the same Wallet twice (identical rows are separate fills and can never be de-duplicated); Hold-up and Copy Test of one Scan resting on different data.
- **Rule:**
  - Each Wallet fetch writes a snapshot with a `fetch_id` that becomes visible in one final step, and readers see only complete snapshots.
  - A per-Wallet lock, shared by web threads and the worker, allows one fetch of a Wallet at a time.
  - A Scan stores the `fetch_id` it used for each Wallet and an as-of time (when the Scan was created). A snapshot is keyed by Wallet, window limit, Cut-off Date and side; finishing one deletes only older snapshots with the same key that no Scan refers to (Story 4.3). Resume, Hold-up Test and Copy Test read only those snapshots and ignore anything resolved after the as-of time.

### AD-20 — Correlated bets share their random draw; what cannot be detected is measured and shown

- **Binds:** FR-5, FR-17, FR-18, FR-20
- **Prevents:** fake significance: Passers who bet in the same Markets counted as independent bets (7 Wallets × 40 shared Markets treated as 280 coin flips), a Wallet's two sides of one Market treated as independent, correlated ladder Markets counted as separate evidence, and the Copy Test passing by luck in shared Markets (about 27% instead of 5%).
- **Rule:**
  - **One draw per Market.** In each Simulation, `core/skilltest` draws one uniform U per Market, shared by every Position in that Market across all Wallets in the test. A Position on one outcome wins when U < p of that outcome, and the other side wins when U > 1 − p. Each Position keeps a win chance equal to its Entry Price, so the FR-5 checks are unchanged. The two sides cannot both win when their prices sum to at most 1; above that, the coupling is as tight as the prices allow. The side whose `token_id` comes first as text (not as a number) among the test's Positions in that Market is the one that wins on U < p, so the rule is the same for every Wallet in a group test. A Market with more than two outcomes in one test is refused. (Story 1.4, 2026-11-18.)
  - **One draw per detectable event.** A negative-risk event (one winner) shares one U, split into disjoint intervals by price. A ladder (same underlying, same resolution date, different thresholds) would share one U with nested intervals ordered by price (slipped, see below). Each Market still keeps its own win chance.
    - Negative-risk (Story 2.4): a Market is coupled when Gamma says `negRisk` with outcomes Yes/No; its event is `negRiskMarketID`. Its Yes token wins on low draws. Its win region has length max(p of its Yes Positions, 1 − p of its No Positions) over the test's Positions; the event's regions are laid end to end in `condition_id` order from 0, wrapping past 1, and each Market draws V = (U − start) mod 1. So the regions are disjoint while their lengths sum to at most 1, and every Position keeps its win chance. A Wallet with no coupled Market draws exactly as before.
    - Ladders slipped (Edvard, 2026-11-21): Gamma's `groupItemThreshold` is a display order, not a threshold, so detection would mean parsing question text. Ladders are counted in the measured share below.
  - **The rest is measured.** Every result stores the share of tested Positions whose Gamma event (`events[0].id`) holds another tested Position that is not coupled above, and the Verdict card shows an honesty note above 20% `[ASSUMPTION]`. A planted ladder Wallet has a test once ladders are built.
  - **The Copy Test.** The Copy Test page shows how many of the Passers' Copy Sample Markets are shared by two or more Passers. A planted gate test runs 1,000 Scans in which 10 coin-flipper Passers hold the same side of the same 40 Markets: the Copy p-value may be below 0.05 in at most 7%. If the gate fails, the Random Group Check needs a Market-level null, which is a PRD change. Until that change is made (Edvard, 2026-11-28, Story 6.3): the check is still computed and stored, no Copy Verdict is shown (one switch in `core/copytest`), the README says why, and the gate's test asserts the failure with the measured share and fails if the switch is on while the gate still fails. Measured 2026-11-28 with the app's own code: below 0.05 in 301 of 1,000 planted Scans (30.1%; 25 of the first 100), against 53 of 1,000 (5.3%) when the Passers are picked at random. The gate fails, so the switch (`COPY_VERDICT_SHOWN`) is off; *Not enough data* is still said. The Copy Test page (Story 6.4) shows neither a Copy Verdict other than *Not enough data* nor the Copy p-value in any wording (Edvard, 2026-11-28), and a test of the page fails if the switch is on, so turning it on means planning the page again.

### AD-21 — The Scan funnel is fixed and shown on the Scan page

- **Binds:** FR-16
- **Prevents:** two stories picking different Markets or ranking on different numbers; a Scan that takes days; a population the user cannot see.
- **Rule:**
  1. **Market set.** Markets resolved in the 90 days before the cut-off, the top 100 by volume `[ASSUMPTION: 90, 100]`, chosen without looking at outcomes and stored with the Scan.
  2. **Candidates** from those Markets (AD-9).
  3. **Shortlist.** 3 × N candidates `[ASSUMPTION]` by a cheap pre-filter on their Market-anchored rows: Σ CLOSED `realized_pnl` + Σ OPEN (resolved value − cost), so unredeemed losers count. The Scan page says the shortlist number is approximate.
  4. **Ranking.** A full fetch of the shortlist, ranked by Real PnL from the AD-10 sources, keeps the top N (default 200).

  The Scan page states the population tested ("Markets resolved in the 90 days before the Cut-off Date, top 100 by volume"), "N of 100 Markets used", the shortlist size, and the Wallets not fully read (AD-9), as the line "Shortlist of about 600 by a quick profit estimate · 4 Wallets not fully read" (Edvard, 2026-11-26, Story 4.5).

### AD-22 — Every result records the Position set it was computed on

- **Binds:** FR-1, FR-8, FR-16, FR-17, FR-20
- **Prevents:** a Watchlist row saying *Skilled* while its Verdict page says *No evidence of skill*; one result shown under another's label.
- **Rule:**
  - Every stored result carries a scope: `lookup` (latest 2,000), `scan_whole` (both fetched windows: the Watchlist, PRD Glossary), `scan_before` (the Passers) or `holdup_after`. A Domain result's scope is its base set plus the Domain, e.g. `scan_whole/domain:crypto`, and its key includes the label source. Every result also carries `scan_id`, cut-off, Seed and `fetch_id`.
  - A Hold-up result is one `group_result` row per Scan and group (Passers, Comparison Group), scope `holdup_after`, with `scan_id`, cut-off and Seed and the group's counts (Wallets, dropped, not fully read, Resolved Positions). It rests on the after snapshots frozen to the Scan's Wallets (AD-19), so it names no single `fetch_id`. The rows are written in the transaction that moves the Scan to `done`, exactly the two groups once each, and they are kept through a schema change with the Scan (AD-6); they are read back Passers first. The dropped-share flag is worked out from the two rows, never stored. An error in the Hold-up phase fails the Scan's job like any other unexpected error (AD-5), so that Scan is not finished and its Watchlist is not shown; the phase runs the same engine and checks that each Wallet's own tests already passed. (Story 5.1.)
  - A Copy result is one `copy_sample` row per Scan and priced Wallet (after Positions, sampled Positions, cut-off, Seed, the "not fully read" flag) and one `copy_result` row per Copy Delay (Positions priced and left out, Follower PnL, money spent, the Wallet's own Real PnL on the Positions priced at that delay). They rest on the after snapshot frozen to the Wallet (AD-19) and on stored prices (AD-24). `scan.copied_at` says the Scan has a Copy Test, also when no Wallet was priced. (Story 6.2.)
  - The Random Group Check is one `copy_check` row per Scan that has a Copy Test, written in the same transaction as the Copy rows: the Copy Pool's size, the Passers in it, their score, the groups drawn and how many scored at or above them, the Copy p-value (none for *Not enough data*), how many of the Passers' Copy Sample Markets two or more Passers share and how many Markets those samples hold, and the Pool Wallets not fully read, with the cut-off and the Seed. The Copy Verdict is not stored: it follows from the p-value by one rule in `core/copytest`. A Scan has a Copy Test only with this row: at the change to schema version 10, a Scan whose Copy rows have no check (copied by Story 6.2's code) loses them and its `copied_at`, and the change logs how many Scans that was. Nothing works them out again by itself: a Copy Test job does, from the stored prices. The store refuses a Copy Test it will not take with one error of its own (`CopyTestRefused`: a Wallet or a delay twice, a Pool larger than its Copy rows, a rule of the three Copy tables), and stores nothing of it. (Story 6.3.)
  - Pages read results by the full key, and every results page names the set it shows. A Verdict page opened from a Scan shows that Scan's result for that scope.

### AD-23 — Serving rules

- **Binds:** PRD s8 Runs locally; SM-2
- **Prevents:** the examiner hitting macOS AirPlay on port 5000; the Werkzeug debugger exposed; a second loader of `.env`.
- **Rule:** `liquidoracle run` binds to 127.0.0.1 only, on the setting `PORT` (default 8044 `[ASSUMPTION]`, not 5000), with debug and the reloader off and `load_dotenv=False`. It is the only place the worker starts (AD-5).
- **In the container (Story 9.1; Edvard, 2026-11-28):** the app's own rule is unchanged: it binds 127.0.0.1 inside the container, which a port published by Docker cannot reach, so a forwarder (socat) in the container listens on port 8080 and passes each connection to 127.0.0.1:8044. **The limit (review, 2026-11-28, measured):** the forwarder listens on every address of the container, so there the rule is kept by how the port is published, not by the app. With the README's command only the reader's own computer reaches it, and also other containers on the same Docker network: one of those got the start page, and started a Scan with a forged `Host` header and no `Origin`. Published without `127.0.0.1:` the app is open to the network. It cannot listen on 8044 itself: the app's start check would find it there and refuse to start. The README's run command publishes the port on the reader's own computer only (`-p 127.0.0.1:8044:8080`). The default command is `liquidoracle run --offline`; the image is built from an allowlist (`.dockerignore`), so `.env` and `instance/` never enter it, and the app runs as a user that is not root. Rejected: a `--host` flag: it changes `src/` three days before the code freeze. (The first reason given, that it would let the app listen on the network when asked, holds for the forwarder too, see the limit above.)

### AD-24 — Price history sits behind one client function and is captured early

- **Binds:** FR-12, FR-18
- **Prevents:** the Copy Test breaking when the old route goes away. `/v2/prices-history` replaced the CLOB route on 2026-09-04 and keeps 1-minute data for at least 7 days only. The CLOB route still answers, with no end date announced, and v1 got three days' notice.
- **Rule:**
  - One client function returns price points for a token and window, from the CLOB route while it answers with 1-minute data, else from `/v2/prices-history` with `bucket_seconds=60` sent explicitly. It never silently substitutes a coarser grain.
    - "Answers with 1-minute data" is the daily route check's rule, held in one place in the client: the check's own request (its token and hour) must give at least 40 points with a median gap of at most 90 seconds. The client sends that request before using the CLOB route and again after an hour or 200 price requests, whichever comes first; any other class sends it to the replacement route. Leaving the CLOB route always rests on that rule: an answer of two or more points with a median gap above 90 seconds, or a 404 or 410, only makes the client send the check's request again (unless it was sent in the last minute); a thin answer is used, and a 404 is a refusal of that request, when the check still passes. A test runs the workflow's inline script and the client's rule on the same answers and requires the same class (Story 6.1).
    - The replacement route, measured 2026-11-28: `data-api.polymarket.com/v2/prices-history` with `token_id`, `start`, `end`, `bucket_seconds`; cursor pages like the other v2 lists; each row has `timestamp`, `price` and `resolution_seconds`, and rows above 60 are dropped. It gave an empty list for July 2025.
    - The URL guard allows the CLOB host for the path `/prices-history` only (AD-2).
    - Only a definitive answer is stored: an outage, an answer the client cannot read (also to the check's request) or a block (401, 403, 407, 451) stores nothing and stops the job (AD-3, AD-5); a request refused for itself is stored as a window with no points. Each asked window is its own row and names its route (`clob`, `v2`, `sample`, `refused`).
  - One pure rule `price_at(points, t)` gives the last point at or before t, at most 2 minutes old, live and offline.
  - Fetched windows never expire (AD-4), are keyed by token, not by Scan or Wallet, and are kept at every schema change (AD-6). The Sample Dataset's windows are fetched as early as possible.
  - Online, a buy with no 1-minute price is left out of that Copy Delay and counted (FR-18).
  - **Daily route check** (Edvard, 2026-10-24): a scheduled GitHub Actions workflow makes one plain GET a day to the old route, with no keys, for a fixed resolved token and window, and classifies the answer (one-minute points, coarser points, no points, or an error after retries). It alerts only when the classification changes from the last run. If the course organisation blocks Actions, a local scheduled task runs the same check, and how this was found out is logged.
  - **Insurance pool** (Edvard, 2026-10-24): 50 Wallets for the default Cut-off Date, picked by a rule committed before the run (`spike/INSURANCE-RULE.md`), with every buy fill's price window in their first 2,000 after-part Positions, captured while the old route answers and kept outside the repository. If the old route is gone when the real-data Copy Test runs, the Copy Test runs on this frozen pool as a reduced test, with its limits stated (PRD FR-18).
- **Status (2026-12-12): the CLOB route is retired.** The daily check reported a changed answer on 10 December 2026, and on 12 December the route answered HTTP 410, "CLOB price history has been retired". Asked that day for the check's hour on 1 July 2025, the client did what the rule above says: it left the old route and asked `/v2/prices-history`, which gave no points. So a new live Scan with a Cut-off Date that far back gets no Copy Test prices; the prices of the run of 30 November are kept in the author's database, and the Sample Dataset's are committed. The insurance pool was captured, but no code reads it (PRD FR-18c). Nothing in the code is changed: it has been frozen since 1 December.

### AD-25 — Number phrases have one home

- **Binds:** FR-8, FR-9, FR-10, FR-16, FR-18, FR-24, UX-DR14
- **Prevents:** the template and the FR-24 check phrasing the same p-value differently, so correct Explanations get replaced.
- **Rule:**
  - Every user-facing number phrase ("about 1 time in 300", "fewer than 1 time in 10,000", the Copy Test phrase, Minimum Luck Passes, the *Not enough data* sentence, money in whole dollars with "−") comes from one pure module, `core/phrases.py`, used by templates, the FR-24 check and the tests.
  - Domain Verdict phrases use the Bonferroni-adjusted p-value (FR-20).
  - `core` returns the chart bins and the exact count for the marker sentence, and a result stores them outright.
  - The bins are 40 equal bars on a round dollar axis centred on $0, wide enough for the Real PnL and the middle 99.8% of the Simulations, plus two end bars that hold everything beyond the axis. They count the Simulation totals with Own Fees taken off (Conventions › Money). (Edvard, 2026-11-18, Story 1.4.)

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Domain names in code | The PRD Glossary terms: `Wallet`, `Market`, `Position`, `ResolvedPosition`, `SkillResult`, `Scan`, `Watchlist`, `CopySample`. Python `snake_case` for modules and functions. |
| Identifiers | Wallet = proxy-wallet address, lower-case `0x…` (FR-1). Market = `condition_id` hex string. Outcome = `token_id` string. |
| Time | UTC epoch seconds (`int`) everywhere inside the app. Gamma's ISO strings are converted in `data/`. The Cut-off Date is 00:00 UTC (AD-7). Dates are formatted only for display. |
| Money | USD as `float`. Rounded only for display, and shown in whole dollars by `core/phrases` (`$12,340`, `−$1,240`; UX-DR14; Edvard, 2026-11-18, Story 1.5). Tests compare to the cent (absolute tolerance 0.005). **Exception, the Skill Test's comparison:** each Position's win and loss amounts are rounded to whole cents once, and the real result and every Simulation sum those integers, so a Simulation equal to the real result counts as a tie exactly. Float sums in different orders differ by tiny amounts and miss ties (found 2026-10-21: p ≈ 0.74 came out as 0.0002). A test: a Wallet whose bets all won at prices near 1 gets a p-value close to the product of its prices. (Edvard, 2026-10-23.) **Two sums (Edvard, 2026-11-05):** these integers are used only for that count. The Real PnL that is stored and checked to the cent (FR-4), and shown from it in whole dollars, is the exact sum Σ s·(o − p) − Own Fees, because rounded amounts add up to an error (roughly 13 cents on 2,000 bets). Own Fees stay out of the integer comparison: they lower both sides equally, so they cannot change the p-value (FR-5). The chart's bins use the same Simulation totals with Own Fees taken off (PRD Glossary, Simulation). |
| Errors | `data/` raises typed errors (`PolymarketUnavailable`, `PolymarketBadRequest`, `NotAvailableOffline`, `ModelUnavailable`). `services/` turns them into the messages in EXPERIENCE.md. Pages never show a raw exception. |
| Job progress | `GET /jobs/<id>/progress` returns JSON `{status, phase, done, total, message}`. It is the only contract between the worker, the pages and `progress.js`. |
| Settings | Read once into a frozen settings object and passed down, never read from the environment deep in the code. `.env.example` lists every key. |
| Logging | Standard `logging` to the console. Never log the API key. |
| Requirement tracing | Each test names its FR or AD in its docstring or marker. |
| Banned and avoided words | One list in `services`: PRD s8's banned words plus EXPERIENCE.md's avoided words, with the allowed exceptions written next to them. Used by the FR-24 check and by a test over every template and fixed text. |

## Stack

| Name | Version |
| --- | --- |
| Python | >= 3.12 (CI: 3.12 and 3.14; `.python-version` committed) |
| uv (install and run, `uv.lock` committed) | 0.13.4 |
| Flask (with Jinja2) | 3.1.3 |
| requests | 2.34.2 |
| numpy | 2.5.4 |
| anthropic (Python SDK) | 1.17.0 (stage 3, parked: not installed, see the note under the table) |
| python-dotenv | 1.2.4 |
| SQLite | Python standard library `sqlite3` |
| pytest | 9.1.1 |
| pytest-socket | 0.8.1 |
| Playwright for Python (dev only, browser tests) | 1.64.1 |
| GitHub Actions: setup-uv, checkout | v10.3.0, v7.0.1 |
| Container (optional, Story 9.1) | base image `python:3.14.10-slim-trixie` (the one tested; a plain `3.14-slim` would move by itself), uv 0.13.4, socat from Debian 13 |
| Language model | `claude-haiku-5-5` |
| IBM Plex Serif (static WOFF2) | @ibm/plex-serif 2.0.0 |
| Polymarket APIs | Data API v2, Gamma, CLOB `/prices-history` and `/v2/prices-history` |

**Note (Edvard, 2026-11-30):** stage 3 is parked and not built (PRD s6.1), so nothing imports the `anthropic` package and `data/model.py` does not exist. The package was removed from `pyproject.toml` and `uv.lock` at the code freeze. Its row stays in the table as the version to install if stage 3 is picked up; the rule that only `data/model.py` may import it (AD-2) and its test stay as they are.

## Structural Seed

```text
G44-tokle/
  src/liquidoracle/
    __main__.py        # flags, settings, commands: run, load-sample, make-synthetic
    settings.py        # frozen settings (AD-13)
    records.py         # shared record types (AD-1)
    web/               # Flask app factory, routes, templates/, static/{css,js,fonts}/
    services/          # lookup, scan (with the Hold-up and Copy phases), holdup (its page, Story 5.2), prices, copytest (its page, Story 6.4), jobs (worker), explanation check (stage 3, parked: not written)
    core/              # positions, skilltest, holdup, copytest, flags (stage 3, parked: not written), phrases (pure)
    data/              # polymarket.py, offline.py, store.py, schema.sql, model.py (stage 3, parked: not written), synthetic.py, sample_json.py
  sample_data/         # Sample Dataset JSON + FR-19 hand labels (AD-14, AD-16)
  tests/               # unit, architecture rules; tests/online/ never runs in CI
  spike/               # data spike and architecture probes (historical, not imported)
  .github/workflows/   # CI (AD-17)
  pyproject.toml  uv.lock  .python-version  .env.example  README.md
  Dockerfile  .dockerignore   # the container way to start (AD-17, AD-23; Story 9.1)
```

```mermaid
flowchart LR
  B[Browser on the same laptop] -->|"http://127.0.0.1:8044"| F[Flask app]
  F --> W[Worker thread]
  F --> S[(instance/live.db or instance/offline.db, git-ignored)]
  W --> S
  W -->|"live mode only"| P[Polymarket public APIs]
  W -->|"live mode, key set"| A["Anthropic API (stage 3, parked: not built)"]
```

Deployment: local only, one user, nothing hosted (PRD s8). Secrets: `ANTHROPIC_API_KEY` in `.env`, never committed. The key belongs to stage 3 (parked): the setting is read and nothing uses it, so the app needs no key today.

The container way to start (Story 9.1) puts one hop in front of the same picture: the browser opens `http://127.0.0.1:8044`, Docker passes that to port 8080 of the container, and the forwarder there passes it to the Flask app on 127.0.0.1:8044 (AD-23). The databases are in `/app/instance` inside the container, or in a Docker volume when the reader asks for one. The image holds no `.env`; a reader who needs one mounts their own file at `/app/.env`.

```mermaid
erDiagram
  WALLET ||--o{ FETCH_SNAPSHOT : "fetched as"
  FETCH_SNAPSHOT ||--o{ POSITION : contains
  FETCH_SNAPSHOT ||--o{ ACTIVITY_ROW : contains
  MARKET ||--o{ POSITION : "is bet in"
  MARKET ||--o{ PRICE_WINDOW : "priced by"
  MARKET ||--o{ DOMAIN_LABEL : "labelled as"
  POSITION ||--o{ DATA_QUALITY_NOTE : "may carry"
  SCAN ||--o{ SCAN_MARKET : "reads"
  SCAN ||--o{ SCAN_WALLET : ranks
  SCAN_WALLET }o--|| FETCH_SNAPSHOT : "frozen to"
  SCAN ||--o{ JOB : "runs as"
  SCAN ||--o{ GROUP_RESULT : "Hold-up and Copy Test"
  SCAN_WALLET ||--o{ COPY_SAMPLE : priced
  WALLET ||--o{ SKILL_RESULT : "tested in"
  SKILL_RESULT ||--o| EXPLANATION : "explained by"
```

## Capability → Architecture Map

| Capability | Lives in | Governed by |
| --- | --- | --- |
| FR-1, FR-2 lookup and cache | `web`, `services/lookup`, `services/jobs`, `data/polymarket`, `data/store` | AD-2, AD-3, AD-4, AD-5, AD-8, AD-19 |
| FR-3 build Positions | `core/positions` | AD-7, AD-10, AD-11 |
| FR-4 to FR-7 Skill Test | `core/skilltest` | AD-1, AD-12, AD-15, AD-20 |
| FR-8 to FR-11 Verdict page | `web` templates, `core/phrases`, `services/lookup` | AD-8, AD-11, AD-18, AD-22, AD-25 |
| FR-12 to FR-14 Sample Dataset, Synthetic Wallets, Offline Mode | `sample_data/`, `data/offline`, `data/synthetic`, `__main__` | AD-13, AD-14, AD-15, AD-24 |
| FR-16 Scan and Watchlist | `services/scan`, `services/jobs`, `web` | AD-5, AD-9, AD-19, AD-21, AD-22 |
| FR-17 Hold-up Test | `core/holdup`, `services/scan` (the phase of the Scan job: it shares that module's frozen-part helpers, and a separate module would import in a circle; Story 5.1), `services/holdup` (the page, Story 5.2) | AD-7, AD-8, AD-11, AD-20, AD-22 |
| FR-18 Copy Test | `core/copytest`, `services/copytest` | AD-10, AD-15, AD-19, AD-24 |
| FR-15, FR-19 Domains and Mock LLM Mode | `data/model`, `services` | AD-13, AD-16 |
| FR-20, FR-21 Domain Verdicts and table | `core/skilltest`, `web` templates | AD-20, AD-22 |
| FR-22 Flag | `core/flags` | AD-10 |
| FR-23, FR-24 Explanation | `data/model`, `services`, `core/phrases` | AD-13, AD-16, AD-25 |
| PRD s8 cross-cutting | CI, README, settings, `data/store` | AD-1, AD-3, AD-6, AD-17, AD-18, AD-23; Banned words convention |

## Deferred

The notes in bold were added on 2026-12-12, in the last tidy-up, where the logs or the code show what became of a row. Rows without one stand as written.

| Deferred | Why it can wait |
| --- | --- |
| Rebuilding the true entry price of split, merge and conversion Positions | Needs every trade row; left out and counted instead (AD-11). |
| Table columns in `schema.sql` | The first story that stores each entity defines them, within AD-6, AD-10 and AD-19. **Done** story by story; the schema is at version 10 since Story 6.3. |
| Ladder detection (AD-20) | Slipped in Story 2.4: needs question-text parsing; ladders are counted in the measured share instead. |
| Whether the v2 activity cursor has a depth cap | Untested; `ACTIVITY_ROW_CAP` and AD-11 cover a capped read. |
| A Market-anchored read with `sort_by=TIMESTAMP` | The probes used the default sort; the first data story checks one. **Settled:** the app reads a Market's lists with `sort_by=TIMESTAMP`, oldest first (AD-9). |
| `/v2/resolutions` as a fallback for Gamma resolution times | Not yet compared with Gamma; only needed if Gamma fails. **Not built:** nothing in the app calls it. |
| Size gaps on v2 | Re-measured while building the Sample Dataset (AD-11). **As built:** each real Wallet's count of Positions left out for a share gap is in `docs/real-wallets.md` (Story 2.6). |
| Tag rules and templates for Mock LLM Mode | Story-level content within AD-16. **Stage 3, parked:** not written. |
| Hosting, accounts, login | Out of scope (PRD s5, s8). |
