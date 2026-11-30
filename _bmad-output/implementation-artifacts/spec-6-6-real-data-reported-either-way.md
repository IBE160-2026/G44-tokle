---
title: 'Story 6.6: Real data, reported either way'
type: 'chore'
created: '2026-11-30'
status: 'in-progress'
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
- [ ] `epics.md`, PRD memlog and decision log, `sprint-status.yaml`, this spec -- the decisions and 6-6 `in-progress`, committed and pushed before any run -- the rule is on record first
- [ ] `instance/live.db` -- start the app, read the button's estimate, run the Copy Test of Scan 1 (the AI) and then of Scan 2 (Edvard); note start, end, requests, stops -- the run itself
- [ ] `../G44-tokle-data/check_readme_copy_test.py` -- read the stored Copy Test read-only, compare with the page and later with the README; count the buys just before a close by decision 6 -- numbers copied, not typed
- [ ] `README.md` -- new section with the table, the check's numbers, the fixed sentence and the limits; the lines listed in the Code Map brought up to date -- SM-5, NFR-13
- [ ] `../G44-tokle-data/` -- a copy of the database with the Copy Test, with a SHA-256 file -- the result is kept
- [ ] `prd.md` (§0, SM-5, §6.1), `epics.md`, `sprint-status.yaml`, `epic-6-context.md` -- how it went -- plan stays current
- [ ] `../IBE160-kursfiler/refleksjon-notater.md` -- the result and what the run taught -- the story's acceptance line

**Acceptance Criteria:**
- Given the app online and the old route at one-minute, when the Copy Test of Scan 2 has finished, then the README states each Passer's row, the check's numbers with the no-verdict sentence, the shared-Markets count, the Scan size, Markets used and Wallets not fully read, as the app stored them.
- Given the finished Copy Test, when the app is started again, then Scan 2's *Copy Test* tab shows the same page, and a checked copy of the database lies outside the repository.
- Given this story's commits, when `git diff main --stat` is read, then nothing under `src/`, `tests/`, `pyproject.toml`, `uv.lock`, `Dockerfile` or `.github/` changed, and `uv run pytest` with `CI=true` still passes.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `git diff main --stat -- src tests pyproject.toml uv.lock Dockerfile .github` -- expected: empty.
- `uv run pytest` with `CI=true` -- expected: all pass, none skipped (2,041 before this story).
- `python -I ../G44-tokle-data/check_readme_copy_test.py .` -- expected: no MISS.

**Manual checks:**
- The README's table against `/scans/2/copy-test` in the running app, cell by cell.
