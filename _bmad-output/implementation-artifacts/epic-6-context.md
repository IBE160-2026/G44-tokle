# Epic 6 Context: Could a late follower have profited? Copy Test

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

For each Before-Cut-off Passer of a finished Scan, show what a follower copying its buys 1, 5 or 30 minutes late would have made after fees (Follower PnL and Follower Return), and check the Passers as a group against random groups from the same Scan (the Random Group Check), on Polymarket's recorded one-minute prices. The epic closes stage 2 and ends with a Copy Test run on real data, reported whichever way it comes out. It is beyond the stage 2 minimum: if it is not reached before the code freeze on 1 December 2026, the README says so. The real-data run adds no code and may happen after the freeze. Paper only: the app never trades.

## Stories

- Story 6.1: Price history
- Story 6.2: Follower PnL
- Story 6.3: The Random Group Check
- Story 6.4: The Copy Test page
- Story 6.5: Copy windows in the Sample Dataset
- Story 6.6: Real data, reported either way

## Requirements & Constraints

- Copy Delays are 1, 5 and 30 minutes. Only the Main Copy Delay, 5 minutes, gives a Copy Verdict; 1 and 30 are extra information.
- Every buy fill of a Position is copied at its own time plus the delay. The follower's price is the recorded price at that time plus the Spread Allowance of half a cent, capped at 1. Follower Fee = s · rate · (p · (1 − p))^exponent at the price the follower pays, with the rate and exponent the Market lists today, 0 where none. Follower PnL = Σ (s · (o − p_delay) − Follower Fee), where s is the fill's share of the shares held at resolution (a sell is spread over the buy fills in proportion to their size). Follower Return = Follower PnL ÷ Σ (s · p_delay + Follower Fee); there is none when nothing was priced.
- A Position is priced at a Copy Delay only when every one of its buy fills has a price there; otherwise the whole Position is left out of that delay and counted.
- Copy Sample: all of a Wallet's Resolved after-part Positions if at most 100, else 100 drawn with the Seed by one rule for every Wallet; the page says "priced N of M", where N is the sampled Positions that got a price at 5 minutes and M the Wallet's after Positions.
- Priced are every Before-Cut-off Passer and every other top-N Wallet with at least 10 tested after Positions; the others get no price requests and no Copy rows.
- Copy Pool: every Scan Wallet with at least 10 Copy Sample Positions priced at 5 minutes, Passers included.
- Random Group Check: the Passers' average Follower Return (each Wallet equal) against 10,000 random groups of the same size from the Pool, no Wallet twice in a group. Copy p-value = (1 + groups scoring ≥ the Passers) / 10,001. *Beat random picks* below 0.05, else *No better than random picks*; *Not enough data* when no Passer is in the Pool or fewer than 1,000 different groups exist.
- The page also shows how many of the Passers' Copy Sample Markets are shared by two or more Passers, and how many Pool Wallets are not fully read.
- Prices are never silently coarser than one minute. A buy with no one-minute price is left out of that delay and counted on the page. Fetched price history is kept for good.
- Checks that are never cut: the speed trader has Follower PnL ≤ 0 at 5 minutes, the forecaster > 0 at 30; a three-Position reference calculation made by a fresh helper from the plan alone, committed before its test; planted Scans for the Random Group Check, including the shared-Markets gate (at most 7% false passes, or no Copy Verdict is shown and the method goes back to the plan).
- If the shared-Markets gate fails, the check is still built and stored, no Copy Verdict is shown, and the README says why; the failure is a test in the repository (Edvard, 2026-11-28; rejected: redesigning the check before the code freeze).
- **The gate fails** (measured 2026-11-28: 301 of 1,000 planted Scans, against 53 of 1,000 with Passers picked at random). So no Copy Verdict is shown except *Not enough data*; one switch in the core says so, and the page story must plan the top of the page from that.
- The same data and Seed give identical results. At most 5 requests per second to Polymarket, through the one shared limiter. Tests run with sockets blocked.
- The committed Sample Dataset stays under 50 MB as the test counts it, 50,000,000 bytes (42.8 MB before this epic, 45.1 MB with Story 6.5's prices) and is rebuilt by script from the raw capture, never by hand.
- Committed prices for real Wallets (Edvard, 2026-11-30): only for the 4 the app prices in the offline Scan (at least 10 tested later bets: 0x0f4b0a, 0x29306d, 0x736483, 0xd3a6e5), the points inside their Copy Samples' windows at the default Seed, taken from the capture's own price files. Seven sampled bets have no captured price (the capture did not have their Markets as resolved) and are left out and counted; an eighth has prices with a hole and is left out at 1 and 5 minutes. The coin-flippers get no later bets or price paths and the steady sharp no price path, so offline the Random Group Check stays *Not enough data*.
- If the old price route is gone when the real-data run is made, the Copy Test runs on the frozen 50-Wallet insurance pool, with its limits stated. (Not needed: the run was made on 30 November 2026 on the old route. No code in the app reads the insurance pool.)
- The real-data run (Story 6.6, 30 November 2026): the Copy Test of the live 200-Wallet Scan of Story 5.3, with the reporting rule fixed and pushed before the run. Copy Pool 110, 7 of 9 Passers in it, 16 of their 614 Markets shared, average Follower Return at 5 minutes 20.0%, 17 of 10,000 random groups did at least as well; reported in the README as not a verdict.

## Technical Decisions

- One client function returns price points for a token and window: the old CLOB route at one-minute fidelity while it answers with one-minute points, else the replacement route with a 60-second bucket sent explicitly. Only the Polymarket client module calls Polymarket.
- One pure rule, `price_at(points, t)`, in the core: the last point at or before t that is at most 2 minutes old; the same live and offline.
- Price history is stored as one short window per buy fill, from 2 minutes before to 32 minutes after, merged where they overlap. Fetching packs one token's windows into requests of at most 14 days and stores only the points inside the short windows. Stored windows never expire.
- Whether the old route still gives one-minute prices is decided by the daily route check's own request and rule (at least 40 points in its hour, median gap at most 90 seconds), sent before use and again after an hour or 200 price requests. A single answer that looks coarse or gone (median gap above 90 seconds; a 404 or 410) only triggers that check again; it never moves the client off the old route by itself.
- What is stored, and what Story 6.2 builds on: only definitive answers. An outage, an unreadable answer or a block (401, 403, 407, 451) stores nothing and stops the job with Resume. A request refused for itself is stored as a window with no points (route `refused`); an empty window is final and is never asked again. Each asked window is its own row with its route (`clob`, `v2`, `sample`, `refused`). `services/prices.plan` gives the requests a token still needs; `fetch` makes one.
- The Copy Test is the last phase of the Scan job, after the Hold-up Test; one price request is one unit of work, and waiting lookups run between units. It reads only the snapshots the Scan froze and ignores anything resolved after the Scan's as-of time. Its results are stored in the transaction that finishes the Scan, so a Scan that stops while fetching prices resumes like any other stop.
- An unexpected error in the Copy phase of a new Scan (a bug, not an outage) is logged and the Scan finishes without a Copy Test; so does a Copy Test the store refuses when the Scan is finished. An outage still stops the job with Resume.
- A Scan's Copy Test is its Copy rows and one Random Group Check row, stored together or not at all (schema version 10). The check has its own random purpose (code 4), and the Copy Verdict is not stored: it follows from the stored Copy p-value.
- **The Copy Test must run on a Scan that is already finished** (Edvard, 2026-11-28): the live Scan of Story 5.3 is not to be redone. A job of its own kind runs only the Copy phase for such a Scan and adds its Copy rows; nothing in the app starts it before the page story. A schema change keeps Scans, results, snapshots, stored prices and Copy rows.
- Only the store module runs SQL; the schema version rises with each table change (9 after the per-Wallet part). Copy maths lives in the core (`core/copytest`), the phase in `services/scan` beside the Hold-up phase; the core has no network, database or web code.
- Randomness: Wallets sorted by address and Positions by (condition, token) before any draw; each purpose has its own stream with a code that never changes (Skill Test 1, Hold-up 2, Copy Sample 3, Random Group Check 4); the unit of a group test is the test itself; the Seed is stored with every result and shown on the page.
- Checks that repeat a whole test are marked `slow`: in full (1,000) on CI's Linux 3.14 job, 100 runs elsewhere.
- Number phrases have one home (`core/phrases`).

## UX & Interaction Patterns

- *Copy Test* is the third Scan tab, sharing the Scan header with Watchlist and Hold-up Test.
- *Copy Test* is on every finished Scan. One that has no Copy Test shows a "Run Copy Test" button on that tab only, under a line with about how many price requests start and roughly how long they take (not in Offline Mode); the app never starts it by itself. A press lands on the Scans page. While another Scan or Copy Test is queued or running the button is visible and unavailable, with its reason; a second press starts nothing; a rebuilt Scan has no button and one sentence; after a Copy Test job that stopped, was interrupted or failed, the tab and the Scan's row say so and the button is offered again.
- The Scan list's status of a finished Scan says whether it has a Copy Test, and always starts with "Finished" (the container CI step reads that word).
- First card: Wallets in the Copy Pool, Passers in it, "N of the Passers' M Markets are shared by two or more Passers.", Pool Wallets not fully read. No Copy Verdict pill but *Not enough data* with its reason; when the check drew, one sentence says it gives no verdict and that the README says why. **The Copy p-value is on the page in no wording, and the Passers' average return is not shown** (Edvard, 2026-11-28: a percentage beside a list of traders reads as proof whatever a warning says).
- Below: the per-Wallet table, one row per Before-Cut-off Passer, ordered by Wallet address ("priced N of M"; Follower PnL and Follower Return at 1, 5, 30 minutes beside the Wallet's own Real PnL on the same Positions), with "Extra information" tags on 1 and 30 minutes and positions left out per delay. Caption: "These per-Wallet numbers are not luck-checked, and the Random Group Check above gives no verdict: nothing on this page says a result was more than luck." Under it: "Follower PnL adds half a cent per share for the spread and ignores the follower's own price impact. The half cent comes from large liquid Markets; thin Markets were not measured and may cost more. So it is still an upper bound." In Offline Mode: a sentence of the page's own that every listed Passer is a made-up Wallet and some are coin-flippers that passed by luck. Every Passer is listed, also one with nothing priced. Follower Return is a percentage with one decimal and a real minus sign.
- A Wallet row opens its Verdict page, which shows "← Back to Copy Test (Cut-off Date …)".
- The Scan progress bar names the phase: "Copy Test: 1,200 of 18,000 prices". The Scans page's time estimate gains the price requests with this phase.
- Banned and avoided words about a Wallet still apply; the test's own names are allowed.

## Cross-Story Dependencies

- 6.1 gives 6.2 the price client, `price_at` and stored windows. 6.2 gives 6.3 the per-Wallet Follower Return. 6.4 shows what 6.2 and 6.3 store. 6.5 needs 6.2's Copy Sample rule to know which windows to keep. 6.6 needs all of them and the old route, or the insurance pool.
- The synthetic price paths and the after parts come from Epic 4; the Passers and the Comparison Group from Epic 5. In the offline Scan the forecaster, the speed trader and, from 6.5, four real Wallets have prices: the Copy Pool is 6 with 2 Passers in it (15 possible groups), so the Random Group Check says *Not enough data*, and it stays so (Edvard, 2026-11-30: no later bets for the coin-flippers, no price path for the steady sharp). 0x29306d is in the Pool with exactly the minimum of 10 priced bets.
- The Scans page's time estimate and the container CI job read texts of the Scan pages; a change to those texts changes them too.
- The daily route-check workflow and the insurance pool were set up in October 2026.
