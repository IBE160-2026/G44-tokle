# AI session log, 2026-12-12: a picture behind the start page (the one exception to the code freeze)

- **Tool**: Claude Code (model Claude Fable 5.2) in the VS Code extension. No BMAD build skill: this is one small change outside the stories, see section 2.
- **Student**: Edvard Tokle (G44).
- **What this covers**: branch `homepage-background`, made from `main` (5ba19e3, PR #58). The code has been frozen since 1 December and the repository locks on 15 December. Edvard made one exception: a still picture behind the Lookup page (the start page).
- **Result**:
  - The Lookup page has a picture of an oracle standing in the sea behind it, a night picture in the dark theme and a day picture in the light theme. No other page has one.
  - The plan was changed first: a new requirement, UX-DR16a, in `epics.md`, with the rules in `DESIGN.md` and `EXPERIENCE.md`.
  - Code: one class in one template and 29 lines of CSS. No Python, no JavaScript, no change to any Verdict, number or text.
  - Tests: 20 new cases (1 page test, 19 in a real browser). The full suite: 2,061 passed, 4 deselected, none failed (2,041 before).
  - The AI's first plan for the size was wrong and was replaced after measuring (section 4).

## 1. The prompts

Edvard: "i know we stopped changing code but im making one exception, i made a background for the homepage in chatgpt, a greek oracle standing in the sea. ... just a still picture. tell me how youd do it before u change anything"

The AI read the Lookup page's template and stylesheet and answered with a plan and four questions, each with a recommendation. It changed nothing. It also said where the picture bends the design rules: `DESIGN.md` says "no gradients" and that the logo always stands in one colour on a plain surface, and the picture has the logo glowing on top of the oracle's staff.

The picture was not in the project folder, as the first message said. The AI said so and asked. Edvard then pointed to a folder outside the repository with three files: the night picture, a day picture he had made for the light theme, and an image of how he wanted the page to look.

His answer to the plan: "they swap with the theme. the day ones a big png so shrink it like the night one. 3a n 4a. make sure u see the whole staff with the logo on a normal laptop screen, n that its never behind the words in a smaller window. show me before u commit"

## 2. No story for this one

All stories of the plan were built by 30 November. This change is not a story, so there is no BMAD spec. The project rule still holds: nothing in the code without a basis in the plan, and the plan changes first. So:

- `epics.md` has a new requirement, **UX-DR16a**, next to UX-DR16 (the Lookup page), dated and marked as the exception to the freeze.
- `DESIGN.md` has a paragraph under *Brand & Style* and a component entry, *Lookup page picture*, with the size rules. The three places where the picture departs from the file are named there: the logo inside a picture, the one fade, and a lower limit that is not one of the three breakpoints.
- `EXPERIENCE.md` has a row in *Component Patterns* and a sentence under *Responsive & Platform*.
- The UX memlog has two entries: Edvard's decisions, and the AI's own choices.
- The image of how the page should look is kept with the other reference images: `imports/round-4-lookup-picture/lookup-goal.webp`.

## 3. Four questions, and Edvard's answers

| # | Question | AI's recommendation | Edvard |
|---|---|---|---|
| 1 | Are these the right picture files? | (asked, because the file was not where he said) | Pointed to the right folder, with a day picture added |
| 2 | The light theme: the night picture is dark | (a) picture in the dark theme only | **Neither option: a day picture in the light theme, the two swap with the theme** |
| 3 | Small windows: the oracle would end up behind the text | (a) no picture below 900 px | (a) |
| 4 | The address card | (a) solid, as today | (a) (his own reference image has it see-through) |

On point 2 he went against the recommendation and had already made the day picture. He added two demands of his own, quoted in section 1: the whole staff with the logo must show on a normal laptop screen, and the oracle must never be behind the words in a smaller window. Most of the work came from those two.

## 4. The AI's first plan did not survive measuring

The first plan said: the picture fills the window under the top bar, pinned to the bottom right. The AI tried it in Chrome at the page sizes of common laptop screens before writing anything final.

- **Filling the window cuts the picture.** The pictures are 16:9. Under the browser's own bars and the app's top bar, the page area of a 1366 × 768 or 1536 × 864 laptop is much wider than that (about 2.3 to 1). A picture that fills it loses a quarter of its height: either the ring with the logo at the top, or the sea at the bottom. Edvard's reference image hides this because it is drawn for a tall 3:2 window.
- **So the size follows three rules, and the smallest wins.** (1) By the window's height: everything from the ring down to the sea shows under the top bar. (2) By the window's width: the head, staff and ring stay 24 px to the right of the text column. (3) In a low window: the open hand, which reaches in under the text column, stays below the address card. Where the picture then does not reach the window's left edge, its left edge fades into the page.
- **Rule 3 came from looking.** In the first try, at 1366 × 650 the oracle's hand was hidden behind the address card. That is not "behind the words", but it looked wrong, so the AI added the rule.
- **Blending, wrong twice.** To hide the picture's upper edge the AI first let the picture blend with the page colour by "screen" (dark) and "multiply" (light). Reading the pixel values of the screenshots showed both left a visible edge: the day sky came out 9 steps darker than the page. The fix: in the dark theme the sky takes the page's colour only where it is darker (lighten); the day sky already matches the page within 2 steps and is drawn as it is.
- **The limit is 1000 px, not the 900 px Edvard chose.** Rule 2 makes the oracle smaller as the window narrows. At 900 px it would be 159 px tall. The AI set the limit at 1000 px (280 px tall) and told him; he kept it (section 9).
- **The pinned picture.** In Offline Mode the page is long (the Sample Wallets list). A picture at the bottom of the page would be out of sight when the page opens, so it is pinned to the window and the cards scroll over it. The Sample Wallets card lies over the oracle's lower left; the head, staff and ring stay clear.

What the first message promised and what it became: "about ten lines" of CSS became 29 (15 of them rules, the rest comments), and the line in `base.html` was not needed.

## 5. The pictures

- `home-night.webp`: Edvard's file, unchanged (154,644 bytes, 1672 × 941 px).
- `home-day.webp`: his 1.7 MB PNG (1671 × 941 px) converted with ffmpeg to WebP at quality 90: 146,224 bytes, close to the night picture's size, as he asked. The AI looked at a crop of the ring and the face before and after and saw no difference. Quality 80 (85 kB) also looked the same in that crop; quality 90 was chosen because he asked for "like the night one".
- Both are AI-generated images (ChatGPT), made by Edvard. The README says so.

## 6. Tests

- `tests/test_web.py` › `test_ux_dr16a_lookup_page_picture`: only the Lookup page is marked for the picture; the stylesheet draws it from 1000 px, with the right file per theme, and not in forced colours; both files are served by the app, are WebP and are under 200 kB.
- `tests/browser/test_pages.py`, three tests, 19 cases, in Chrome: on four laptop page sizes, in both themes, the ring starts under the top bar and the staff is seen down to the water; on ten window sizes from 1000 × 700 px the head is right of the text column and the hand is below the address card; no picture at 999 px, in forced colours, or on a Verdict page. The tests work out where the oracle is from the size the browser draws the picture at and from five points measured on the picture files.
- **Planted breaks**, each run once and then put back: rule 2 made too wide (5 cases failed), rule 3 removed (4), rule 1 made too tall (3), the picture shown from 900 px (2), the day picture removed (5), the picture kept in forced colours (2). Every break failed at least one test.
- **Contrast** of the three texts that stand on the picture (eyebrow, title, lede), measured by a script outside the repository at 15 window sizes: the light theme is at least 5.64:1 at every pixel; the dark theme is at least 8.06:1 away from the stars. On a star's own pixel (fewer than 1 in 1,000 of the pixels behind a text) it is below the limit. `docs/accessibility-check.md` has the table and says this is a judgement, not a pass.
- The full suite, run once after the last change to the code and the tests: 2,061 passed, 4 deselected, none failed (486 s). That is the 2,041 from before plus the 20 new cases. The checklist tests of `docs/accessibility-check.md` are part of it.

## 7. Not done, not checked

- No browser other than Chrome was tried. The edge fade and the blending use CSS that current Firefox and Safari support as far as the AI knows; that was not looked up or tested here.
- A window with a visible scroll bar was not tested (the test browser has none). By arithmetic it takes about 8 of the 24 px between the head and the text column.
- With an error under the address field the card is about 30 px taller and can cover the fingertips in a low window. Left as it is.
- On a computer whose serif font is wider, the lede may take three lines, with the same small effect.
- In Offline Mode the Sample Wallets card covers the oracle's hand and part of the robe. That follows from Edvard's choice of solid cards.
- The night picture has a faint dotted pattern in its sky, from the image generator. It is his picture and was not edited.

## 8. Slips by the AI in this session

- The first plan's "fill the window" sizing, described above.
- Screen and multiply blending, described above. Found by reading pixel values, not by eye: in the small preview the two versions looked the same.
- A first draft of the new page test had an assertion that could never fail (it searched a list of whole class strings for the word "lookup"). The AI removed it before the first run and kept the real check beside it.
- The accessibility note first said the browser tests had 15 cases. They have 19.

## 9. Edvard's answer after seeing it

The AI showed him the page, screenshots at laptop sizes and a summary before any commit, with the three places where it had gone another way than he said: the 1000 px limit, the picture not filling the window, and the smaller oracle on a small laptop (with a screenshot of the bigger one, hand behind the address card, to compare).

Edvard: "looks sick, keep the 1000 n keep the smaller one on the small laptop. close that point in the list, then commit n push."

So both of the AI's choices stand, now as his decisions. `DESIGN.md` and the UX memlog say so, and the open line about the limit is closed.

The other open line said that the picture was tried in Chrome only, and not in a window with a visible scroll bar. After the push the AI told him it was still open. Edvard: "close it as a known limit, n put the test result in the log in the same commit." It is closed as a known limit, not as done: nothing more was tried. `docs/accessibility-check.md` keeps the sentence under *Not checked*.

## 10. Commits

Made after Edvard's "commit n push", each staged by exact path, the plan first:

| Commit | What |
|---|---|
| 99b9c71 | Plan: UX-DR16a in `epics.md`, `DESIGN.md`, `EXPERIENCE.md`, the UX memlog, his reference image |
| c43b291 | The Lookup page: the class, the CSS, the two pictures, the tests |
| 94a09f4 | README and the accessibility note |
| 836b45c | This log |
| 73de467 | The session log and the open-points list |
| (this commit) | The CI result below, and the last open line closed as a known limit |

## 11. The CI run

The branch was pushed at 73de467. GitHub Actions run 48974933514 (the push run) ended "success" on its first attempt, with all nine jobs green, read job by job from GitHub's API: the six test jobs (Windows, macOS and Linux, each with Python 3.12 and 3.14), the README commands job, and the two Docker jobs (x86 and ARM), which build the image with the two new pictures in it. The browser tests run in the six test jobs, so the 19 new browser cases passed in Chrome on all three systems.

Not in this log: the run of this last commit, and the pull request's own run. Only text changes after 73de467.
