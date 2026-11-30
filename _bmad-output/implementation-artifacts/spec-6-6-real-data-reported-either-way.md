---
title: 'Story 6.6: Real data, reported either way'
type: 'chore'
created: '2026-11-30'
status: 'done'
baseline_commit: '6c7f9d4cedd37a576002ce7a885662e07410396a'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The Copy Test has only been run on the Sample Dataset, where every listed Passer is a made-up Wallet. SM-5 asks for a Copy Test on a live Scan of real Wallets, reported whichever way it comes out. No real Wallet's follower number has been read by anyone yet.

**Approach:** Run the Copy Test on the live Scan of Story 5.3 (Scan 2: 200 Wallets, Cut-off Date 1 July 2025, Seed 44) with the app's own *Run Copy Test* button, and write what the app stored into the README and the reflection notes. What is reported, and in which words, is fixed in this spec before any number is seen. No code is added.

## Boundaries & Constraints

**Always:**
- The result is reported as it comes out (NFR-13, SM-C2): every Passer's row as the page shows it, the Random Group Check's stored numbers, the shared-Markets count, bets left out per delay, the Scan size, Markets used, Wallets not fully read, requests made, time taken, stops.
- The check's numbers are never called a verdict. The sentence that follows them in the README is the one written under *Reporting rule* below, used unchanged.
- Numbers are copied from the stored Scan by a script and checked against the Copy Test page, never typed from memory.
- Addresses only, no trader names. Read-only towards Polymarket, at most 5 requests a second.
- The kept copy `../G44-tokle-data/live-scan-200-cutoff-2025-07-01.db` is never opened for writing. After the run the database with the Copy Test is copied beside it with a SHA-256 file.

**Ask First:**
- If the run shows a bug in the app: stop and tell Edvard. He chooses between a sentence in the README and a fix (plan first, a failing test first; after 1 December only on his explicit word).
- If the old price route no longer gives one-minute prices when the run is made: stop and tell Edvard. The plan's fallback (the 50-Wallet insurance pool, FR-18c) has no code in the app, so it would be new code.

**Never:** no change under `src/`, `tests/`, `pyproject.toml`, `uv.lock`, `Dockerfile` or the CI file; no second Copy Test with another Seed, date or Scan to get a nicer result; no database file committed; no Copy Verdict stated anywhere.

**Decided (Edvard, 2026-11-30, "1a 2 yes 3a 4 yes 5 yes 6a 7 yes 8 yes, approve and continue", each the AI's recommendation):**
1. The run uses `instance/live.db` itself. It holds the same two Scans and row counts as the kept copy (checked 30 November), and the kept copy stays the untouched original (rejected: a second duplicate outside the repository, 2.3 GB more and a start the README does not describe).
2. A trial first: the Copy Test of Scan 1, the 10-Wallet trial Scan of Story 5.3. It has no Passers, so no follower row can be read from it. It gets one line in the README. Scan 2's Copy Test is the result, named here before either starts (rejected: straight to Scan 2).
3. The AI runs the trial from the session. Edvard starts the app in his own terminal and presses *Run Copy Test* for Scan 2 (rejected: the AI runs both).
4. The reporting rule below, as written.
5. The plan commit, this spec included, is pushed before any run, so GitHub's time shows that the rule came before the numbers (rejected: a local commit only, as in Story 5.3).
6. Buys just before a Market closes are counted by a script outside the repository that calls the app's own functions. The rule: a sampled bet with at least one fill whose follower price at 5 minutes is 0.99 or more. The README gives the count as a limit, marked as worked out and not shown by the app (rejected: one sentence with no count).
7. Stage 3 stays parked when this run is done. README and PRD §6.1 say the run came the day before the code freeze, too late to build stage 3.
8. Three review helpers read the README diff. The spec is kept whole, over the 1,600-token guideline.

**Reporting rule (written before any real follower number was read):**
- **The table:** one row per Before-Cut-off Passer of Scan 2, in address order as on the page, with "priced N of M" and, for 1, 5 and 30 minutes, Follower PnL, Follower Return and the Wallet's own Real PnL on the same bets. No row is left out, moved or commented on alone.
- **The check:** Copy Pool size, Passers in it, Pool Wallets not fully read, "N of the Passers' M Markets are shared by two or more Passers", the Passers' average Follower Return at 5 minutes, and how many of the 10,000 random groups did at least as well.
- **The sentence after the count,** one of three, chosen only by what the app stored:
  - Count under 5% of the draws: "That is under the 5% line the plan set, and it is still not a verdict: on planted Scans where the Passers shared their bets, the check came out under 5% in 30.1% of the cases where only luck was at work. Here N of the Passers' M Markets are shared."
  - Count at 5% or more: "Random groups from the same Scan did this well about X times in 100, so this run gives no sign that following the Passers beat following random Wallets from the Scan. It is not a verdict either: the check failed its shared-Markets test."
  - *Not enough data*: the page's own reason, and "So the check drew nothing, and there is no count to report."
- **Always beside it:** per-Wallet numbers are not luck-checked; the follower's profit is an upper bound; it is one Scan, one date, one Seed.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Copy Test finishes | Scan 2, old route one-minute | README section with the table and the check's numbers, as stored | N/A |
| The check says *Not enough data* | no Passer in the Pool, or under 1,000 groups | reported as it is, with the reason the page gives | N/A: a valid result (SM-C2) |
| Polymarket stops answering | job `stopped` | *Run Copy Test* again (stored prices are reused); the README says how often | if it cannot finish: the README says how far it got and why |
| The app fails on live data | job `failed`, or the Scan ends without a Copy Test | stop, tell Edvard | Ask First rule above |
| The old route is gone | the app's route check does not say one-minute | stop, tell Edvard | Ask First rule above |

</frozen-after-approval>

## Code Map

- `instance/live.db` and the kept copy: both schema version 7, Scan 1 (10 Wallets, no Passers) and Scan 2 (200), both finished without a Copy Test. The first start with today's code converts a file once to version 10 (about a minute, 1.1 GB to about 2.3 GB). An older checkout must never be started on a converted file.
- `src/liquidoracle/__main__.py` `serve`: the database is `instance/live.db` under the folder the app is started from.
- `web/__init__.py`: GET and POST `/scans/<id>/copy-test` (the tab and the button). `services/scans_page.py` `copy_estimate`: 50 requests per Wallet assumed, so "up to about 10,000" for Scan 2; not measured.
- `data/store.py`: `copy_check` (pool, passers, score = the Passers' average Follower Return at 5 minutes, drawn, at_or_above, p_value, shared_markets, passer_markets, not_fully_read), `copy_result` (per Wallet and delay: priced, left_out, follower_pnl, spent, own_pnl), `copy_sample`, `job`.
- After a stop the tab offers the button again; `../G44-tokle-data/resume_scan.py` does not fit (it ends at once on a finished Scan and presses the Scan's Resume). No new helper: the button is pressed again by hand.
- Old route today (the daily check's request, 30 Nov): HTTP 200, 60 points, median gap 60 s, so one-minute.
- `README.md`: line 9 (status), 21 and 27 (stage 2 list), 32 (stage 3 reason), 178 (stale: "no page shows it yet"), 184, 191 and 218 ("still to come"); new section `## The Copy Test on a live Scan` before `## Settings and keys`. Tests pin only the section *The Hold-up Test on the Sample Dataset*.
- Plan: `epics.md` Story 6.6, `prd.md` §0 "What is built", SM-5 and §6.1, the PRD `decision-log.md` and memlog through `_bmad/scripts/memlog.py`, `sprint-status.yaml` (6-6, epic-6), `epic-6-context.md`, `../IBE160-kursfiler/refleksjon-notater.md`.
- `../G44-tokle-data/check_readme_live_scan.py`: the 5.3 check script, the model for this story's.

## Tasks & Acceptance

**Execution:**
- [x] `epics.md`, PRD memlog and decision log, `sprint-status.yaml`, this spec -- the decisions and 6-6 `in-progress`, committed and pushed before any run -- the rule is on record first
- [x] `instance/live.db` -- start the app, read the button's estimate, run the Copy Test of Scan 1 (the AI) and then of Scan 2 (Edvard); note start, end, requests, stops -- the run itself
- [x] `../G44-tokle-data/check_readme_copy_test.py` -- read the stored Copy Test read-only, compare with the page and later with the README; count the buys just before a close by decision 6 -- numbers copied, not typed
- [x] `README.md` -- new section with the table, the check's numbers, the fixed sentence and the limits; the lines listed in the Code Map brought up to date -- SM-5, NFR-13
- [x] `../G44-tokle-data/` -- a copy of the database with the Copy Test, with a SHA-256 file -- the result is kept
- [x] `prd.md` (§0, SM-5, §6.1), `epics.md`, `sprint-status.yaml`, `epic-6-context.md` -- how it went -- plan stays current
- [x] `../IBE160-kursfiler/refleksjon-notater.md` -- the result and what the run taught -- the story's acceptance line

**Acceptance Criteria:**
- Given the app online and the old route at one-minute, when the Copy Test of Scan 2 has finished, then the README states each Passer's row, the check's numbers with the no-verdict sentence, the shared-Markets count, the Scan size, Markets used and Wallets not fully read, as the app stored them.
- Given the finished Copy Test, when the app is started again, then Scan 2's *Copy Test* tab shows the same page, and a checked copy of the database lies outside the repository.
- Given this story's commits, when `git diff main --stat` is read, then nothing under `src/`, `tests/`, `pyproject.toml`, `uv.lock`, `Dockerfile` or `.github/` changed, and `uv run pytest` with `CI=true` still passes.

## Implementation Notes

- Run in this session without a helper, as in Story 5.3: the work is running the app and writing up, and the AI answers for the numbers itself.
- **Plan first, and pushed.** Commit 995722c (the decisions and the reporting rule, 30 November 12:19) and 38645c7 (one sentence of the AI's cut from the decision log on Edvard's word) were pushed before the app was started. GitHub's own time for the push is its CI run 46411197858 of 38645c7, created 2026-11-30 11:38:36 UTC (12:38:36 Norwegian time). The app was first started at 12:38:46.
- **Before the first run:** `instance/live.db` was on schema version 7. The first start converted it to version 10 in about 70 seconds (1.1 GB to 2.3 GB). After it, `../G44-tokle-data/check_readme_live_scan.py` found every number of Story 5.3's README section unchanged (no miss), and both Scans read "Finished · no Copy Test".
- **Trial (Scan 1, 10 Wallets, no Passers), run by the AI, 30 November 2026 12:40:10 to 12:42:01:** the button's card said "up to about 500 price requests ... under 5 minutes"; the job made 546 requests in 1 minute 51 seconds (4.9 a second), did not stop, and every window came from the old one-minute route (1,952 windows, 91,890 points). 5 of the 10 Wallets were priced (the others have fewer than 10 tested bets after the date): 500 sampled bets of their 2,072. Priced: 498 at 1 minute, 487 at 5, 463 at 30 (2, 13 and 37 left out). The page: *Not enough data*, "No Passer has enough priced bets after the Cut-off Date.", Copy Pool 5, Passers in it 0, 1 Pool Wallet not fully read, no table rows. Only counts were read; no Wallet's follower number.
- **The estimate was exceeded:** "up to about 500" against 546 made. The estimate assumes 50 requests per Scan Wallet; the trial needed 109 per priced Wallet. So "up to about 10,000" for Scan 2 is not a ceiling.
- **The check script** `../G44-tokle-data/check_readme_copy_test.py` was written before Scan 2's Copy Test was started. It reads the stored Copy Test read-only, formats the numbers with the app's own phrases, and compares them with the page and the README. With `--near-close` (app stopped) it draws the Copy Samples again with the app's functions, asserts that they give the stored counts and sums, and counts the buys just before a close by decision 6. The AI's choice inside that decision, made before any result: the count is given for the Passers and for the whole Copy Pool, out of the bets priced at 5 minutes. Tried on the trial Scan (`--scan 1`): its recomputation equals the stored rows for all 5 Wallets, and 118 of their 487 bets priced at 5 minutes are such buys (24%).
- **The Copy Test of Scan 2, the result: started by Edvard in his own terminal, 30 November 2026 12:47:41, finished 13:14:23, 1,602 seconds = 26 minutes 42 seconds, one job, no stop.** The bar counted 8,240 price requests (it counts the ones already stored as done, so the trial's are in it). Every window came from the old route (23,350 windows and 1,006,974 points stored in all).
  - 112 of the 200 Wallets priced (9 Passers, 103 others with at least 10 tested bets after the date); 8,464 sampled bets of their 41,268; priced 8,421 / 8,180 / 7,834 at 1 / 5 / 30 minutes, left out 43 / 284 / 630.
  - **The check, as stored:** Copy Pool 110, Passers in it 7, Pool Wallets not fully read 6, 16 of the Passers' 614 Markets shared, score (the Passers' average Follower Return at 5 minutes) 0.1995, 10,000 groups drawn, 17 at or above, Copy p-value 18/10,001 = 0.0018. That is the outcome "under 5%" of the reporting rule, taken by the app's own line (Copy p-value below 0.05), so the README uses that sentence unchanged, with N = 16 and M = 614.
  - **The table:** nine rows, in the README as the script printed them; each was found on the page of the running app, and so were the card's figures, the shared-Markets sentence and the left-out line ("3 positions left out at 1 min, 20 at 5 min, 27 at 30 min: no recorded price.").
- **Edvard's check when the run was finished** ("one row says nothing priced all the way across, check why"): two rows read "priced 0 of 0", and neither is a fault. 0xbf5b…23ca has no activity at all after the Cut-off Date (the last row of its before part is 19 June 2025). 0x4344…caef has 35 sells and 5 conversions after it and no buy; `core/positions.py` leaves out every bet in a Market of a negative-risk event with a CONVERSION row ("split or merged"), so it has 0 tested bets after the date (277 before, 277 whole). They are the 2 Wallets the Hold-up Test counts as dropped. The README explains both rows; that explains why a row is empty and does not pick out a result, which is what the rule's "no row commented on alone" is there to stop. Put to Edvard at the hand-over.
- **Buys just before a close (decision 6):** 115 of the Passers' 612 bets priced at 5 minutes (18.8%), 1,275 of 8,180 in the whole Copy Pool (15.6%). The script's recomputation with the app's own functions equals the stored counts and Follower PnL for all 112 Wallets. It was run while Edvard's app was running and idle: opening the store on a file already on the current layout writes nothing (`_prepare_schema` returns at once).
- **Kept:** `../G44-tokle-data/live-scan-200-copy-test-2026-11-30.db`, made with SQLite's backup while the app was open, 2,274,160,640 bytes, `quick_check` ok, row counts of 13 tables equal to the source, SHA-256 `535f93f743bb9df7ee43b5781eece30a09e06b9b6f12454c608f1172f648b3ac` in the file beside it, set read-only. The older kept copy (without the Copy Test, schema version 7) was not opened for writing.
- **The check script was extended after the run** with the run facts the README states (who was priced, sampled bets, time, the Pool's make-up, the two empty rows): the README wording did not exist before. Its near-close rule and its table and check parts were written before the run.
- **Limits the plan did not foresee:** the trial's prices were reused by the result run, as Story 5.3's trial parts were (no number depends on which run fetched a price); the bar's request count for the result therefore includes requests the trial made.
- **Reflection notes:** three dated bullets (30 November) in `../IBE160-kursfiler/refleksjon-notater.md`, outside the repository: the result and why it is not a verdict; the estimate that was exceeded and the fallback that had no code; what Edvard steered himself. The reflection report (part 2 of the exam) is still to be written.
- **Edvard's answers at the hand-over (2026-11-30, "1a 2a 3a 4 yes, app is stopped", each the AI's recommendation)** to the four points the review left to him: the README keeps its explanation of the two empty rows (rejected: bare rows); it gets one limit saying that how far the 30.1% applies at this Scan's level of shared Markets was not measured (rejected: leaving it out); the button's estimate gets the README sentence and an open issue line (rejected: a fix in the app the day before the freeze); Story 6.6 and Epic 6 are set to `done` in this pull request. The first of these is a reading of the locked rule "no row ... commented on alone", made by him: the rule stops picking out results, and the README says the explanation was written after the run.
- **Acceptance 2, the restart:** after Edvard had stopped his app, the AI started it again. *Your Scans* lists both Scans as "Finished" (no longer "Finished · no Copy Test"), and the check script, run against the page of the restarted app with `--near-close`, passes all 45 checks with no miss. The AI then stopped the app.

## Spec Change Log

## Review Triage Log

Pass 1 (2026-11-30): three reviewers (blind hunter BH, edge case hunter EC, verification gap VG) on the diff of README and plan files; the spec went to EC alone, as the claims. 26 findings (BH 14, EC 8, VG 0 gaps and 4 other findings). No reviewer found a wrong number: EC and BH each compared the README's table and check numbers with the stored Scan (EC on the kept copy, BH on `instance/live.db`), and VG checked that the section's numbers agree with each other. 0 bad spec. 20 patched (some in part), 2 rejected in part, 4 points taken to Edvard (in EC8/BH3, BH4, BH7, BH11); his answers are in the Implementation Notes: keep the explanation of the empty rows, add the "not measured" limit, a README sentence for the estimate, and `done` in this pull request.

| # | Finding | Verdict | Evidence / route |
|---|---------|---------|------------------|
| VG-O1 | PRD §6.1 still says "the README says so, with this reason" for a reason the README no longer gives | medium | True. Patch: the clause reworded, the pointer moved to the sentence that holds today |
| VG-O2 | README line 189: the Copy Test "needed 8,240 price requests" in 27 minutes reads as 5.14 a second | low | True: 8,240 is the bar's count and includes prices the trial stored. Patch: "the progress bar counted 8,240 prices" |
| VG-O3 | README line 230 says the button shows how many requests it starts "at most"; the new section says the estimate is not a ceiling | medium | True: 546 made against "up to about 500". Patch: README line 230. The app's own text ("up to about") is code and stays; see BH7 |
| VG-O4 | `epics.md` and the memlog give the CI run's time (12:38:36) as the push time | low | True: the reflog has the push at 12:38:33. Patch: `epics.md`; the memlog is append-only and got a correction entry |
| EC1 | Same as VG-O3 | medium | Patched with it |
| EC2 | Same as VG-O2 | low | Patched with it |
| EC3 | `epics.md` says the estimate fault is listed in `issues.md`; no such entry | medium | True when reviewed: the entry is written with the session log, before the commit |
| EC4 | `sprint-status.yaml`: the comments on Epics 7 and 8 still read as if stage 3 should now start | low | True. Patch: both comments say it stays parked (30 November) |
| EC5 | Same as VG-O1 | medium | Patched with it |
| EC6 | SM-5 reads as fully met while its "reflection report" half is open | low | True. Patch: SM-5 and `epics.md` say the reflection report is still to be written; the reflection notes task is done and ticked |
| EC7 | "priced 96 of 713" beside "its bets after the date reached the cap of 2,000" | medium | True, both counts are right: 2,000 positions read (the cap), 713 of them tested bets. Patch: the bullet says what each counts; the check script asserts both |
| EC8 | The README comments on single rows after the numbers were read, against the rule "no row ... commented on alone" | medium | True. Patched in part: the range line (−0.5% to 42.1%) is removed; the "not fully read" tag sits in the row, as on the page; the README now says which parts were fixed before the run and which were written after. The explanation of the two empty rows stays in the draft and is Edvard's to keep or cut |
| BH1 | "Stage 2 done" is said flatly, but §6.1 calls 2c done when the checks of FR-18a to FR-18c pass, and one fails | medium | True (§6.1, SM-4). Patch: the README status line, PRD §0 and §6.1, `epics.md` and the decision log name the exception; the decision log corrects "meets the words of that rule" |
| BH2 | The FR-18c fallback was never built, and the PRD still states it as a live requirement | medium | True. Patch: a dated note at FR-18c, a clause in §0, one sentence in the README. Rejected: rewording Story 6.6's second acceptance line, which is a condition that did not occur and whose story text says the pool has no code |
| BH3 | Same as EC8, plus: no answer from Edvard is recorded | medium | Patched with EC8; his answer is recorded when he gives it |
| BH4 | The fixed sentence puts 30.1% (all bets shared) beside "16 of 614" and leaves the reader to guess how they relate | medium | True: the planted Scans share every Market; with unrelated Passers the planted rate was 5.3%; nothing in between was measured. Any sentence about it is interpretation written after the result: taken to Edvard |
| BH5 | Follower PnL and own Real PnL are not like for like; in four cells the late follower beats the Wallet | medium | True: `follow` gives the follower the shares held at resolution, `own_pnl` is the Wallet's Real PnL on those bets, sells included, and each delay prices its own set. Patch: a bullet under "How to read a row". Rejected: per-delay priced counts in the table, which the rule fixes as the page shows it |
| BH6 | Same as EC7 | medium | Patched with it |
| BH7 | The button's estimate: README line 230, the missing issue entry, the bar's count, and no recorded choice by Edvard under the Ask First rule | medium | The first three: patched (VG-O3, EC3, VG-O2). The choice between a README sentence and a fix is his: taken to Edvard with the AI's recommendation (the sentence; the fix changes app text and four tests the day before the freeze) |
| BH8 | PRD §6.1 contradicts the README; SM-5 keeps old wording that belongs in the decision log | low | Patch: VG-O1; SM-5's earlier wording moved to the decision log, word for word. Kept: the four dated statuses of the stage 3 line, each a decision with its date |
| BH9 | Same as EC6 | low | Patched with it |
| BH10 | The proof of order is worded three ways and hard to check | medium | True. Patch: the README gives the push time from the PC's record, links GitHub's test run, says that everything after the push is the PC's clock, and names the job start times stored with the Scan |
| BH11 | `sprint-status.yaml` half-updated: 6-6 `review` and epic-6 `in-progress` beside "stage 2 done" | low | The comments: patched (EC4). The two statuses follow the workflow (`done` after the merge); whether to set them in this PR, since no branch follows, is put to Edvard |
| BH12 | Several README figures have no source a reader can open | medium | True. Patch: the script's printed output is in the AI log, and the README points to it and to this spec for the checksum. Not committed: the script and the database (Edvard, Story 5.3: no export in the repository) |
| BH13 | Wording made stale by "done" | low | Patch: "Stories 6.2 to 6.6"; the status line names the failing check beside "done"; the section *The Copy Test so far* is now *How the Copy Test works* (the AI first rejected the rename as touching nine places; counted, it was the heading and one pointer) |
| BH14 | The diff leaves out the spec and the AI log; the AI log has placeholders; no pytest after the README edit | false | The spec went to EC as the claims file and the AI log was an unfinished draft when the diff was made; it is filled before the commit. The suite was running when the diff was made: 2,041 passed |

## Verification

**Outcome (2026-11-30):**
- `git diff main --stat -- src tests pyproject.toml uv.lock Dockerfile .github`: empty.
- `uv run pytest` with `CI=true`: 2,041 passed, 4 deselected, 472 s (2,041 before this story). Run before the review; the review changed only text, and the three test files that read the README or the Copy Test page pass after it (193 passed).
- The check script after the review, with the page of the running app and `--near-close`: 45 checks, no miss.
- Acceptance 2 (the Copy Test is still there after a restart): checked after Edvard stopped his app, see the last Implementation Note.

**Commands:**
- `git diff main --stat -- src tests pyproject.toml uv.lock Dockerfile .github` -- expected: empty.
- `uv run pytest` with `CI=true` -- expected: all pass, none skipped (2,041 before this story).
- `python -I ../G44-tokle-data/check_readme_copy_test.py .` -- expected: no MISS.

**Manual checks:**
- The README's table against `/scans/2/copy-test` in the running app, cell by cell.
