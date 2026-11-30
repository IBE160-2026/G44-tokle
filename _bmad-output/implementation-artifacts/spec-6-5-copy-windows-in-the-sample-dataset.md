---
title: 'Story 6.5: Copy windows in the Sample Dataset'
type: 'feature'
created: '2026-11-30'
status: 'done'
route: 'dispatch'
baseline_commit: 'dc4f13609ea6c2614718ae9db12ec34611d4395a'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Offline, the Copy Test can price only the forecaster and the speed trader: the real Sample Wallets' files hold no price points, so their bets after the Cut-off Date are left out and the Copy Pool is 2 Wallets (FR-12, FR-18c).

**Approach:** Extend `build-sample` so it also copies, from the raw capture's own one-minute price files, the price points inside the windows of each real Wallet's Copy Sample, drawn by the app's own rule with the default Seed. Then bring the tests and the README in line with what the offline Copy Test page shows, and close stage 2 in the documents.

## Boundaries & Constraints

**Always:**
- The capture zip and the additions file are checked against their SHA-256 files before anything is read; the build makes no network call (AD-14).
- The Copy Sample is drawn by the one core rule (`copytest.copy_sample`, default Seed 44) on the Wallet's after part exactly as the offline Scan builds it; the windows are `core/prices.fill_windows` of its buy fills. No second copy of either rule.
- Only points inside those windows are stored, as `records` price points in the Wallet's own file, through the one serializer (AD-14, AD-24).
- A written file is kept only if reading it back through `OfflineClient.price_history` gives, for every window, exactly the capture's points; otherwise the build stops and `sample_data/real/` stays as it was.
- `dataset.json` records the Seed and, per Wallet, how many sampled Positions there are, how many have captured prices, and how many points were stored.
- The committed Sample Dataset stays under 50 MB (the existing test), a second run gives identical bytes, nothing is edited by hand.
- `load-sample` drops the stored price windows with route `sample` (and their points), so an `instance/offline.db` that ran a Copy Test before this story asks the files again.
- **Which real Wallets get prices** (Edvard, 2026-11-30, "1a"; rejected: all 8 Wallets of the offline Scan): those the app itself prices, the ones with at least 10 tested bets after the Cut-off Date (`copytest.is_priced`). That is 4 of the 10: 0x0f4b0a, 0x29306d, 0x736483 and 0xd3a6e5. 0xd218e4 and 0x63d43b are not in the offline Scan; the other four have fewer than 10 later bets. Every stored point is one the app reads.
- **A sampled bet with no price in the capture is left out and counted** (Edvard, 2026-11-30, "4a"; rejected: fetching it from Polymarket now). Seven such bets exist: the capture (21 to 23 October 2026) priced only the Markets it had as resolved, and it did not have theirs as resolved; six resolved in November 2026, one on 21 October, the capture's first day. An eighth bet has captured prices with a hole and is left out at 1 and 5 minutes by the app's own rule. The README says so. (Corrected on Edvard's word at the hand-over, 2026-11-30: it said "their Markets resolved after the capture was made" and named seven only.)
- **The Wallet on the line** (Edvard's check before the numbers were locked, 2026-11-30: "the wallet sitting right on the line for later bets, does it still make the pool if one of its bets ends up with no price?"): no. 0x29306d has exactly 10 tested later bets, and the Copy Pool needs 10 priced at 5 minutes, so one bet without a price would put it out (Pool 5, 10 possible groups). Checked with the app's own functions on the capture's points: all 10 are priced at every delay, and the oldest point used at 5 minutes is 57 seconds old (120 allowed). A test pins "10 of 10" for it and says why it matters; the README names it.
- The real Wallets' follower numbers are not printed, pinned in a test or written into the README in this story: tests assert counts (priced, Pool, groups). Real results are Story 6.6's.

**Never:**
- No change to the Copy Test's maths, the Copy phase's rules, the page's layout or texts, the schema, or `price_at`.
- No prices for another Seed or another Cut-off Date: such an offline Scan leaves the bets without stored prices out and counts them, as today.
- No price of any kind made up for a real Wallet.
- **No bets after the Cut-off Date and no price paths for the coin-flippers** (Edvard, 2026-11-30, "2a"; rejected: adding them so the Random Group Check draws offline, which would change every offline Hold-up number the day before the freeze). Offline the check stays *Not enough data*; the planted Scans in the tests are where it draws. FR-13 says so.
- **No price path for the steady sharp** (Edvard, 2026-11-30, "3a"; rejected: a flat path): its row stays "priced 0 of 100" with the left-out line, the one place offline where that rule shows.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Build | checked zip + additions | each real Wallet that gets prices has its Copy Sample's points in its file; `dataset.json` has the counts | N/A |
| Build twice | same inputs | identical bytes in `sample_data/real/` | N/A |
| Sampled token not in the capture | the capture did not have its Market as resolved | no points stored, counted in `dataset.json`; offline the Position is left out and counted | N/A |
| Captured token marked coarse or with errors | `coarse: true` or `errors` not empty | its points are not stored; counted in `dataset.json` | N/A |
| Zip has no price file for a Wallet that gets prices | `prices.json` missing | nothing written | `BuildError` naming the Wallet |
| Written file gives other points than the capture | planted | nothing kept | `BuildError` |
| Old `offline.db` | empty `sample` windows stored | `load-sample` drops them; the next Copy Test prices those bets | N/A |
| Offline Scan, default Cut-off Date, sockets blocked | the committed files | Copy Test page renders: Copy Pool 6 (forecaster, speed trader, the four real Wallets), 2 Passers in it, *Not enough data*, "Only 15 possible groups; at least 1,000 are needed."; the table's rows are as before (Passers only; no real Wallet passed) | N/A |

</frozen-after-approval>

## Code Map

- `src/liquidoracle/data/real_sample.py` -- `build`, `_written` (write, then replay check), `_trimmed`, `_dataset`, `LOOKUP_ONLY`, `sides_of`, `CAPTURE_DIR`; `SampleWallet.prices` is empty for real Wallets today. `data` may import only `records` and `settings` (`tests/test_architecture.py`), so it cannot call `core`.
- `src/liquidoracle/__main__.py` -- `build_sample` (the shell, may import every layer): hands the build the rule that says which windows a Wallet's after part needs. `load_sample`: add the drop.
- `src/liquidoracle/services/scan.py` -- `copy_wallets` (lines 431-466): `parts_position_set` → `copytest.copy_sample` → `copytest.buy_fills`; pull the Wallet-level part into one helper both it and the build's rule call.
- `src/liquidoracle/core/copytest.py` (`copy_sample`, `buy_fills`, `fill_times`, `is_priced`), `core/prices.py` (`fill_windows`, `inside`) -- reused, not changed.
- `src/liquidoracle/data/offline.py` -- `price_history` reads a token's files through a one-file cache (`_read`); real Wallets' files are up to 11 MB, so measure the offline Scan and keep parsed price points per file if it re-reads them.
- `src/liquidoracle/data/store.py` -- `save_prices`, `price_windows` (lines 906-960); new: drop the windows with route `sample`. Only this module runs SQL.
- Capture: `sample/capture/<wallet>/prices.json` = token → `{windows, points [[t, price]], coarse, requests, errors}` (written by `spike/sample_capture.py`: every after-part buy fill of Markets resolved at capture time, same window rule).
- `tests/test_real_sample.py` -- `capture_zip` (add `prices.json`), `small_capture`, `build_two_sided`, the committed-set tests. `tests/test_offline.py` -- the 50 MB test, `load-sample` tests. `tests/test_copytest_page.py::test_fr18_the_offline_scans_copy_test_page`, `tests/test_copytest.py`, `tests/test_holdup.py::offline_scan` -- pin "Pool of 2", "Only 1 possible group".
- `README.md` -- status line (9), *Where the real Sample Wallets come from* (109), *The Copy Test so far* limit "Offline, most bets have no prices yet" (~207), *The Copy Test page*, "What you see on the Sample Dataset" (~219).
- Plan: `epics.md` Story 6.5; `prd.md` FR-12, FR-13, the "What is built" list (line 21); `ARCHITECTURE-SPINE.md` AD-14; `decision-log.md`; the memlogs (`_bmad/scripts/memlog.py`); `epic-6-context.md`; `sprint-status.yaml`; `deferred-work.md` (line 135, resolved).

## Tasks & Acceptance

**Execution:**
- [x] `epics.md`, `prd.md`, `ARCHITECTURE-SPINE.md`, `decision-log.md`, memlogs, `epic-6-context.md`, `sprint-status.yaml` -- record Edvard's answers and this spec's choices before any code -- plan first.
- [x] `src/liquidoracle/services/scan.py` -- one helper for a Wallet's Copy Sample and its buy fills, used by `copy_wallets` and by the build's rule -- one rule, no drift.
- [x] `src/liquidoracle/data/real_sample.py`, `src/liquidoracle/__main__.py` -- read `prices.json`, keep the points inside the wanted windows, write them, check them back, add the counts to `dataset.json` -- the story.
- [x] `src/liquidoracle/data/store.py`, `__main__.load_sample` -- drop `sample` windows -- deferred from Story 6.2.
- [x] `src/liquidoracle/data/offline.py` -- only if measured: keep price points per file -- the offline Scan's time and the CI step's 5-minute wait.
- [x] `sample_data/real/` -- rebuilt by the command from the checked capture; size measured -- never by hand.
- [x] `tests/test_real_sample.py`, `tests/test_offline.py`, `tests/test_store.py`, `tests/test_copytest_page.py`, `tests/test_copytest.py` -- every matrix row; the offline Scan's new counts.
- [x] `README.md`, `prd.md` ("What is built"), `deferred-work.md` -- the offline Copy Test as it now is, read against a real offline run; stage 2 closed with what is still open (Story 6.6).

**Acceptance Criteria:**
- Given the checked capture, when `build-sample` runs twice, then both runs give the same bytes, `sample_data/` is under 50 MB and `git status` shows only the rebuilt files.
- Given the committed files and blocked sockets, when the worker runs an offline Scan with the default Cut-off Date, then every real Wallet that got prices has the priced count the build recorded, and the Copy Test page shows the Pool that follows.
- Given the full test suite, when it runs, then it passes with the architecture and wording tests, and CI is green on the three systems.

## Implementation Notes

Built 2026-11-30 by the AI directly (review helpers for the code review only, Edvard's call at the approval).

- **Where the pieces live.** `services/scan`: `DrawnSample`, `copy_sample_of` (after part to Copy Sample and buy fills; `copy_wallets` calls it) and `sample_windows` (the build's rule: the windows per token, or None for a Wallet the app does not price). `data/real_sample`: `SampleRule` (the Seed and the rule, handed in by the command), `read_prices`, `sample_prices`, `Priced`, `check_prices`, and `build(..., rule=)`, where the rule has no default so no caller can build without one. `data/store`: `drop_sample_prices`. `__main__`: `build-sample` builds the rule with the default Seed whatever `.env` says; `load-sample` calls the drop and says how many windows it forgot.
- **Measured, so built: the offline client keeps each file's price points.** With the real Wallets' prices the offline Scan took 84 s (66 s before the story): every price request re-read a Wallet file of several MB. With the points kept by file it takes 68 s, 65 s on the last run. After the review the kept points are tied to the file's time and size, so a file written again is read again.
- **The build's output.** Run twice on the checked capture: identical bytes. Four Wallet files and `dataset.json` changed, the other six files and the volume list did not. Prices for 88 of 89, 10 of 10, 13 of 13 and 94 of 100 sampled bets, 18,536 points. `sample_data/` is 45.1 MB of the 50,000,000 bytes the test allows (42.8 MB before). The planning notes below say "about 43 of 50 MB": the AI had read a size in MiB as MB.
- **One acceptance line is worded more tightly than what was built.** It says each priced real Wallet "has the priced count the build recorded". The build records the bets with captured prices (88, 10, 13, 94); the Scan prices 88, 10, 13 and 93 at 1 and 5 minutes and 94 at 30. One bet of 0xd3a6e5, bought in 166 fills, has prices with a hole: 8 of those fills have no price in the two minutes before the 1- and 5-minute copy times, so the whole bet is left out there. The data layer cannot apply that rule (`price_at` is in the core), so `tests/test_copytest.py` pins both sets of numbers (`REAL_PRICED`) and says why they differ, and the README says 8 bets are left out at 5 minutes, 7 at 30.
- **The seven bets that are not in the capture.** The frozen block says their Markets "resolved after the capture was made". Checked after the review: the capture's own Market list has none of the seven as resolved; six resolved on 4 to 6 November 2026, one on 21 October 2026 at 20:35 UTC, the capture's first day. The README and the plan now say "the capture did not have them as resolved". The frozen sentence was left as approved until Edvard had been told; he had it corrected at the hand-over (Spec Change Log).
- **Tests are not where the task list says.** The store's and the cache's tests are in `tests/test_prices.py` (where the price tables' tests live) and the `load-sample` test in `tests/test_cli.py`; `tests/test_offline.py` and `tests/test_store.py` did not change. New: 12 tests of the build and 2 of the committed files in `tests/test_real_sample.py` (every older `build(` call passes a rule that prices nothing), 4 in `tests/test_prices.py`, 1 in `tests/test_cli.py`; in `tests/test_copytest.py` two offline tests rewritten for the new Pool and two added (the Wallet on the line; the build's rule against the Scan's own draw); `tests/test_copytest_page.py`'s offline test says Pool 6 and 15 groups.
- **The real offline Scan** (the app's pieces as `run --offline` wires them, scratch database, sockets blocked, 1,018 Sample Wallets, 65 s on the final code): row "Finished"; *Not enough data*, "Only 15 possible groups; at least 1,000 are needed."; Pool 6, Passers in it 2, not fully read 0; "0 of the Passers' 300 Markets are shared by two or more Passers."; ten rows; forecaster "priced 100 of 100" with $1,942 / $1,908 / $1,700; speed trader -$15 at every delay; steady sharp "priced 0 of 100"; seven rows "priced 0 of 0"; "100 positions left out at 1 min, 100 at 5 min, 100 at 30 min: no recorded price." Read against the README's section line by line.
- **Planted faults.** 34 small faults planted one at a time in the new code, each file checked to be back as it was (checksums): 32 caught on the first run. The other two were the AI's own planting: one changed nothing that could go wrong (it read no `.env` at all), and one was run against the wrong test file. Planted again properly, both are caught.
- **Tests.** `CI=true uv run pytest -rs -q` on Windows, Python 3.14: 2,036 passed, 0 failed, none skipped before the review (477 s; 2,006 before this story). After the review's fixes, on the final code: 2,041 passed, 0 failed, none skipped (478 s).
- **Also in this branch, not part of the story:** `tests/browser/test_checklist.py`, a keyboard-walk test that failed by timing on main's macOS job (29 November). It waits for the Lookup field's autofocus before it starts. Its own commit.
- **Not built:** nothing of the frozen block was left out.

## Spec Change Log

- 2026-11-30, before the build: Edvard's answers to the four open questions written into the locked part ("1a 2a 3a 4a"), with his own check of the Wallet on the line; the Open Questions section removed.
- 2026-11-30, at the hand-over, on Edvard's word ("2 yes"): two places in the locked part corrected, the bullet on the bets with no captured price and the matrix row "Sampled token not in the capture". They said the Markets "resolved after the capture was made"; one resolved on the capture's first day, so they now say the capture did not have them as resolved, and the bullet names the eighth bet that is left out at 1 and 5 minutes. No code follows from it: the build and the tests already work this way. He also said to leave the rejected finding EC7 as it is ("3 yes").

## Review Triage Log

Pass 1 (2026-11-30). Three review helpers read the diff from the baseline (code, tests, README, plan; the four rebuilt Wallet files were left out of the diff as too large, `dataset.json` was in it). BH = blind hunter (13), VG = verification gap (VG1 and VG2 are its gaps, VG3 to VG7 its "other findings"), EC = edge-case hunter (EC8 to EC11 are its claim checks). 31 findings: 26 fixed, 5 rejected, none deferred, no loop back.

| # | Finding | Verdict | Evidence and route |
|---|---------|---------|--------------------|
| BH1 | The documents say 7 real sampled bets are left out; at 1 and 5 minutes it is 8 | medium | True, and the AI had measured it (204 of 212 in its own planning note) and then wrote "7" in the README, FR-12, the epics, the decision log and the epic context. One bet of 0xd3a6e5 has prices with a hole (8 of 166 fills unpriced at 1 and 5 minutes; checked on the committed file). Patched in all five, and `REAL_PRICED` says why 93 and not 94. |
| BH2 | `dataset.json` cannot show that eighth bet | low | True: the build counts bets with captured prices. The data layer may not apply `price_at` (core, AD-1), and a second rule for "priced" there would be a copy. Rejected; the count is pinned in `tests/test_copytest.py` and stated in the README. |
| BH3 | "Their Markets resolved after the capture was made" is not exact for one of the 7 | medium | True: that Market resolved on 21 October 2026 at 20:35 UTC, the capture's first day. Checked: the capture's own Market list has none of the seven as resolved. Patched to "the capture did not have them as resolved" in the README, FR-12, the epics, the decision log, the epic context and a test docstring. The frozen block's sentence is left as approved and reported to Edvard. |
| BH4 | `not_in_the_capture` mixes two causes, and the coverage check does not join captured windows | low | True; on the real capture all seven are "no entry" (checked). Patched: `windows_not_covered` is its own count, and captured windows are joined as the app joins its own before the check (tested with two windows one second apart, and with a one-second gap). |
| BH5 | The price counts do not always add up | low | True for a token asked and answered with no point inside. Patched: `captured_without_points`; the five counts add up to the sampled bets (tested on made captures and on the committed file). AD-14 names all five. |
| BH6 | An existing `instance/offline.db` is not handled unless the user happens to run `load-sample` again | medium | True: the README said to run it again only when the app says the Sample Dataset is not loaded. Patched in the README: run it again after pulling a newer version and start a new Scan; a finished Scan keeps its stored numbers. No start-up check of the Sample Dataset was built (new logic the day before the freeze); a fresh clone is not affected. |
| BH7 | The PRD's status heading still says 29 November | low | True. Patched. |
| BH8 | FR-12 and FR-13 contradict themselves: the new text was added and the old sentences left | medium | True. Patched: FR-12's opening, FR-13's first paragraph and the FR-12 summary in `epics.md` are reworded, each with the date of the change. |
| BH9 | The "on the line" test ends with `math.comb(5, 2) == 10`, which cannot fail | medium | True. Patched: the test runs `copytest.random_group_check` on the Scan's own results with that Wallet one bet short and asserts a Pool of 5 with 2 Passers (and that the same call on the unchanged results equals the stored check). |
| BH10 | No test runs the app's real rule through the build | medium | True: the build tests used hand rules and the command test had no Wallet with 10 later bets. Patched: `test_ad14_the_command_prices_a_wallet_by_the_apps_own_rule`, with 10 later bets (priced) and 9 (not). |
| BH11 | `SampleRule` carries the Seed twice with nothing tying the two together | low | True. Patched: the rule holds the Seed once and passes it to the rule function; a test builds with Seed 7 and asserts both the Seed the function got and the one in `dataset.json`. |
| BH12 | Two docstrings give different timings | low | True: 66 s was the Scan before the prices, 68 s with the kept points. Patched: `offline.py` gives all three numbers. |
| BH13 | The Mac timing fix is unrelated to the story; the size figures mix units | low | The first is no defect: it gets its own commit, as planned. The second is true: 42.8 MB before, 45.1 MB now, as the test counts bytes. Patched in the epic context; the planning note in this spec ("about 43") is left and corrected in the Implementation Notes. |
| VG1 | The test for dropping kept price points does not observe the drop | medium | True (gap, filed as patch). Patched in code and test: the kept points are tied to the file's time and size, and the test writes an already-read file again with another price and gets the new price. |
| VG2 | The read-back's later pieces of a long window are never shown to compare anything | medium | True (gap, filed as defer). Patched instead, since it is one more case of an existing test: a point lost in the second piece of a 20-day window stops the build. |
| VG3 | Two prices for one second inside one captured entry are resolved silently | low | True; the real capture has none (checked). Patched: the build stops, as it does when two Wallets' files disagree (tested). |
| VG4 | `math.comb(5, 2) == 10` cannot fail | medium | Same as BH9. Patched. |
| VG5 | The measured timing differs between two texts | low | Same as BH12. Patched. |
| VG6 | `prd.md` still reads "status on 29 November" | low | Same as BH7. Patched. |
| VG7 | Upgrade path: an old `offline.db` keeps its empty windows until `load-sample` is run again | medium | Same as BH6. Patched in the README. |
| EC1 | Two fills exactly 2,041 s apart: the app joins the windows, the capture kept two, so a fully captured token is counted as not captured | low | True for such a pair; none in the real capture (every wanted window was covered). Patched with BH4. |
| EC2 | One capture entry with two prices for the same second | low | Same as VG3. Patched. |
| EC3 | A token uncaptured for one Wallet but stored by another: the Scan prices a bet `dataset.json` counts as unpriced | low | Checked: no two of the four Wallets sample the same token. If it happened, the bet would be priced from real recorded points, which is right; only the count would be off by one. Rejected: not met, and the fix is new bookkeeping. |
| EC4 | A token with no point inside its windows lands in no count | low | Same as BH5. Patched. |
| EC5 | A capture entry without `errors` or `coarse`, or with a null price, stops the build with a bare message or a traceback | false | The capture is one fixed file, checked against its SHA-256, and the build has read all of it: every entry has those keys and numbers. A changed file is refused before it is read. Rejected. |
| EC6 | A Wallet file rewritten in place while the app runs is served from memory until restart | low | True as first built. Fixed by VG1's patch (time and size of the file). |
| EC7 | `load-sample` run while the worker is in the Copy phase of an offline Scan drops the points just fetched | low | True in a window of a few seconds: the phase fetches, then computes from the store. Rejected: unlikely to be met, and the fix is a new guard on the job queue in `load-sample`. Reported to Edvard at the hand-over. |
| EC8 | The acceptance line "the priced count the build recorded" does not hold for 0xd3a6e5 (94 recorded, 93 priced at 5 minutes) | medium | Same as BH1: true. The numbers are pinned in the test with the reason and the documents corrected; the acceptance line itself is in this spec, so it is answered in the Implementation Notes. |
| EC9 | The task list names `tests/test_offline.py` and `tests/test_store.py`, which hold no new test | low | True. The fix would edit this spec. Rejected; the Implementation Notes say where the tests are. |
| EC10 | The PRD's status section carries two dates | low | Same as BH7. Patched. |
| EC11 | Two docstrings cite different measurements | low | Same as BH12. Patched. |

## Design Notes

- The build cannot import `core` from `data`. So `real_sample.build` takes a function `(wallet, after_window) -> {token: windows}`; the shell passes the one built on `services/scan`'s helper. Tests of the build pass their own small function or the real one.
- Measured in planning (scratch scripts on the checked capture, counts only): the four Wallets' windows are covered at one-minute grain (median gap 60 s, no coarse token, no errors); 204 of 212 sampled Positions have every fill priced at 5 minutes (7 tokens are not in the capture, 1 Position has a fill with no point in the two minutes before); about 18,500 points, roughly 2 MB as `records` JSON, so about 43 of 50 MB.
- The expected offline page (the matrix's last row) was worked out in planning from the capture and is confirmed by the real offline run after the build; the table is unchanged because it lists Passers only.
- Kept whole at about 3,000 tokens, and review helpers for the code review only (Edvard, 2026-11-30, "5 yes 6 yes").

## Verification

**Commands:**
- `uv run liquidoracle build-sample ../G44-tokle-data/sample-capture-cutoff-2025-07-01.zip` (twice) -- expected: "Done", identical files
- `uv run pytest tests/test_real_sample.py tests/test_offline.py tests/test_store.py tests/test_copytest_page.py tests/test_copytest.py` -- expected: pass
- `CI=true uv run pytest -rs -q` -- expected: all pass, none skipped
- an offline Scan on a scratch database, Copy Test tab read against the README -- expected: the same numbers
