---
title: 'Story 6.3: The Random Group Check'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
baseline_commit: '0cfbdf4411df67c035517e60918d0364dd4ebd4e'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The Copy phase gives each priced Wallet's Follower Return (Story 6.2), but nothing says whether the Passers' result could be luck (FR-18b). A rough simulation outside the repository (2026-11-28, not the app's code) suggests the plain check passes far too often when the Passers share Markets: 22% to 38% against the gate's limit of 7%.

**Approach:** A pure Random Group Check in `core/copytest`, run inside the Copy phase and stored as one row per Scan together with the shared-Markets count (schema version 10). The PRD's three planted checks become tests on the real code. The shared-Markets gate is measured by one of them; if it fails, the check is still built and stored, no Copy Verdict is shown, and the README says why (Edvard, 2026-11-28; rejected: redesigning the check before the code freeze).

## Boundaries & Constraints

**Always:**
- Copy Pool: every priced Wallet with at least the Minimum After-bets (10) Copy Sample Positions priced at the Main Copy Delay, Passers included. Only that delay is checked.
- The Passers' score is the average Follower Return of the Passers in the Pool, each Wallet equal. 10,000 groups of the same size are drawn from the Pool, no Wallet twice in a group, with the Scan's Seed, a random purpose of its own (`randomgroup`, code 4) and the check itself as the unit, the Pool in address order. The result depends on the data and the Seed only (AD-15).
- Copy p-value = (1 + groups scoring at or above the Passers) / 10,001. A drawn group that is exactly the Passers ties with them, whatever order its Wallets were drawn in.
- Copy Verdict rule: *Beat random picks* below 0.05, else *No better than random picks*; *Not enough data*, with no p-value, when no Passer is in the Pool or fewer than 1,000 different groups of that size exist.
- The shared-Markets count is the number of Markets in the Passers' Copy Samples that two or more Passers hold. It is computed in the Copy phase and stored with the check, with the number of Pool Wallets not fully read.
- The check is stored in the transaction that stores the Copy rows. A Scan has a Copy Test only when it has its check: the schema change clears the Copy Test of a Scan copied by Story 6.2's code, so its Copy phase runs once more.
- The planted checks run the app's own follower and check code. Their design is fixed here, before anything is measured, and is not tuned afterwards: a planted coin-flipper has 40 bets after the Cut-off Date by the coin-flipper rules, and the price recorded 5 minutes after each buy is the buy price (no edge); a planted forecaster has 100 bets at 0.50 with 70 won and the forecaster's price path.
- The shared-Markets gate must show up as a real test in the repository, not only in a throwaway simulation (Edvard, 2026-11-28). If it measures above 7%, that test asserts the failure with the measured share, and the same test fails if the Copy Verdict is switched on while the gate still fails. If it measures at most 7%, the test asserts that and the Copy Verdict is on.
- The gate test must make sense on the short run of 100 planted Scans too, not only on the full 1,000 (Edvard, 2026-11-28, at the approval): what it asserts is checked on both run counts, and the 100-run result alone must be enough to tell a failing gate from a holding one.
- Offline, the Copy Pool stays too small and the check says *Not enough data*; whether that changes is decided in Story 6.5 (Edvard, 2026-11-28).
- The schema change is proven on a duplicate of the kept live database before the app is started on `instance/live.db`; the kept copy is never opened for writing.

**Never:**
- No change to the Random Group Check to account for shared Markets: that is a plan change (FR-18b), not this story.
- No Copy Test page, tab, button or route (Story 6.4). No price windows for the real Sample Wallets and no after bets for the offline coin-flippers (Story 6.5). No Copy Test run on the live Scan, and no real Wallet's Follower numbers are read (Story 6.6).
- No change to the Copy Sample, the follower maths, the price code or the Hold-up Test.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Passers clearly ahead | Pool of 20, the 3 Passers have the 3 highest Follower Returns | 1,140 possible groups, so the check runs; only draws of those same 3 Wallets tie; *Beat random picks* | N/A |
| Passers in the middle | Pool of 20, the 3 Passers' returns around the Pool's median | Copy p-value at or above 0.05; *No better than random picks* | N/A |
| The 0.05 line | 499 groups at or above; 500 groups at or above | 500/10,001: *Beat random picks*; 501/10,001: *No better than random picks* | N/A |
| Pool of 6 with 3 Passers | 20 possible groups | *Not enough data*: fewer than 1,000 groups; no p-value, nothing drawn | N/A |
| No Passer in the Pool | Passers exist, each with fewer than 10 Positions priced at 5 minutes | *Not enough data*: no Passer in the Pool | N/A |
| Every Pool Wallet is a Passer | 1 possible group | *Not enough data* | N/A |
| Who is in the Pool | 9 priced at 5 minutes; 10 priced; 10 priced at 1 minute but 9 at 5 | out; in; out | N/A |
| Same data, same Seed | run twice, the Wallets handed in in another order | identical Copy p-value; another Seed gives another draw | N/A |
| Shared Markets | 3 Passers: Market A held by two of them on opposite sides, B by all three, C by one of them and by a Wallet that is not a Passer | 2 shared Markets | N/A |
| A new Scan finishes | Copy phase ran | Copy rows and the check stored together, or neither | N/A |
| Finished Scan with no Copy Test | a Copy Test job runs for it | the same: Copy rows and the check, Watchlist and Hold-up results unchanged | N/A |
| Scan with no priced Wallet | Copy phase ran | a Copy Test whose check says *Not enough data*, Pool 0 | N/A |
| Version 9 file, Scan copied by Story 6.2's code | opened by the new code | version 10; the Scan is finished with no Copy Test and no Copy rows; a Copy Test job for it needs 0 price requests | N/A |
| Offline Scan of the Sample Dataset | run by the worker | check *Not enough data*; Watchlist, Hold-up and Copy rows as before this story | N/A |

</frozen-after-approval>

## Code Map

- `src/liquidoracle/core/copytest.py` -- `MAIN_COPY_DELAY`, `follow`, `copy_result`; the check goes here (its header already says "Story 6.3"). `core/holdup.MIN_AFTER_BETS` is the Pool's threshold.
- `src/liquidoracle/core/rng.py` -- `PURPOSES` (1 to 3); add `randomgroup` 4. A code never changes.
- `src/liquidoracle/records.py` -- `FollowerResult.priced`, `.follower_return` (None when nothing was spent), `CopyResult.at(300)`; the check's record and the Copy Verdict's three texts go beside them.
- `src/liquidoracle/services/scan.py` -- `CopyWallet` (holds each `sample`; add whether it is a Passer), `copy_wallets` (knows the Passers), `copy_scan` (returns the results: also return the check), `_copy_or_none`, `run_copy_test`, `run_scan` line 281.
- `src/liquidoracle/data/schema.sql`, `data/store.py` -- `SCHEMA_VERSION = 9`; `_SCAN_TABLES`, `_COPY_TABLES`, `_ADDED_LATER`, `_copy_scans`; `finish_scan`, `save_copy_test`, `_insert_copies` (sets `copied_at`), `copy_results`. `Scan.copied`, `queue_copy_test` and `scans_page._pace` key on `copied_at` and stay as they are.
- `tests/test_copytest.py` -- hand-made `position`, `buy`, `market`, `follow` helpers; `Planted`, `whole_run`, `copy_cast` (planted offline Scans); the offline Scan test at the end. `tests/test_holdup.py` -- `shared_market_run` and its `slow` test: the pattern for the gate. `synthetic.uniform`, `_fair_bet`, `_exact`, `price_path` for planted draws.
- `tests/conftest.py` (`repetitions`), `tests/test_architecture.py` (every test names its requirement; layer and SQL rules), `tests/test_store.py` line 433 and `tests/test_scan_job.py` (schema version and schema-change tests).
- `../G44-tokle-data/check_readme_live_scan.py <repo> --db <file>` -- the README's live-Scan numbers against a database (the duplicate proof of Stories 6.1 and 6.2).
- Rough simulation, 2026-11-28, 1,000 runs per line, not the app's code: Passers picked at random 5.0%; 10 Passers sharing 40 Markets 21.8% to 38.4%.

## Tasks & Acceptance

**Execution:**
- [x] `_bmad-output/planning-artifacts/epics.md` (Story 6.3, decided while planning), `ARCHITECTURE-SPINE.md` (AD-15 purpose 4, AD-22 the check's row, AD-6), `prd.md` (FR-18b: what happens when the gate fails), memlogs, `sprint-status.yaml` (6-3 `in-progress`) -- record this spec's decisions before any code -- plan first.
- [x] `src/liquidoracle/records.py`, `core/rng.py` -- the Copy Verdict's texts and the check's record (Pool size, Passers in it, their score, groups drawn, groups at or above, Copy p-value, shared Markets, the Passers' Markets, Pool Wallets not fully read); purpose `randomgroup`.
- [x] `src/liquidoracle/core/copytest.py` -- the Pool rule, the check, the Copy Verdict rule, the shared-Markets count, and the one switch that says whether a Copy Verdict is shown -- pure.
- [x] `src/liquidoracle/data/schema.sql`, `data/store.py` -- version 10: one check row per Scan, kept at a schema change; stored with the Copy rows by `finish_scan` and `save_copy_test`; read back; a Copy Test without its check is cleared at the schema change.
- [x] `src/liquidoracle/services/scan.py` -- the Copy phase computes the check and the shared-Markets count and hands both on.
- [x] `tests/test_randomgroup.py` (new), `tests/test_copytest.py`, `tests/test_store.py`, `tests/test_scan_job.py` -- every matrix row; the three planted checks; determinism under two `PYTHONHASHSEED` values; the version 9 file.
- [x] `README.md` -- the Random Group Check, its planted checks with their measured numbers, the gate's result and what follows from it, the status lines.
- [x] `_bmad-output/planning-artifacts/` (PRD status list and FR-18b, epics, `EXPERIENCE.md` if the gate fails), memlog -- record the measured gate result -- the plan says what was built.

**Acceptance Criteria:**
- Given a planted Scan of 10 forecaster Passers and 100 coin-flippers, when the check runs, then the Copy p-value is below 0.01.
- Given planted Scans of 110 coin-flippers with 10 picked at random as the Passers (1,000 on CI's Linux 3.14 job, 100 elsewhere, marked `slow`), when each is checked, then on the 1,000 the Copy p-value is below 0.05 in at most 7% of them, and on the 100 the count is the measured one and at or under the line of a clear failure (16 of 100). (Amended after the review, see the Spec Change Log: as first written, "at most 7%" also on the 100.)
- Given planted Scans in which 10 coin-flipper Passers hold the same side of the same 40 Markets, bought at the same time and price, beside 100 other coin-flippers (the same run counts, marked `slow`), when each is checked, then the share with a Copy p-value below 0.05 is measured, written into the test, this spec and the README, and the gate's rule in Boundaries is applied to it.
- Given a planted offline Scan run by the worker with a Pool large enough, when it finishes, then the stored check equals the core's check on the stored Copy rows, and a Copy Test job on the same Scan finished without one stores the same check.
- Given a duplicate of the kept live database, when the new code opens it, then it is at version 10, `check_readme_live_scan.py --db` reports no miss, and the kept copy's checksum is unchanged.
- Given the full test suite with sockets blocked, when it runs, then it passes, the architecture tests hold, and the time the new `slow` checks add is measured and written down here.

## Implementation Notes

Built 2026-11-28 by the AI directly (review helpers only, Edvard's call at the approval).

- **Measured with the app's own code** (`tests/test_randomgroup.py`, planted design as frozen above): forecasters 0 of 10,000 groups at or above, p = 1/10,001. Passers picked at random: 53 of 1,000 below 0.05 (5.3%); 8 of the first 100. **The shared-Markets gate fails: 301 of 1,000 (30.1%); 25 of the first 100.** So `core/copytest.COPY_VERDICT_SHOWN = False`; `shown_verdict` gives None for a check that drew and still gives *Not enough data* (it claims nothing about the Passers; the AI's choice).
- **The short run (Edvard's requirement).** 100 planted Scans cannot hold a 7% line: a check at its designed 5% shows 8 or more of 100 in about 1 run set of 8, and the first 100 random-Passer Scans are such a set (8). The AI's proposal, accepted by Edvard at the hand-over ("yes to the short run rule"): below 1,000 runs both repeated checks use `clear_failure_line(runs)`, the most a gate just holding at 7% shows in all but 1 of 1,000 run sets (16 of 100, 96 of 1,000). The random-Passers check must stay at or under it and asserts 7% as written from 1,000 runs on; the gate test must be above it on either run count (25 > 16, 301 > 96), so 100 runs alone tell a failing gate from a holding one. Never fewer than 100 planted Scans run. A test states this arithmetic. This departs from the acceptance criterion's wording "at most 7%" on the 100-run count; nothing in the planted design was changed to avoid it.
- **Names.** `records`: `CopyVerdict`, `CopyCheck` (field `drawn`, not `groups`: GROUPS is an SQL keyword), `CopyTest` (results + check: what `copy_scan` returns and `finish_scan` / `save_copy_test` take). `core/copytest`: `in_pool`, `shared_markets`, `random_group_check`, `copy_verdict`, `shown_verdict`. `data`: table `copy_check`, `Store.copy_check`, `_drop_unchecked_copies`. `services/scan`: `CopyWallet.passer`, `_finish`.
- **The draw.** One uniform number per Wallet and group; the Wallets with the k smallest are the group (stable argsort, so one answer on every system). Drawn in blocks of at most 2,000,000 numbers; the block size changes nothing (tested). A check on a Pool of 110 takes about 35 ms.
- **Found by a planted bug, and fixed:** a check row the store refuses (a CHECK constraint, or a Pool larger than the Copy rows) was refused inside `finish_scan`, after `_copy_or_none`, and failed a new Scan's whole job. `_finish` now logs it and finishes the Scan without a Copy Test, as Edvard's rule of 2026-11-28 says for a bug in the Copy phase; an error not about the Copy Test still fails the job. Not in the frozen matrix; recorded in AD-5 and epics.md.
- **Planted bugs: 38, 37 caught, 1 without effect** (a group's score added with Python's `sum`: since Python 3.12 `sum` compensates for rounding, so it equals `fsum` on these inputs; adding one by one is caught). The first tie test did not catch a summing bug at all (positive returns never round below the exact sum); it now uses negative returns.
- **In the Pool only with a Follower Return:** a Wallet with 10 priced Positions and nothing spent has no return to average; the follower's price is at least half a cent, so no real Wallet is expected there.
- **Offline Scan of the Sample Dataset:** Pool 2 (forecaster, speed trader), both Passers, 1 possible group: *Not enough data*; 300 Passers' Markets, none shared.
- **Duplicate of the kept live database:** version 7 to 10 in 61 s, 1.14 GB to 2.27 GB; scan, scan_wallet, scan_result, group_result, snapshot and activity_row counts equal, `scan_result` and `group_result` rows identical; both Scans finished, not rebuilt, no Copy Test; `check_readme_live_scan.py --db`: no miss; the kept copy's SHA-256 unchanged; quick_check ok. The duplicate is deleted. `instance/live.db` itself is still version 7.
- **After the review (pass 1):** `CopyTestRefused` in the store, and `_finish` catches only that; the two repeated checks also assert the measured counts (8 and 25 of 100; 53 and 301 of 1,000); the worker-run Scan test uses Seed 7; `shared` and `passer_markets` have no default; `clear_failure_line` works for any run count; the schema change logs how many Scans lost a Copy Test without a check; wording in the README, the plan and the code comments ("runs once more", "can be read with that warning beside it", the passages that still showed a Copy Verdict as delivered). 8 more planted bugs on the changed code, all caught: 46 planted in all, 45 caught, 1 without effect.
- **Tests:** 1,919 pass with `CI=true` (1,887 before), none skipped, 443 s. New: `tests/test_randomgroup.py` (30). The two repeated checks take about 8 s each on 100 planted Scans and about 77 s each on 1,000 (the file in full: 161 s).
- Files touched: `src/liquidoracle/records.py`, `core/rng.py`, `core/copytest.py`, `data/schema.sql`, `data/store.py`, `services/scan.py`; `tests/test_randomgroup.py` (new), `tests/test_copytest.py`, `test_store.py`, `test_scan_job.py`, `test_holdup.py`; `README.md`; plan: `epics.md`, `ARCHITECTURE-SPINE.md`, `prd.md`, `decision-log.md`, `EXPERIENCE.md`, three memlogs, `epic-6-context.md`, `sprint-status.yaml`.

## Spec Change Log

- **2026-11-28, after review pass 1, no loopback; the amended line is put to Edvard with the story.** Finding EC7 (the acceptance criterion said "at most 7%" for the random-Passers check on the 100-run count too; the test asserts 16 of 100 there, and the measured count is 8). Root cause: the criterion, outside the frozen block, set a limit for 100 planted Scans that 100 Scans cannot hold: a check at its designed 5% shows 8 or more of 100 in about 1 run set of 8, and this run set is one. Amended: that acceptance criterion now states the 7% for the 1,000 and, for the 100, the measured count and the line of a clear failure. Known-bad states avoided: a test that fails by chance on five of six CI jobs; and the planted design tuned (another Seed, other names) until the first 100 happen to pass, which the frozen block forbids. KEEP: the planted design exactly as frozen; the 7% asserted as written on the full run; never fewer than 100 planted Scans; the exact measured counts pinned on both run counts. The code was not reverted and re-derived: the amendment describes the code as built. If Edvard rejects the rule, only the two assertions of `test_fr18b_passers_picked_at_random_rarely_beat_random_picks` and this criterion change.
- **2026-11-28, at the hand-over.** Edvard accepted the amended criterion: "yes to the short run rule". Nothing changed in the code.

## Review Triage Log

Pass 1 (2026-11-28). BH = blind hunter, EC = edge-case hunter (EC7 and EC8 are its claim checks), VG = verification gap (VG3 and VG4 are its "other findings").

| # | Finding | Verdict | Evidence and route |
|---|---------|---------|--------------------|
| BH1 | `_finish` catches every database error, so a database locked for a moment drops a sound Copy Test | medium | True: `StoreError` is all of `sqlite3.Error`, and a retry without the Copy Test could then succeed. Same as EC1 and VG3. Patched: the store raises `CopyTestRefused` for its own refusals and `_finish` catches only that; a test makes the first `finish_scan` raise "database is locked" and the job fails with the Copy Test not dropped. |
| BH2 | The same `except` logs "the Copy Test could not be stored; the Scan is finished" for errors that are not about the Copy Test | low | True (the last part of the new test took that path). Same as VG4. Patched with BH1; the test asserts the line is not logged for the other two errors. |
| BH3 | The gate test does not assert the measured share, which the spec says it must | medium | True: only the line of a clear failure was asserted. Same as EC8 and VG2. Patched: both repeated checks assert the measured counts on the two run counts the suite uses (8, 25; 53, 301), beside the lines. |
| BH4 | The README says the stored number "can be read with that warning beside it", but nothing reads it | medium | True: `copy_check`, `copy_verdict` and `shown_verdict` have no caller under `src/` before Story 6.4. Patched: the README says nothing shows it yet and what holds if the page is not built. |
| BH5 | The switch hides the Copy Verdict only; nothing decides whether the Copy p-value phrase is shown | medium | True, and it is the page's question: nothing shows a phrase in this story. Not built here (the intent excludes the page). Written into Story 6.4's acceptance criterion as a question for Edvard, and into `issues.md`. |
| BH6 | "Its Copy phase runs once more" reads as automatic; the README does not mention the cleared rows; the change logs nothing | medium | True. Patched: the wording in `schema.sql`, the store, AD-22 and `epics.md`; a README sentence; the schema change logs how many Scans were cleared (tested). |
| BH7 | The shared-Markets count covers every Passer's whole sample, the score only the Passers in the Pool | low | True as a description; it is FR-18b's wording ("the Passers' Copy Sample Markets"). Rejected as a defect: kept as the plan says, and `epics.md` now names the difference. The page can say how many Passers were scored from `passers` and the Scan's results. |
| BH8 | Plan passages still show a Copy Verdict as delivered (UJ-4, FR-18c, EXPERIENCE 143 and 257, DESIGN 410, UX-DR36, Stories 6.4 and 6.6) | medium | True. Patched: each now points to FR-18b; no requirement changed. |
| BH9 | There is no AI log for this session | medium | True at review time. Written before the push (`docs/ai-logs/2026-11-28-story-6-3.md`). |
| BH10 | Bookkeeping: the Story 6.2 deferred entry has no `resolved:` line; sprint status says in-progress; the open item on buys just before a Market closes is not passed on | low | True. Patched: `resolved:` line added; the sprint status moves to `review` with the hand-over; the item is passed on to Story 6.6 in `issues.md` (no real data was read here). |
| BH11 | README 75 s against 77 s; it does not say the planted checks never run fewer than 100; the context file's list of purpose codes | low | True. Patched. |
| BH12 | `shared` and `passer_markets` default to 0; `CopyCheck` is built by position | low | True: a caller leaving them out would store "0 of 0 shared". Patched: no default (tested with a TypeError) and keyword arguments in the core. The store's `CopyCheck(*row)` is kept: its column list is right above it and a round trip with nine different values is tested. |
| BH13 | The Pool rule "needs a Follower Return" is in the code and not in the plan | low | True. Patched in the plan (Glossary, `epics.md`, marked the AI's choice). |
| EC1 | A passing `sqlite3` error at the first `finish_scan` drops a valid Copy Test | medium | Same defect as BH1; patched there. |
| EC2 | `finish_scan` raising OverflowError, TypeError or AttributeError still fails the job | low | Not shown reachable: the check's fields are counts, floats or None made by the core; a NaN is stored as NULL and then refused by a table rule, which is caught. Rejected: catching everything at the finish is what BH1 removes. |
| EC3 | A version 9 Scan marked `data_rebuilt` in the same change loses Copy rows it can never get back | low | True in principle. It needs a version 9 file taken straight to a later schema that refuses its snapshots; version 10 does not change the snapshot tables. Rejected: unlikely, and the fix is a new branch. Such a Scan's rows had no check, so they were not a Copy Test by this story's rule. |
| EC4 | The table has no rule tying `passers` to `score`, or `drawn` to `passers` | false | The core cannot produce such a row (score is None exactly when no Passer is in the Pool; nothing is drawn then), and the store is only handed the core's check. A further rule would only add a way to refuse. |
| EC5 | `in_pool` raises KeyError for a Copy result with no 5-minute delay | false | Not reachable: `copy_result` always gives the three delays, and the store writes a sample row and its delay rows in one transaction. Failing loudly there is right. |
| EC6 | `clear_failure_line` overflows from about 2,500 runs | low | True (`--repetitions 2500` errored the gate test). Patched: computed by logarithms; tested at 10,000. |
| EC7 | Acceptance says at most 7% on 100 planted Scans; the test allows 16 and the measured count is 8 | medium | True, and known: the deviation was in the Implementation Notes. Routed as a spec amendment (Spec Change Log) and put to Edvard; the exact count is now pinned too, so the short run cannot drift up to 16 unseen. |
| EC8 | The measured shares stand in the docstring only | medium | Same as BH3; patched there. |
| VG1 | The check's use of the Scan's own Seed is only tested with the default Seed 44 | medium | True: a hard-coded 44 in `copy_scan` passed every test. Patched: the worker-run Scan test uses Seed 7 and compares with the core under 7 and against 44. Planted again afterwards: caught. |
| VG2 | The planted checks' measured counts are asserted only as wide bands | medium | Same as BH3; patched there. |
| VG3 | `_finish` and a passing database error | medium | Same as BH1; patched there. |
| VG4 | The first log line says the Scan "is finished" also when the job then fails | low | Same as BH2; patched there. |

25 findings (several say the same thing from two or three reviewers): 17 led to a fix (BH1 to BH4, BH6, BH8, BH10 to BH13, EC1, EC6, EC8, VG1 to VG4), 1 is done with the hand-over (BH9), 1 is a spec amendment put to Edvard (EC7), 1 is passed to Story 6.4 as a question for him (BH5), and 5 were rejected (BH7 as the plan's wording, EC2 and EC3 as not shown reachable or unlikely, EC4 and EC5 as false). None found a wrong number.

## Design Notes

- Group scores are compared as exact sums (`math.fsum`), not as numpy means: the sum of the same Wallets then never depends on the order they were drawn in, so a draw of the Passers themselves always ties, on every system.
- The check always draws 10,000 groups, also when few different groups exist (1,140, say): FR-18b says drawn, not listed.
- Every planted coin-flipper has 40 after bets so that the gate's Passers differ from the other Wallets in one thing only, the sharing. The rough simulation gave about 30% for this design.
- The planted Scans are built at the core's level (Positions, fills, one price point per buy, then `follow` and the check), not as 1,000 offline Scans through the store: a run is then milliseconds. One planted Scan through the worker covers the wiring.
- The Copy Verdict is not stored as text: it follows from the stored p-value by the one rule in the core, so a later plan change to when it is shown needs no schema change.

## Verification

**Commands:**
- `uv run pytest` -- expected: all pass (1,887 before this story).
- `uv run pytest tests/test_randomgroup.py --repetitions 1000 --durations 5` -- expected: pass; the two 1,000-run checks' time noted.
- `uv run pytest tests/test_architecture.py` -- expected: pass (layers, only the store runs SQL, every test names its requirement).
