# AI session log, 2026-12-12: the last tidy-up before the repository locks (text only)

- **Tool**: Claude Code (model Claude Fable 5.2) in the VS Code extension. No BMAD build skill: nothing is built, see section 2.
- **Student**: Edvard Tokle (G44).
- **What this covers**: branch `last-tidy-up`, made from `main` (e6e0013, PR #56). The repository locks on 15 December. The code has been frozen since 1 December, so this session changes text only: the open-points list, the plan documents, the README and one document under `docs/`.
- **Result**:
  - The 49 open points in `.logs/edvard-tokle/issues.md` are sorted and closed, each with a note saying what really happened ("not done" where it was not done, "not explained" for 7 lines about earlier CI failures, closed after this branch's own CI run).
  - Found on the way: Polymarket has retired the price route the live Copy Test used. The README, the PRD and the architecture now say so, with what was checked and what was not.
  - The PRD was read from top to bottom next to the app. Nine places were out of date and are corrected, each with its date; the rest matched.
  - The README has a new section, *Known small faults*.
  - Nothing under `src/` or `tests/` changed. Tests: 2,041 passed, the same number as before.

## 1. The prompts

Edvard: "hey, read the handoff first. were doin the last tidy up of the repo now, only text, no code. whats left on it n what would u start with?"

The AI read its handoff note and the open-points list and answered with six groups of work and a recommendation: start with the open-points list, because the other fixes fall out of it. It asked two things. His answers: the reflection report is not handed in yet, so the PRD should say it "is handed in separately"; and the teacher's `technology.md` in the architecture folder (about another project, on `main` since 12 November) is left alone, which was also the AI's recommendation.

Edvard then set two rules for the list: "just dont mark anything as done if we never did it, n put the ones that need a real call from me at the top".

## 2. No spec for this one

Nothing is built, so there is no BMAD spec. The project rule still holds: where the plan and the app differ, the plan is corrected, with a dated note and a memlog entry (three memlogs got entries: PRD, architecture, UX).

## 3. Checking the 49 lines

The AI did not take the list's word for anything. Each line was checked against the code, the README, git or GitHub before it got a proposed fate. Examples:

- "Set values for the two row caps" (open since 5 November) was done long ago and never ticked off: 150,000 and 15,000, both in the code and the README.
- "Merge with a normal merge commit" was checked on the merge itself (e6e0013 has two parents, and both commits the README cites are in `main`).
- Seven "known limit" lines were each found in the README before being called that.
- "Share the after part's CLOSED pages" (Story 4.3) could not be found done in the Scan code, so it is closed as not done, and the note says the AI searched and did not read every line.

## 4. What the check found: the price route is retired

While listing the CI runs, the AI saw that the daily price-route check had failed on 10 December and passed again on 11 December. The check only reports a change once, so one red run means the answer changed. The AI asked the route once on 12 December: HTTP 410, "CLOB price history has been retired".

It then asked the app's own client for one price window (the check's hour on 1 July 2025; one read-only request, no database). The client did what the architecture's AD-24 says: it left the old route and asked the replacement, which gave 0 points.

What that means, and what the documents now say:

- The Copy Test of 30 November stands as it was run and reported.
- A new live Scan with a Cut-off Date that far back has no prices for its Copy Test.
- The plan's fallback (a captured pool of 50 Wallets) has no code that reads it, and no code is changed after the freeze.
- Offline, the Copy Test reads the Sample Dataset's committed prices and is not affected.
- Not checked: no new live Copy Test was run to see what the page shows.

This is the case the plan prepared for in October (capture prices early, check the route daily). The daily check did its job; nobody had looked at its red run for two days.

## 5. Six questions, and Edvard's answers

The AI put six points at the top of the draft, each with a recommendation. Edvard: "1 yes, 2b, 3 yes, 4a, 5 leave, 6 leave, groups ok."

| # | Question | AI's recommendation | Edvard |
|---|---|---|---|
| 1 | The retired price route | A dated note in the README and the PRD | Yes |
| 2 | The teacher's two reflection questions from the PRD feedback | (a) a short answer in the report | **(b): closed without an answer in the repository** |
| 3 | Four small faults a reader can run into, not in the README | One short README block | Yes |
| 4 | Own Fees on shares later sold: never decided | (a) one README sentence | (a) |
| 5 | Docker Desktop on Windows and macOS never tried | Leave, the README says so | Leave |
| 6 | The architecture's deployment diagram shows one way to start | Leave | Leave |

On point 2 he chose against the AI's recommendation. The reflection report is handed in separately and is not part of this repository.

He added one task the AI had not planned: "when u get to the plan fixes read the whole prd next to the app too, the copy test bit n the top wallets part feel a bit old. show me before u commit".

## 6. The PRD next to the app

The AI read all of the PRD and compared its page texts and rules with the templates and the code. Edvard's two hunches were right:

- **The Copy Test part**: the PRD still said one-minute prices exist from mid-2023 (§9 Q3) and that they "may stop being available" (FR-12). Both now carry the December note, with FR-18c.
- **The top-Wallets part**: §2.2 said "There is no "top wallets" list; the user asks about one wallet at a time", a line written for stage 1 that the Scan made untrue. FR-16 said nothing about what "the top Wallets" came to on real data: only 258 of 599 shortlisted Wallets had any profit, and the Wallet with the highest estimate fell outside the 200 because it could not be read in full. Both are in now, with the README's numbers.

Also corrected: FR-3 (a conversion leaves out its whole negative-risk event, his decision of 21 November, open since Story 2.7), the luck line's wording below 100 Wallets (his decision of 26 November, never written into the PRD), a note that the Copy Test page gives the spread's limit without the two measured figures, and SM-5.

Found matching, so not touched: the texts of FR-1, FR-8 to FR-11, FR-14 and FR-16 to FR-18, the page addresses, and the Watchlist's order.

In the other plan documents: `epics.md` gave two page addresses without the Scan number, and its Epic 7 and Epic 8 chapters still read "The user sees …" with no word that they were never built. EXPERIENCE.md marked stage 3 only as "S3", and one question settled in October still read as open. The architecture's diagrams and folder tree still showed the language model. All are marked now. `docs/accessibility-check.md` got a short stage 2 section that names the four browser test files and says plainly that the 12-item checklist was not walked on those pages.

## 7. Checks

- Full test suite after the edits (some tests read these documents): 2,041 passed, 4 deselected, none failed (469 s, Windows 11). The same count as before the session.
- `git diff main --stat -- src tests pyproject.toml uv.lock Dockerfile .github` is empty.
- CI on the pushed branch: runs 48956942540 (push) and 48957333465 (pull request) of d6b1b29, 9 of 9 jobs green on the first try in both (six test jobs, the README commands job and the two Docker jobs).

## 8. Commits

The AI showed Edvard a summary of every change, with three things to look at: what was and was not checked about the retired route, the wording of the line about the teacher's two questions, and the one PRD line (§2.2) that was reworded instead of getting a note. Edvard: "yeah looks good, commit n push".

| Commit | What |
|---|---|
| a0ee05b | Plan: the PRD read against the app, the retired price route, stage 3 marks in `epics.md`, the architecture and EXPERIENCE.md, the decision log and three memlogs |
| 0f69078 | README: the retired price route, and *Known small faults* |
| f6c7049 | Docs: the accessibility check names the stage 2 pages' browser tests |
| e247f76 | This log |
| d6b1b29 | Session log and the open-points list (42 closed) |
| (after CI, shown to Edvard first) | The last 7 lines closed as "not explained" or "not confirmed", and the CI result written into the logs |

Each was staged by exact path. The two untracked `validation-report.html` files stay out.

## 9. What the AI got wrong or left open

- **Its first list of what was left was written before checking.** It did not have the price route on it. The check in section 3 found it.
- **One of its own requests went to the wrong host** (the replacement route lives on another host than the old one), so a 404 it got meant nothing. The app's own client, asked afterwards, settled it.
- **A first wording about the teacher's two questions claimed more than the AI had checked.** It was reworded to what the repository itself shows.
- **It appended text with the wrong line endings** to one document and corrected it before anything was committed.
- **Never explained:** 7 lines about earlier CI failures and single local failures whose cause was not found (the CI logs need a sign-in). The AI left them open until this branch's CI run was in, then closed them as "ikke forklart" or "ikke bekreftet", not as fixed. The list now has no open line.
- **Its first closing note for those 7 lines was wrong for two of them and too strong for all.** It said "the failing test was never identified" on two lines where the tests had been found and rewritten, and "every test run since 30 November has been green", though one run that day had a macOS job cancelled. The AI caught both when it printed the lines for Edvard, before anything was committed.
- **Not done, by Edvard's decisions or the freeze:** everything listed as "ikke gjort" in the open-points list, among them the Random Group Check's change for shared Markets, the fallback pool's code, and the favicon ring.
