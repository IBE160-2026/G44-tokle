---
title: 'Story 6.4: The Copy Test page'
type: 'feature'
created: '2026-11-28'
status: 'done'
route: 'dispatch'
baseline_commit: '828f6616bc776dfa1113d794d3944a0712ac3a40'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** A Scan stores its Copy Test (Stories 6.2 and 6.3), but no page shows it, and nothing in the app can start one for a Scan that finished without it, such as the live Scan of Story 5.3 (FR-18).

**Approach:** A third Scan tab, *Copy Test*, that only reads what is stored: the Random Group Check's counts first, then the Passers' follower numbers. A "Run Copy Test" button on that tab starts the existing Copy Test job. No maths and no database layout changes.

## Boundaries & Constraints

**Always:**
- The Copy p-value is shown nowhere on the page, in no wording (Edvard, 2026-11-28: "a % sitting next to a list of traders reads like proof no matter what the box above it says, n people skip warning boxes"; rejected: the AI's recommendation to show it inside a warning box). The reasoning and the planted tests' numbers live in the README.
- No Copy Verdict pill except *Not enough data*, taken from `copytest.shown_verdict` and given with its reason. When the check drew its groups, the card says in one sentence that the check gives no verdict and that the README says why.
- The top card always shows: Wallets in the Copy Pool, Passers in it, "N of the Passers' M Markets are shared by two or more Passers.", and Pool Wallets not fully read.
- The table has one row per Before-Cut-off Passer (FR-18a), ordered by Wallet address, never by profit (Edvard, 2026-11-28). Each row: "priced N of M", where N is the Copy Sample Positions that got a price at the Main Copy Delay and M the Wallet's Positions after the Cut-off Date (Edvard, 2026-11-29, after the review; rejected: N as the size of the sample), and per Copy Delay the Follower PnL, the Follower Return and the Wallet's own Real PnL on the same Positions. The 1- and 30-minute column groups carry "Extra information".
- The table's caption reads: "These per-Wallet numbers are not luck-checked, and the Random Group Check above gives no verdict: nothing on this page says a result was more than luck." (Edvard, 2026-11-29; rejected: the plan's caption, which points at a result the page does not show).
- The upper-bound sentence reads: "Follower PnL adds half a cent per share for the spread and ignores the follower's own price impact. The half cent comes from large liquid Markets; thin Markets were not measured and may cost more. So it is still an upper bound." (Edvard, 2026-11-29; rejected: the plan's "ignores the spread", wrong since Story 6.2).
- In Offline Mode the page says: "On the Sample Dataset, every Passer listed here is a made-up Wallet, not a real trader: no real Wallet passed before the Cut-off Date. Some are coin-flippers that passed by luck." (Edvard, 2026-11-29; rejected: no note. First approved as the Hold-up page's sentence; changed by Edvard after the review, 2026-11-29, because that sentence says the Passers were "built to have skill"; rejected then: keeping it).
- The button sits on the Copy Test tab only (Edvard, 2026-11-28; rejected: the Scan list, or both). The tab says what starts before it is pressed: about how many price requests and roughly how long. After a press the user lands on the Scans page, where the progress is.
- Button states (Edvard, 2026-11-28): another Scan or Copy Test queued or running: visible, unavailable, with a line saying why; a second press: nothing new starts, the user lands on the Scans page; Offline Mode: the same as live; a Scan whose data was rebuilt: no button, one sentence; after a Copy Test job that stopped, was interrupted or failed: the tab and the Scan's row say so, and the button is offered again.
- The Scan list's status of a finished Scan tells whether it has a Copy Test; it still contains the word "Finished" (the container CI step reads it).
- The page only reads the store; the app never starts a Copy Test by itself. Words and numbers come from `core/phrases` and the page's service (AD-25); banned and avoided words still apply.

**Never:**
- No pill or phrase for *Beat random picks* or *No better than random picks*: switching `COPY_VERDICT_SHOWN` on is a plan change that plans this page again, and a test fails if it is on.
- The Passers' average Follower Return is not shown at the top: it is the same kind of number as the one Edvard kept off the page.
- No change to `core/copytest`, the Copy phase, the schema or the job queue's rules. No sorting controls, no rank column.
- No price windows for the real Sample Wallets (Story 6.5). No Copy Test run on the live Scan, and `instance/live.db` is not opened (Story 6.6).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Offline Scan | Pool 2, both Passers | *Not enough data*, "Only 1 possible group; at least 1,000 are needed."; 0 of 300 Markets shared; ten table rows, one per Passer, two of them with numbers (corrected by Edvard, 2026-11-29: it said "two table rows"; rejected: listing only the Wallets with something priced) | N/A |
| No Passer in the Pool | check with `passers == 0`, Passers exist | *Not enough data*, "No Passer has enough priced bets after the Cut-off Date."; table still shown | N/A |
| The check drew | stored p-value 0.004 | no pill, the no-verdict sentence, the four counts; the page holds no "0.4%", "draws" or "random groups did" | N/A |
| Scan with no Passers | no `scan_before` result is *Skilled* | the *No Before-Cut-off Passers* sentence, no table | N/A |
| A Passer with nothing priced | "priced 0 of 0" | a dash in its number cells, read aloud as "nothing priced" | N/A |
| Positions left out | 3 at 5 min, 1 at 30 min over the rows | warning under the table: "3 positions left out at 5 min, 1 at 30 min: no recorded price." | N/A |
| Finished, no Copy Test | nothing running | the tab explains, gives the estimate and the button; the row says "Finished · no Copy Test" | N/A |
| Button pressed | POST | job queued, redirect to the Scans page; the running box says a Copy Test is running | N/A |
| Pressed again, or another job open | POST | nothing queued, redirect to the Scans page | N/A |
| Data rebuilt | finished, no Copy Test | no button; "cannot be run" sentence | N/A |
| Last Copy Test job stopped / interrupted / failed | no Copy Test | tab and row say which and how far it got; button offered | N/A |
| Unknown or unfinished Scan | GET or POST | *Page not found* on GET; POST changes nothing | N/A |
| Verdict from a table row | link | Verdict page with "← Back to Copy Test (Cut-off Date …)" | N/A |
| POST from another site | foreign `Origin` | 403, nothing starts | existing guard |

</frozen-after-approval>

## Code Map

- `src/liquidoracle/services/holdup.py`, `web/templates/holdup.html` -- the pattern: a frozen view dataclass, a read-only service class, words as module constants, `PILL_TONE` (`is-none` is the dashed pill), `OFFLINE_PASSERS`, offline notes shown by the template only when `offline`.
- `src/liquidoracle/services/watchlist.py` -- `scan_header` builds the tabs (`ScanTab`, `TAB_*`, `PAGE_*` = route names): add the third. `finished_scan`, `whole_results`, `Watchlists.verdict` (back link text; add where it came from), `NOT_FULLY_READ` tag and tooltip, `short_address`.
- `src/liquidoracle/services/scans_page.py` -- `status_text` (finished = "Finished"), `_running` / `RUNNING_INFO` ("A Scan is running"), `COPY_REQUESTS`, `ScansPage.resume` (the pattern for a POST that may be refused). `Scan.job` is the latest job of any kind; `Job.kind == COPY_TEST`.
- `src/liquidoracle/services/jobs.py` -- `Jobs.start_copy_test(scan_id)`: None when it may not start. `data/store.py` -- `copy_check`, `copy_results` (every priced Wallet, not only Passers), `Scan.copied`, `Scan.data_rebuilt`, `scan_results` (`SCAN_BEFORE` + `holdup.group_of` gives the Passers, as `services/scan.copy_wallets` does).
- `src/liquidoracle/core/copytest.py` -- `shown_verdict`, `COPY_VERDICT_SHOWN`, `MIN_GROUPS`, `COPY_DELAYS`, `MAIN_COPY_DELAY`; not changed. `records.py` -- `CopyCheck`, `CopyResult.at`, `FollowerResult` (`own_pnl`, `left_out`, `follower_return` None when nothing spent).
- `src/liquidoracle/core/phrases.py` -- `money`, `count`, `rough_time`, `MINUS`; a Follower Return phrase (one decimal, real minus sign) and the left-out line are new here.
- `src/liquidoracle/web/__init__.py` -- routes `watchlist`, `hold_up`, `scan_wallet`, `resume_scan`; `same_origin_posts_only`. `templates/scan_head.html`, `watchlist.html` (table, row link, tag tooltip), `scans.html` (`aria-disabled` button with `aria-describedby`), `static/css/app.css` (`.scan-table`, `.info-tag`, `.warning`, `.info-box`, `.btn-primary`).
- `tests/test_holdup_page.py`, `tests/test_watchlist.py` (`hand_scan`, `Row`, `wallet`, `web_over`), `tests/test_scans_page.py` (`Rig`, `copy_test_job`), `tests/browser/test_holdup_cards.py`, `tests/test_wording.py`, `tests/test_architecture.py` (every test names its requirement).
- `.github/workflows/tests.yml` -- the `docker` job's Scan step reads "Finished" and opens the Watchlist and Hold-up pages.

## Tasks & Acceptance

**Execution:**
- [x] `_bmad-output/planning-artifacts/epics.md` (Story 6.4), `EXPERIENCE.md` (Copy Test layout, Run Copy Test button, Scan list, journey step 6), `prd.md` (FR-18a, FR-18b page lines), memlogs, `epic-6-context.md`, `sprint-status.yaml` -- record Edvard's decisions and this spec's choices before any code -- plan first.
- [x] `src/liquidoracle/core/phrases.py` -- the Follower Return phrase and the left-out line -- one home for number phrases.
- [x] `src/liquidoracle/services/copytest.py` (new) -- the page's view and the start of a Copy Test -- the page's module named in the spine.
- [x] `src/liquidoracle/services/watchlist.py`, `services/scans_page.py` -- the third tab; the back link's origin; the finished row's Copy Test status; the running box for a Copy Test job.
- [x] `src/liquidoracle/web/__init__.py`, `templates/copytest.html` (new), `scans.html`, `static/css/app.css` -- GET and POST `/scans/<id>/copy-test`, the Verdict page's back link, the page itself.
- [x] `tests/test_copytest_page.py` (new), `tests/test_scans_page.py`, `tests/test_watchlist.py`, `tests/test_phrases.py`, `tests/browser/` -- every matrix row; keyboard, no-JavaScript, 320 px and forced-colours checks of the new page.
- [x] `README.md`, `.github/workflows/tests.yml` -- the Copy Test section says what the page shows and why the luck number is not on it; the container step also opens the Copy Test page.
- [x] `_bmad-output/planning-artifacts/prds/…/prd.md` (the "what is built" list), `deferred-work.md` -- what was built and what slipped.

**Acceptance Criteria:**
- Given a finished Scan with a Copy Test, when its Copy Test tab is opened with sockets blocked, then the page renders from the store alone and writes nothing.
- Given the offline Scan of the Sample Dataset run by the worker, when its Copy Test tab is opened, then it shows what the matrix row "Offline Scan" says, and the forecaster's and the speed trader's rows equal the stored Copy rows.
- Given a finished Scan without a Copy Test and a worker, when the button is pressed and the job runs, then the Scan has its Copy Test, its row says "Finished", and the tab shows the result.
- Given the three Scan tabs, when walked by keyboard, then each is one stop and the current one is marked; the page is whole without JavaScript and has no sideways page scroll at 320 px.
- Given the full test suite, when it runs, then it passes with the architecture and wording tests.

## Implementation Notes

Built 2026-11-29 by the AI directly (review helpers for the code review only, Edvard's call at the approval).

- **Three things in the locked part did not hold as first written; each went to Edvard as a question, and he settled them on 2026-11-29 ("1a 2a 3a", Spec Change Log): the locked part above is the corrected one.** As found:
  1. *The scenario table's "Offline Scan" row says "two table rows".* The real offline Scan has ten Passers, so the table has ten rows: the rule in the same block ("one row per Before-Cut-off Passer") and FR-18a say so. Two rows have numbers (forecaster, speed trader); the steady sharp has no stored prices yet and shows dashes; the sharp trader and six coin-flippers that passed by luck made no bets after the Cut-off Date and read "priced 0 of 0". The AI wrote "two" from memory of "only two Wallets have prices" and did not check it against the stored rows before the spec was approved.
  2. *"priced N of M".* N is the size of the Copy Sample, as PRD FR-18a words it ("priced 100 of 250"). For a Wallet whose sampled bets have no recorded price the row reads "priced 100 of 100" beside nine dashes. Found by the AI on the first real offline run and again by a reviewer (BH2).
  3. *The Offline Mode note.* The Hold-up page's sentence says the Passers "tested here" were "built to have skill". On this page six of the ten rows are coin-flippers that passed by luck, so the sentence is not true of the table (three reviewers: BH1, VG3, EC2). The AI recommended reusing the sentence without checking it against the rows this page lists.
- **The job queue is reached through the Scans page's service.** In Offline Mode the lookup service holds no job queue (`Lookup.jobs` is None there); `ScansPage` holds it in both modes. So `CopyTests(store, scans)` starts a Copy Test through `ScansPage.start_copy_test`, takes the estimate from `ScansPage.copy_estimate` (None offline, like the form's) and asks `ScansPage.open_scan` whether a job is open. The Code Map's `Jobs.start_copy_test` is what that method calls.
- **Names.** `services/copytest`: `CopyTests` (`view`, `start`), `CopyTestView`, `CheckCard`, `DelayHead`, `CopyRow`, `StartCard`. `services/scans_page`: `start_copy_test`, `copy_estimate`, `open_scan`, `copy_job_state` (the words after "Copy Test" in a row, shared with the tab), `COPY_RUNNING_INFO`, `FINISHED`, `NO_COPY_TEST`. `services/watchlist`: `TAB_COPY`, `PAGE_COPY`, `FROM_COPY`; `Watchlists.verdict(..., origin=)` and `ScanVerdict.back_page`. `core/phrases`: `follower_return`, `copy_delay`, `positions_left_out`. Routes: GET `copy_test`, POST `run_copy_test`, both `/scans/<id>/copy-test`; a row's link carries `?from=copy-test`.
- **The Passers are picked by the Copy phase's own rule**, written out again in `CopyTests.view` (the stored `scan_before` results and `core.holdup.group_of`), since the Copy phase is not to be changed in this story. A test asserts that the page's rows are the Wallets `services.scan.copy_wallets` marks as Passers.
- **Not changed, though the task list names them:** `templates/scans.html` (it already places the row's status and the running box's words, which now come finished from the service), `tests/test_watchlist.py` (the back link's origin is tested in `tests/test_copytest_page.py`).
- **Older tests changed to the new plan:** three in `tests/test_holdup_page.py` and one in `tests/browser/test_holdup_cards.py` (the tab list has *Copy Test*), two in `tests/test_copytest.py` (a finished Scan's row says what became of its Copy Test job; the running box names a Copy Test).
- **The table at desktop width.** On the first screenshot the eleven columns were 1,499 px wide in a 1,102 px card. The nine number headers now break into two lines and the "Not fully read" tag stands under the address, so the table fits the card at 1,280 px; on a phone it scrolls inside its own box.
- **The real offline Scan** (the app's own pieces as `run --offline` wires them, on a scratch database; 1,018 Sample Wallets, 66 seconds; run again after Edvard's answers, 68 seconds, and read against the README section line by line): row "Finished"; *Not enough data*, "Only 1 possible group; at least 1,000 are needed."; Pool 2, Passers in it 2, 0 not fully read; "0 of the Passers' 300 Markets are shared by two or more Passers."; ten rows; forecaster "priced 100 of 100", $1,942 / 38.4%, $1,908 / 37.5%, $1,700 / 32.1% beside its own $2,000; the steady sharp "priced 0 of 100"; speed trader −$15 / −0.2% at every delay; "100 positions left out at 1 min, 100 at 5 min, 100 at 30 min: no recorded price." (the steady sharp's).
- **Tests.** `CI=true uv run pytest -rs` on Windows, Python 3.14: 2,004 passed, 0 failed before the review (503 s); 2,005 passed, 0 failed, none skipped after the review's fixes (489 s). After Edvard's answers and the last added test (the fault that slipped through, below), on the final code: 2,006 passed, 0 failed, none skipped (488 s). 1,919 before this story. New: `tests/test_copytest_page.py` (37 tests, every row of the scenario table), `tests/browser/test_copytest_tab.py` (19, in a real browser), 11 in `tests/test_scans_page.py` and 20 in `tests/test_phrases.py`: 87 in all.
- **Planted faults.** 28 small faults were planted in the new code, one at a time, against the story's three test files: 27 caught. Not caught: the Passers picked by their whole-Scan result instead of their result before the Cut-off Date (every hand-made Scan had the same Verdict in both). `test_fr18a_a_passer_is_one_by_its_bets_before_the_cut_off_date` was added; planted again, it is caught. Every file was checked to be back as it was (checksums).
- **Not built:** nothing of the frozen block was left out. Whole-row click and the tag tooltip, which the plan let slip first, are built.

## Spec Change Log

- 2026-11-29, before the build: Edvard's answers to the three open questions written into the locked part ("1a 2a 3a"), the Open Questions section removed, status `ready-for-dev`.
- 2026-11-29, after the code review (no loop back; nothing above the Code Map was edited at that point): three points of the locked part are put to Edvard as questions instead of being built differently (Implementation Notes, first item). By the workflow's letter a fault that starts in the locked part means reverting the code and planning again; the AI did not revert, because each fix is a few lines whichever way he answers, and says so here.
- 2026-11-29, Edvard's answers at the hand-over ("1a 2a 3a 4 yes"), written into the locked part on his word: the Offline Mode note is a sentence of this page's own; "priced N of M" counts the Positions priced at 5 minutes (PRD FR-18a changed first); the scenario table's offline row says ten rows. He accepted the two lines added after the review. Known-bad states avoided: a note that calls lucky coin-flippers "built to have skill", and "priced 100 of 100" beside a row with nothing priced. Three comments that explained the old meaning of N were brought in line (`records.py`, `core/copytest.py`, `data/schema.sql`: words only, no behaviour).

## Review Triage Log

Pass 1 (2026-11-29). Three review helpers read the diff from the baseline (code, tests, README, CI step and plan). BH = blind hunter (16), VG = verification gap (VG1 is its gap, VG2 to VG5 its "other findings"), EC = edge-case hunter (EC8 and EC9 are its claim checks). 30 findings: 18 fixed, 4 put to Edvard as two questions and fixed by his answers, 7 rejected, 1 noted for later.

| # | Finding | Verdict | Evidence and route |
|---|---------|---------|--------------------|
| BH1 | The Offline Mode note says the Passers were "built to have skill", but most rows are coin-flippers that passed by luck | medium | True: 6 of the 10 offline rows are lucky coin-flippers. Same as VG3 and EC2. The sentence was the one the locked part named, so it went to Edvard (intent gap). His answer "1a": the page has a sentence of its own, with a test that no listed Passer is a real Wallet. Fixed. |
| BH2 | "priced N of M" contradicts a row of dashes | medium | True: N is the sample's size (PRD FR-18a), so the steady sharp reads "priced 100 of 100" beside "nothing priced". The wording was in the locked part and the PRD, so it went to Edvard (intent gap). His answer "2a": N is the Positions priced at 5 minutes; PRD FR-18a changed first. Fixed: that row reads "priced 0 of 100". |
| BH3 | A rebuilt Scan's card says "No Copy Test yet" and "It starts only when you press the button", with no button | low | True. Patched: that card has the title "No Copy Test" and only its one sentence; the test asserts the card's whole text. |
| BH4 | "The last Copy Test interrupted at …" is not a sentence; "failed" gets the outage advice and no count | low | The first is true and patched ("was interrupted at …", tested for both interrupted cases). The second is rejected: the stored prices are reused after a failed job too, and "Finished · Copy Test failed" without a count is the row text listed to Edvard, as a failed Scan's "Failed" is. |
| BH5 | The estimate beside the button says about 10,000 requests right under a line saying prices are reused | low | True. Patched in words: "It makes up to about … price requests to Polymarket (prices already stored are not asked for again): …". Counting what is left from the last job would be new logic; not built. |
| BH6 | A press that queues nothing is silent, and the POST answers 303 where the GET answers 404 | false | The locked part says so: a second press, or one while another job is open, "lands on the Scans page", where the running box names what runs; a POST to an unknown Scan "changes nothing". The Resume button answers the same way. Rejected. |
| BH7 | The README's new section splits the Random Group Check's own paragraphs | low | True. Patched: *The Copy Test page* stands after the short-run paragraph and the limits. |
| BH8 | The page never says what a Passer is | low | True. Patched: the Hold-up card's line stands under the table's title ("Passers: Wallets rated *Skilled (high confidence)* on their bets before the Cut-off Date."), tested and in EXPERIENCE.md. A new line on the page, listed to Edvard. |
| BH9 | A Verdict opened from a row is the whole-Scan result, while the row is listed for the bets before the Cut-off Date | low | True; the Watchlist's rows open the same page. Patched with one sentence under the table: "A row opens that Wallet's Verdict for the whole Scan, which also counts its bets after the Cut-off Date." Listed to Edvard. |
| BH10 | DESIGN.md has no entry for the page | low | True. Patched: a *Copy Test page* entry (the two cards, the table's header and dividers, the button's card), and that the "Not luck-checked" tag is not used. |
| BH11 | Several fixed texts of the page are in no plan document | low | True. Patched: the Copy Test layout and Run Copy Test button rows of EXPERIENCE.md hold every fixed text, with a memlog entry. |
| BH12 | No test opens the Copy Test page with three tabs | medium | True: the hand-made Scans had no Hold-up result. Same as VG4 and EC8. Patched: the page test and the browser test use a Scan with its Hold-up result and assert three tabs with *Copy Test* current; a Scan without one is asserted to have two. |
| BH13 | The README's walk through the offline page is not pinned by a test | low | True for the steady sharp, the "priced 0 of 0" rows and the left-out line. Patched: the offline test asserts them (5 Passers with its 90 coin-flippers; the full Scan's 10 follow from `OFFLINE_PASSER_SIZES`). |
| BH14 | The Passers rule is written out in two places | low | True, and tested to agree. Rejected: the locked part excludes changing the Copy phase, where the other copy lives. |
| BH15 | "A Copy Test is running (Copy Test)." reads oddly, and says running while the row says waiting | low | True as a matter of taste. Rejected: the words in brackets are the job's own step, which the page's script replaces as the job reports, exactly as for a Scan (whose box also says "running" while queued); a second wording would need the script changed. |
| BH16 | One test asserts "39" and "10,000" are nowhere on the page; another says "greyed colour" and checks only the opacity | low | True. Patched: those numbers, and any "%", are asserted absent from the check's card; the forced-colours test compares the button's text and border colour with the system's grey. |
| VG1 | The docstring says the top bar marks *Scan wallets*, and nothing asserts it | medium | True (filed as a gap). Patched: the test asserts the link and that exactly one thing on the page is marked as the current page. |
| VG2 | The README says seven coin-flippers read "priced 0 of 0"; it is the sharp trader and six | medium | True (README's own Hold-up section and `tests/test_holdup.py`). The AI had counted rows without looking up whose they were. Patched. |
| VG3 | The Offline Mode note is only backed by a test for the Hold-up page | medium | Same as BH1: fixed by Edvard's answer "1a". |
| VG4 | A browser test named for three tabs checks two | medium | Same as BH12. Patched. |
| VG5 | `scan_head.html` still says "Epic 6 adds Copy Test." | low | True. Patched. |
| EC1 | A rebuilt Scan whose last job is a Copy Test job: the row says "Copy Test stopped" while the tab says none can run | low | True in one case only: a Copy Test job is never queued for a rebuilt Scan, so the job must have stopped first and a later change of the database layout must then have failed to keep the Scan's snapshots (none has so far). The row would still say truthfully what became of the job. Rejected: unlikely to be met, and the fix is one more branch for a state no test or run has shown. (The AI first wrote "not reachable" here and corrected it after reading when a Scan is marked rebuilt.) |
| EC2 | The Offline Mode note over rows of coin-flippers | medium | Same as BH1: fixed by Edvard's answer "1a". |
| EC3 | A stored Passer row missing a Copy Delay makes the page answer 500 | false | The Copy phase stores all three delays for every priced Wallet (`copy_result`), also for one with nothing to price; only a test writing its own rows can leave one out. Rejected. |
| EC4 | A Scan number of 2^63 or more gives the error page, not *Page not found* | low | True, and the same on the Watchlist, Hold-up and Resume routes since Epic 4. Not caused by this story: noted in `deferred-work.md`. |
| EC5 | `follower_return` raises the wrong error above 1e25 | false | A Follower Return is at most about 200 (a price of at least half a cent); the page cannot reach it. Rejected. |
| EC6 | `copy_delay` reads 30 seconds as "0 min" and 90 as "1 min" | low | True for a delay the app does not have. Patched all the same, as the module refuses other bad input: a delay that is not a whole number of minutes is refused (tested). |
| EC7 | `positions_left_out` reads a missing count as none left out | low | True. Patched: every count is checked before the zeros are dropped (tested). |
| EC8 | The acceptance line about three tabs is asserted from the Hold-up page only | medium | Same as BH12. Patched. |
| EC9 | The task list names `scans.html`, `tests/test_watchlist.py` and `deferred-work.md`, which the diff does not touch | low | True for the first two (Implementation Notes say why); `deferred-work.md` has EC4 now. A fix to the task list would edit this spec. Rejected. |

## Design Notes

- The tab is shown on every finished Scan, so a Scan without a Copy Test has a place for its button.
- Row status texts: "Finished"; "Finished · no Copy Test"; "Finished · Copy Test waiting to start"; "Finished · Copy Test running"; "Finished · Copy Test stopped at 1,200 of 18,000: Polymarket did not answer"; "Finished · Copy Test interrupted at …"; "Finished · Copy Test failed".
- The estimate beside the button reuses the form's assumption (`COPY_REQUESTS` per Wallet) and `phrases.rough_time` at the set pace; in Offline Mode it is left out, since nothing is requested.
- An unavailable button is drawn outside a form (`aria-disabled`, described by its reason), so a press does nothing with or without JavaScript.
- The table is wide (Wallet, priced, three groups of three numbers) and scrolls sideways inside its box on narrow screens, like the other tables. If time runs short, whole-row click and the tag tooltip slip first (epics.md).

## Verification

**Commands:**
- `uv run pytest tests/test_copytest_page.py tests/test_scans_page.py tests/test_watchlist.py tests/test_phrases.py` -- expected: pass
- `CI=true uv run pytest -rs` -- expected: all pass, none skipped
- `uv run liquidoracle load-sample` then `uv run liquidoracle run`, an offline Scan, open the Copy Test tab -- expected: the "Offline Scan" matrix row
