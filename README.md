# LiquidOracle

A local web app that tells whether a Polymarket wallet's results show **skill or luck**. It compares the wallet's real profit with 10,000 replays of pure luck and says how often a trader with no edge would do as well.

The app only reads public data. It never places orders, holds keys or touches a wallet's funds, and it is not financial advice.

Course project in **IBE160 Programmering med KI** at Høgskolen i Molde, autumn 2026. Group G44: Edvard Tokle.

> **Status: stage 1 done (25 November 2026), and stage 2 done with one known exception (30 November 2026): the Copy Test's luck check fails one of its own planted checks, so the Copy Test gives no verdict.** Every stage 1 feature works, offline and live. Of stage 2, the Scan and the Hold-up Test work offline on the Sample Dataset, and the Hold-up Test has been run on a live Scan of 200 real Wallets (27 November 2026, after a 10-Wallet trial; result under *The Hold-up Test on a live Scan* below); the Copy Test has its page (29 November 2026): a finished Scan's *Copy Test* tab shows what a late follower of each passing Wallet would have made, and a Scan that finished without a Copy Test gets one from a *Run Copy Test* button. Offline it prices the two made-up Wallets built for it and, since 30 November 2026, four of the real Sample Wallets from recorded prices. Its luck check failed one of its own planted checks, so the page gives no verdict and no luck number. The Copy Test was run on that live Scan of 200 real Wallets on 30 November 2026; what it showed, and why it is not a verdict, is under *The Copy Test on a live Scan* (plan: [`_bmad-output/planning-artifacts/epics.md`](_bmad-output/planning-artifacts/epics.md)). **Stage 3 is parked and not built** (what it was and why: below the stage 2 list). All tests pass.
>
> **Note, 12 December 2026:** Polymarket has retired the price route that the live Copy Test used. The result reported below stands, but a new live Copy Test for a date that far back can no longer get its prices (see the end of *The Copy Test on a live Scan*). Offline, everything works as before.
>
> **Note, 12 December 2026 (2):** one change was made to the app after the code freeze of 1 December: the picture behind the start page, at Edvard's request. It changes how that one page looks and nothing else: no Verdict, number or text (plan: UX-DR16a in `epics.md` and `DESIGN.md`; log: [`docs/ai-logs/2026-12-12-homepage-picture.md`](docs/ai-logs/2026-12-12-homepage-picture.md)).

What stage 1 does (FR-1 to FR-14 in the PRD):

- Look up a Wallet by address, with plain errors for a bad address or one with no Polymarket history (FR-1).
- Fetch its public data from Polymarket, store it and reuse it for 24 hours, and offer the stored data when Polymarket does not answer (FR-2).
- Turn its trades into bets, leaving out the ones the test cannot judge and saying why (FR-3), and work out its Real PnL (FR-4).
- Replay its resolved bets 10,000 times with no edge to get the odds (FR-5), and give a Verdict, or *Not enough data* below 30 resolved bets (FR-6, FR-10), the same every time for the same data and Seed (FR-7).
- Show it on a Verdict card (FR-8) with the luck chart and its text alternative (FR-9) and the honesty notes, "What this test can't see" (FR-11).
- Run with no network in Offline Mode (FR-14) on the committed Sample Dataset: 10 real Polymarket Wallets (FR-12) and the Synthetic Wallets, made-up Wallets whose right answers are known (FR-13).
- Work in the dark or light theme, by keyboard, without JavaScript, and on screens from 320 px wide.

Stage 2 (FR-16, FR-17 and the Copy Test, FR-18):

- **Scan** (FR-16): *Scan wallets* in the top bar starts a Scan of the top Wallets by profit made before a Cut-off Date you choose, shows its progress, and can resume one that was stopped.
- **Watchlist** (FR-16): when a Scan has finished, its number in the Watchlist column of *Your Scans* opens its Watchlist: the Wallets rated *Skilled (high confidence)*, sorted by p-value, and how many would pass by luck alone. Click a Wallet there to see its Verdict for that Scan.
- **Hold-up Test** (FR-17): next to the Watchlist, a finished Scan has a *Hold-up Test* tab. It tests the Wallets that passed before the Cut-off Date again, as one group, on the bets they made after it, beside a Comparison Group of the Wallets that did not pass. What it shows on the Sample Dataset, and what that can and cannot tell you, is under *The Hold-up Test on the Sample Dataset* below. What it showed on a live Scan of 200 real Wallets is under *The Hold-up Test on a live Scan*.
- **In Offline Mode**, *Start Scan* scans the Sample Dataset with its Cut-off Date, 1 July 2025. It takes about a minute and puts at least the sharp trader, steady sharp, forecaster and speed trader on the Watchlist, next to the few coin-flippers that pass by luck alone (Story 4.6). It also scans 8 of the 10 real Wallets, found through the same Markets they were first picked from (Story 4.7); 0xd218e4 and 0x63d43b are left out, see *Where the real Sample Wallets come from*.
- **Copy Test** (FR-18, Stories 6.2 to 6.6): as its last step a Scan works out what a follower would have made by copying each Wallet's buys 1, 5 or 30 minutes late, on the bets made after the Cut-off Date, and then checks the Wallets that passed, as a group, against random groups from the same Scan. A finished Scan's third tab, *Copy Test*, shows the numbers for each Wallet that passed. Offline, the Sample Dataset has recorded prices for the forecaster, the speed trader and four real Wallets. The group check gives no verdict, and its luck number is left off the page on purpose. What the page shows, why, and where its limits are is under *How the Copy Test works* below. What it showed on the live Scan of 200 real Wallets is under *The Copy Test on a live Scan*.

Stage 3 (FR-15 and FR-19 to FR-24) is **parked and not built**:

- What it would have added: a Verdict per Domain (politics, sports, crypto, macro), so you see where a Wallet's edge is; Flags for likely bots and market makers; and a short plain-language Explanation of each Verdict, written by a language model or, with no key, by templates.
- Why it is not there: the plan's rule (5 November 2026) was that stage 3 is dropped if stage 1 is not done by 20 November. On that day stage 1 was not done (it was finished on 25 November), so Edvard parked stage 3: kept in the plan, and picked back up only if all of stage 2, the Copy Test included, was done before the code freeze on 1 December. The last piece of stage 2, the Copy Test on a live Scan of real Wallets, was run on 30 November, the day before the freeze. That was too late to build and test any of stage 3, so it stays parked (Edvard, 30 November 2026). The decisions are in the PRD, section 6.1, and its [decision log](_bmad-output/planning-artifacts/prds/prd-LiquidOracle-2026-10-12/decision-log.md) (20 and 30 November 2026).
- What exists of it: the Domain definitions and 50 Markets labelled by hand (`sample_data/hand_labels/`), and the `ANTHROPIC_API_KEY` setting, which the app reads and nothing uses. The app has no language model and calls none, so it needs no key.

How the success metrics were checked: [`docs/stage-1-check.md`](docs/stage-1-check.md). The accessibility check: [`docs/accessibility-check.md`](docs/accessibility-check.md).

## Prerequisites

- **uv 0.13 or newer**. uv installs the right Python (3.12 or newer) and all packages by itself, so you don't need Python installed first.
  - Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
  - macOS and Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
  - Check it with `uv --version`. If it's older than 0.13, run `uv self update`.
- **git**, to clone the repository.
- **Google Chrome or Microsoft Edge**, only for the browser tests (see *Tests*). The app itself works in any modern browser.
- **Docker**, only if you would rather not install uv: see *Or run it in Docker* below. Then you need neither uv nor Python.

## Install and run

```sh
git clone https://github.com/IBE160-2026/G44-tokle.git
cd G44-tokle
```

Then the three commands, from the repository folder:

```sh
uv sync
uv run liquidoracle load-sample
uv run liquidoracle run --offline
```

1. `uv sync` installs Python and the packages.
2. `uv run liquidoracle load-sample` loads the Sample Dataset into the database `instance/offline.db` (about 110 MB, never committed). It regenerates the 1,000 coin-flipper Wallets in `instance/synthetic/coin-flippers/`, then loads them, the other Synthetic Wallets and the 10 real Wallets (1,018 in all). It takes about 20 to 40 seconds. It always writes `instance/offline.db`, never the live database, and running it again replaces each Wallet's stored data. It also forgets the Sample Dataset prices an earlier offline Copy Test stored, so a Scan started afterwards reads them from the files again. After pulling a newer version, run it again and start a new Scan: the Sample Dataset itself can change (on 30 November 2026 it gained recorded prices for four real Wallets), and a Scan that had already finished keeps the numbers it stored. If the app says the Sample Dataset is not loaded, a change to the database layout has emptied `instance/offline.db`, and the same command fills it again.
3. `uv run liquidoracle run --offline` starts the app in Offline Mode: sample data only, no network.

Then open **http://127.0.0.1:8044** in your browser. Under *Sample Wallets*, the *Real Wallets* group lists 10 real Polymarket Wallets by short address; click one to see its Verdict card (what each one shows, and why, is in [`docs/real-wallets.md`](docs/real-wallets.md)). Under *Synthetic Wallets*, pick **Sharp trader**: its Verdict card says *Skilled (high confidence)*. The thin wallet shows *Not enough data*, and a coin-flipper shows *No evidence of skill*. The list shows one of the 1,000 coin-flippers; to check another, open any file in `instance/synthetic/coin-flippers/`, copy the value after `"address":` (0x and 40 characters) and paste it into the address field. Stop the app with `Ctrl+C`.

The app starts in the dark theme. The round button at the top right switches to the light theme and back, and the browser remembers your pick. Every page also works without JavaScript. The app has six small JavaScript files, in `src/liquidoracle/web/static/js/`:

- `theme.js`: the light and dark theme button.
- `copy-address.js`: the copy button next to the address on a Verdict page. It shows "Copied" for 2 seconds; if the browser refuses, it says so and selects the address, so you can press Ctrl+C (⌘C on a Mac). Without it, the button is not shown and you select the address yourself.
- `chart.js`: lets you explore the luck chart on a Verdict page. Point at a bar, or step through the bars with the arrow keys, to see its range and how many replays ended there; point at the blue *This Wallet* line, or Tab to it, to light up the replays that did as well or better. Click it or press Enter to keep that highlight on; click again or press Esc to clear it. The first time the chart comes into view, the bars grow in (not when your system is set to reduce motion). Without it, the chart and the sentence under it show the same result, just without the pointing.
- `progress.js`: while a live lookup fetches, it asks the app once a second whether the fetch is done, then shows the result in place and moves the keyboard focus to its heading. Without it, the page has a "Reload this page" link instead.
- `scans.js`: on the Scans page, it updates the rough time estimate as you change the Number of Wallets, shows the "very few bets" warning as soon as you pick a recent Cut-off Date, and, while a Scan runs, moves the progress bar and counts in the tab title ("84/200 · Scan · LiquidOracle") once a second, telling a screen reader at most every 10%. Without it, the warning shows after you press "Start Scan" (press it again to start), and you reload the page to see how far a Scan got.
- `tag-tip.js`: on a Watchlist, Esc hides the "Not fully read" tag's explanation while you point at or focus the tag. Without it, the explanation still shows on hover and focus, and a screen reader reads it with the tag.

The start page has a still picture behind it: an oracle standing in the sea, a night picture in the dark theme and a day picture in the light theme. It shows in a window at least 1000 px wide, it stays clear of the text, and the page works the same without it. Edvard made both pictures with ChatGPT, so they are AI-generated images. They are two files in the app (`src/liquidoracle/web/static/img/`, about 150 kB each); nothing is loaded from the internet.

The app runs only on your own computer (it listens on 127.0.0.1, not on the network).

### Or run it in Docker

A second way to start the app, for a computer that has Docker and no uv (Story 9.1 in the plan). You need Docker (Docker Desktop on Windows and macOS, Docker Engine on Linux) and git. Clone the repository as above, then, from the repository folder:

```sh
docker build -t liquidoracle .
docker run --rm -p 127.0.0.1:8044:8080 liquidoracle
```

1. `docker build -t liquidoracle .` makes an image with Python 3.14, the packages from `uv.lock` and the app, and loads the Sample Dataset into it. It needs the internet and took about 40 seconds on the author's PC; the image is about 750 MB.
2. `docker run --rm -p 127.0.0.1:8044:8080 liquidoracle` starts the app in Offline Mode: sample data only.

Then open **http://127.0.0.1:8044**, as above. Stop the app with `Ctrl+C`. If that does not stop it, run `docker ps` in another terminal to see the container's id, then `docker stop <id>`. Every start is the same: the Sample Dataset is already in the image, and `--rm` removes the container when it stops, together with any Scan you ran in it.

- **Another port:** change the first number. `-p 127.0.0.1:9000:8080` serves the app on http://127.0.0.1:9000. The app's own start line in the terminal still says 8044, and its `--port` flag must not be used here. Keep the `127.0.0.1:` in front: with it, Docker opens the port on your own computer only; without it (`-p 8044:8080`), other computers on your network can open the app's pages, and a script on one of them could start a Scan.
- **Keeping your Scans:** add `-v liquidoracle-data:/app/instance` before the last `liquidoracle`. The databases then live in a Docker volume named `liquidoracle-data` and are still there at the next start. The volume is filled from the image only the first time, so after you build a newer image it still holds the old Sample Dataset. If the app then says the Sample Dataset is not loaded, run `docker run --rm -v liquidoracle-data:/app/instance liquidoracle load-sample` (this is the container's form of the `uv run liquidoracle load-sample` the app's message names). `docker volume rm liquidoracle-data` deletes the volume.
- **Live lookups:** `docker run --rm -p 127.0.0.1:8044:8080 liquidoracle run` starts the app without `--offline` (see *Live lookups* below). Add the volume line too, or what the app fetched is gone when the container stops.
- **Clock:** in the container the pages show times in UTC. Add `-e TZ=Europe/Oslo` (or your own time zone) before the last `liquidoracle` to get local time. A Sample Wallet's "Data stored" line shows when the image was built.
- **Settings:** the image holds no `.env`. The Seed and Offline Mode have flags, which go after `run`: `docker run --rm -p 127.0.0.1:8044:8080 liquidoracle run --offline --seed 7`. The other settings (see *Settings and keys*) have no flag; for those, give the container your own `.env` by adding `-v "$PWD/.env:/app/.env:ro"` before the last `liquidoracle` (in Windows cmd, write the folder's full path instead of `$PWD`). Leave `PORT` out of that file.

How it works: the app listens on 127.0.0.1 only, inside the container too, where Docker's published port cannot reach it. So a small forwarder in the container (socat, on port 8080) passes each connection on to the app. That makes the `-p` part of the command the thing that decides who can reach the app: as written above, only programs on your own computer can, and also other containers on the same Docker network, if you run any. The image is built from a list of what may go in ([`.dockerignore`](.dockerignore)): only `src/`, `sample_data/` and four files from the top folder, so a `.env`, a database in `instance/` or the git history never ends up in it. The app runs as a user that is not root. Each line of the [`Dockerfile`](Dockerfile) says why it is there.

What was tried, and what was not: the image was built with no cache, from a clean copy of the repository and from a Windows checkout, and started on Linux only: with Docker Engine 29.1 inside WSL on the author's PC (28 November 2026), where every line above was checked, and by a CI job on every push, on an x86 and on an ARM processor (see *Tests*). Docker Desktop on Windows and macOS was not tried. A newer Mac has an ARM processor: the image for it is built and started by the CI job on ARM Linux, not on a Mac. Stopping with `Ctrl+C` was checked by sending the same signal from a script, not by a key press. The tests run with uv, not in the container.

### Live lookups

```sh
uv run liquidoracle run
```

Without `--offline` the app reads Polymarket's public data (no key, no account, read-only, at most 5 requests a second). Paste a Wallet address: the one shown on the Wallet's Polymarket profile page, 0x and 40 characters. The page says "Checking 0x…" while a background thread fetches the Wallet's latest 2,000 resolved bets; that takes a few seconds for a small Wallet and can take a minute for a very large one. Then the Verdict card appears.

Live data is stored in `instance/live.db` (never committed). Looking up the same Wallet again within 24 hours uses the stored data and makes no network call; the card's "Data stored …" line says when it was fetched. If Polymarket does not answer, the page says so and offers the Wallet's older stored data, if there is any. An address that never traded on Polymarket gets "No Polymarket history found".

After an update of the app, the first start may convert `instance/live.db` to a new layout and say so in the terminal. Stored Scans are kept. With a large Scan in the file this takes about a minute per GB, and the file can end up about twice as large, because the kept data is copied; if the conversion cannot finish (a full disk, say), the file is left as it was.

### Where the real Sample Wallets come from

The 10 real Wallets in `sample_data/real/` were built by one command from a raw capture of Polymarket's public data (23 October 2026, about 175 MB) that is **not in the repository**: it is kept outside it, with a SHA-256 file to prove it has not changed. The capture holds no market records (Gamma) and only the oldest 60,000 closed positions of one very large Wallet, so those were fetched once on 23 November 2026, read-only, into an additions file kept next to the capture with its own SHA-256 file. The command checks both files, runs the app's own rules on each Wallet, keeps only the rows those rules read, and checks that each written file gives exactly the same result. Running it twice gives identical files; nothing in `sample_data/` is edited by hand.

```sh
uv run liquidoracle build-sample <folder>/sample-capture-cutoff-2025-07-01.zip
```

You cannot run it without the capture, and you don't need it to run the app or the tests. `sample_data/real/dataset.json` records the default Cut-off Date (1 July 2025), both files' SHA-256 and how the set was built. Where the capture stopped reading a Wallet's trades (it read at most 150,000 rows each way from the Cut-off Date), the bets it cannot fully see are left out as "not fully read", as in a live lookup that hits the limit. For three of the 10 (0xd218e4, 0x63d43b and 0x729806) that is every bet, so their Verdict card shows *Not enough data*; [`docs/real-wallets.md`](docs/real-wallets.md) explains why.

For the offline Scan (Story 4.7), the same command also stores 8 of the real Wallets' bets resolved before the Cut-off Date and bought after it, and checks each file gives those two parts exactly as the capture did. It writes `sample_data/real/funnel-markets.json` from the capture's own Scan funnel: the top 100 Markets by volume resolved in the 90 days before 1 July 2025, which is how the real Wallets were picked, with these Wallets' rows on each Market as Polymarket listed them. So an offline Scan finds them the way a live one would. The command stops if any of those rows could carry something from after the Cut-off Date: every Market must have resolved before it, and the Wallet must have made no trade in it afterwards (only collecting a payout, which pays an outcome already known, may come later). 0xd218e4 and 0x63d43b stay out of the offline Scan and keep only their lookup data: their capture holds trades only from May 2025, so their bets before the Cut-off Date could not be judged anyway, and storing both of their parts would push the Sample Dataset far past its 50 MB limit (decision log, 27 November 2026).

For the offline Copy Test (Story 6.5), the same command also stores recorded prices. The capture holds Polymarket's one-minute price history around the buys these Wallets made after the Cut-off Date, fetched in October 2026 for the Markets that had resolved by then. The command draws each Wallet's Copy Sample with the app's own rule and the default Seed (44), keeps only the price points inside the windows of those buys (from 2 minutes before to 32 minutes after each one), and reads every window back from the written files to check that they give the capture's points. Four of the 10 Wallets get prices: 0x0f4b0a, 0x29306d, 0x736483 and 0xd3a6e5. They are the ones with at least 10 resolved bets after the Cut-off Date, which is the app's rule for pricing a Wallet that did not pass. Of the other six, 0xd218e4 and 0x63d43b are not in the offline Scan and four have fewer than 10 later bets (decision log, 30 November 2026). Of the 212 sampled bets, 205 have recorded prices. The other 7 have none: the capture, made on 21 to 23 October 2026, fetched prices only for Markets it had as resolved, and these were not (six resolved in November 2026, one on 21 October itself). The app counts them as left out. One more bet of 0xd3a6e5 has prices with a hole: it was bought in 166 fills, and for 8 of them no price was recorded in the two minutes before the 1- and 5-minute copy times, so the whole bet is left out at those two delays. So 8 of the real Wallets' sampled bets are left out at 1 and 5 minutes, and 7 at 30. `dataset.json` records the Seed and what the capture had for each Wallet's sampled bets. With the prices the Sample Dataset is about 45 MB of the 50 MB a test allows.

`uv run liquidoracle make-synthetic` rebuilds the Synthetic Wallets: made-up Wallets whose correct answers are known in advance, used to check the Skill Test. Run it from the repository folder. It rewrites the eight small Wallets and the anchor Markets' volume list (`funnel-markets.json`, what lets an offline Scan find its Wallets) in `sample_data/synthetic/` (committed; the output is identical every time, so `git status` stays clean) and writes 1,000 coin-flipper Wallets (about 100 MB) to `instance/synthetic/coin-flippers/`, which is never committed. The generator can also make 1,000 lucky-streak Wallets: coin-flippers that keep betting after the Cut-off Date at fair odds. They exist only to check the Hold-up Test (the ones that happened to pass before the date must show no skill after it), so they are never written to disk or loaded into the app; the tests build them straight from the generator. You don't need this command to run the app or the tests.

## The Hold-up Test on the Sample Dataset

The Hold-up Test asks whether the Wallets that passed before the Cut-off Date kept it up afterwards. To see it, start the app in Offline Mode, open *Scan wallets*, press *Start Scan*, wait about a minute, click the Scan's number in the Watchlist column and then the *Hold-up Test* tab. With the default Seed (44) the Scan of the Sample Dataset gives this result, written here as it came out (27 November 2026; the tests check every number in the table):

| Group | Verdict on the bets after the date | A trader with no edge would do this well | Resolved bets counted | Real PnL | Wallets in the group | Wallets dropped | Wallets not fully read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Before-Cut-off Passers | *Skilled (high confidence)* | fewer than 1 time in 10,000 | 300 | $6,000 | 10 | 7 | 0 |
| Comparison Group | *No evidence of skill* | more than half the time | 409 | −$19,217 | 999 | 996 | 0 |

The Passers are the Wallets rated *Skilled (high confidence)* on their bets before the date. The Comparison Group is the Wallets rated *Likely skilled* or *No evidence of skill* on the same bets. A Wallet is dropped when it has fewer than 10 resolved bets after the date; each Wallet's bets after the date are capped at its first 2,000.

What this result can and cannot tell you:

- **It is not a finding about real traders.** No real Wallet is among the Passers: none was rated *Skilled (high confidence)* before the date. The 10 Passers are the sharp trader, steady sharp, forecaster, speed trader and 6 coin-flippers that passed by luck. Only three of them have bets after the date and are tested, and all three (steady sharp, forecaster, speed trader) are made-up Wallets built to keep winning. So "the skill held up" shows only that the test finds skill that was put there. In Offline Mode the page says so above the cards, and a test fails if a real Wallet ever becomes a Passer.
- **Only 8 real Wallets, and they were picked.** They were chosen for the Sample Dataset, so this is not a full Scan of Polymarket. 0xd218e4 and 0x63d43b stay outside the offline Scan (see *Where the real Sample Wallets come from* above). Three of the 8 had *Not enough data* before the date and are in neither group; the other 5 are in the Comparison Group.
- **The Comparison Group's result rests on 3 real Wallets.** Two of its 5 real Wallets are dropped (9 and 4 bets after the date), and 307 of its 409 bets come from one Wallet, 0xd3a6e5. It says little about Wallets in general.
- **Why the page shows a warning.** The 1,000 coin-flippers have no bets after the Cut-off Date (their last bets resolve in June 2025), so all 1,000 are dropped: 6 of them are Passers and 994 are in the Comparison Group. With the sharp trader and the two real Wallets that are dropped too, that makes 7 of the 10 Passers (70%) against 996 of the 999 Wallets in the Comparison Group. The page then warns that more Wallets were dropped in one group than in the other. The warning is right, because those Wallets did stop betting. The rule is not changed to hide it (decision log, 27 November 2026), and in Offline Mode the page gives this reason under the warning.
- **A limit of testing a group as one.** Bets in the same Market are replayed together, so Wallets holding the same bet do not count as separate evidence. Two Wallets on opposite sides of one Market each keep their own price as their chance of winning, though, so when the two prices add up to more than 1, some replays let both win.

## The Hold-up Test on a live Scan

On 27 November 2026 the app was run online and scanned real Polymarket Wallets (Story 5.3 in the plan). Which Scan would count was decided before anything was run: 200 Wallets, Cut-off Date 1 July 2025, Seed 44, with a trial Scan of 10 Wallets first and no other run with another size, date or Seed. That plan was committed on the author's PC at 16:43:41 (commit `bbca83f`), 16 seconds before the trial was started, and pushed afterwards together with the result, so the commit's own time is the only proof of the order. This is the 200-Wallet Scan's result, written here as it came out. The numbers were read from the stored Scan by a script and checked against the Hold-up Test page.

| Group | Verdict on the bets after the date | A trader with no edge would do this well | Resolved bets counted | Real PnL | Wallets in the group | Wallets dropped | Wallets not fully read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Before-Cut-off Passers | *Skilled (high confidence)* | fewer than 1 time in 10,000 | 4,161 | $3,439,086 | 9 | 2 | 1 |
| Comparison Group | *No evidence of skill* | about 1 time in 20 | 26,431 | $3,096,636 | 62 | 10 | 3 |

So the Wallets that passed on their bets before 1 July 2025 (the 7 of the 9 that kept betting) were, as one group, still rated *Skilled (high confidence)* on the bets they made after it. The Wallets rated *Likely skilled* or *No evidence of skill* before the date (the 52 of the 62 that kept betting) were not, by a very small margin.

The Scan behind it:

- **Markets:** the top 100 by volume that resolved in the 90 days before the Cut-off Date. 77 were used. 23 are marked "not used: partial", because the app does not use a Market it has not read whole; the usual cause is a list of the Market's Wallet positions that reaches the app's limit of 15,000 rows. The 23 hold about 40% of the 100 Markets' volume ($1.56 billion) and include 4 of the 5 largest. The 77 gave 189,086 Wallets to choose from.
- **Wallets:** a shortlist of 600 by a quick profit estimate. One was a Polymarket contract address and was dropped. The other 599 were read and ranked on their Real PnL before the date, and the top 200 were tested. Only 258 of the 599 had made any profit before the date, so the 200 run from $819,053 down to less than one cent: the 100th has $5,585, and 53 have under $100. 15 of the 599 could not be read in full. 7 of those ended on a Real PnL of $0 and so outside the 200, among them 0xd218e4, the Wallet with the highest profit estimate on the shortlist ($1.0 million). Of the 200 tested, 7 were not fully read.
- **Before the date:** 9 Wallets rated *Skilled (high confidence)* (the Passers), 14 *Likely skilled* and 48 *No evidence of skill* (together the Comparison Group), and 129 *Not enough data* (fewer than 30 resolved bets; they are in neither group). By the rule behind the Watchlist page's luck line (1 in 100 Wallets with a Verdict), about 1 of these 71 would pass by luck alone, so not all 9 Passers need be skilled.
- **Watchlist:** 10 Wallets rated *Skilled (high confidence)* on their whole history. 8 of them are also Passers. The Watchlist page says: "At least about 1 of the 114 Wallets with a Verdict would pass by luck alone, probably more, because these Wallets were picked for high profit."
- **Time:** started 19:24, finished 22:08 (Norwegian time): 2 hours 44 minutes in one run. Polymarket did not stop it. 19 minutes went to the Markets, 1 hour 53 minutes to the Wallets' bets before the date, 32 minutes to their bets after it, and about 10 seconds to the Hold-up Test itself. A small script outside the repository stood by to press *Resume Scan* if Polymarket stopped the Scan overnight; it never had to. The Scan reused 39 stored Wallet parts that the trial had fetched a few hours earlier (the app reuses data under 24 hours old), 0xd218e4's among them. Fetching those took the trial about 80 minutes, not counting a failed attempt, so a Scan from nothing would take about that much longer.
- **The trial before it** (10 Wallets, same date and Seed, run to see that the app worked on live data): 2 hours 20 minutes, stopped once by Polymarket (three 503 answers, 39 minutes into reading 0xd218e4, whose reading was lost) and resumed; no Wallet rated *Skilled (high confidence)*, so no Passers, and a Comparison Group of 7 Wallets rated *No evidence of skill* (about 1 time in 9, 2,072 bets).

What this result can and cannot tell you:

- **It is one Scan.** One Cut-off Date, one Seed, one day's data. Apart from the trial nothing else was run, on purpose, so that the result could not be picked. Another date could come out differently.
- **The Comparison Group's label is a coin toss.** Its p-value was 0.0503, and *Likely skilled* starts below 0.05: 502 of the 10,000 replays did at least as well as the group, and with 499 the label would have been *Likely skilled*. The replays are random, and another Seed moves that count by about 20 either way. What the result does show is the distance between the groups: the Comparison Group sits on the line, and no replay at all did as well as the Passers. The Comparison Group's Real PnL was positive too, $3.1 million on about six times as many bets.
- **It is one test of the group, not of each Wallet.** The 7 tested Passers' 4,161 bets are replayed together (the other 2 have no counted bets after the date). The result does not say that each of the 7 kept winning. The bets are spread, with 1,377 from the largest, 0x68c24b, but the money is not: two Wallets, 0xbaa2bc and 0x614dc8, made $2.27 million of the $3.44 million on 567 bets. (These per-Wallet figures are each Wallet's whole-history figure minus its figure before the date; the app does not show them.)
- **The Wallets were picked for profit, from a limited pool.** They are the best 200 of the 599 shortlisted in 77 large Markets, and many of them made little. Wallets that made their money in the 23 Markets left out can be missing, and so can the very largest Wallets, which the app could not read in full. This is not a sample of all Polymarket traders.
- **Most of the 200 could not be tested.** 129 of them had fewer than 30 resolved bets before the date that the test could count, so they got *Not enough data* and are in neither group. The result says nothing about them.
- **Some Wallets were cut short.** A Wallet's bets before the date are capped at the latest 2,000 (8 of the 200 reached that, 1 Passer among them) and its bets after the date at the first 2,000. 4 Wallets in the two groups were not fully read (1 Passer, 3 in the Comparison Group).
- **"Skilled" means "unlikely to be luck at the prices paid".** It does not say why a Wallet wins (see "What this test can't see" on every Verdict card), it does not say the Wallet will keep winning, and it does not say that copying it would have made money: that is the Copy Test's question (FR-18), and its luck check gives no verdict (see *The Copy Test on a live Scan*). It is not financial advice.

To run a Scan like it yourself, start the app with `uv run liquidoracle run` and keep that terminal open, open *Scan wallets*, set the Cut-off Date to 1 July 2025 (the number of Wallets is already 200) and press *Start Scan*. Expect hours, and about 1.1 GB of disk for `instance/live.db`. If Polymarket stops answering, the Scan stops, and *Resume Scan* on the same page carries on. Do not trust the page's time estimate: it said about 10 minutes for the trial that took 2 hours 20 minutes, and then, going by that trial, about 25 hours for the Scan that took 2 hours 44 minutes. Polymarket's data changes, so your numbers will not match these exactly. The Scan above is kept in the author's `instance/live.db`, which is never committed; a copy with a SHA-256 checksum is kept outside the repository.

## How the Copy Test works

The Copy Test asks whether a skilled Wallet is worth following when you always arrive late. It is on paper only: the app never trades. Story 6.2 built the per-Wallet part (FR-18a), Story 6.3 the check that asks whether the result could be luck (the Random Group Check, FR-18b), Story 6.4 the page, and Story 6.5 gave the Sample Dataset recorded prices for four real Wallets. It has been run on the Sample Dataset and, on 30 November 2026, on the live Scan of 200 real Wallets (*The Copy Test on a live Scan* below).

- **What a Scan does.** After the Hold-up Test it runs a Copy phase. For each Wallet it takes the bets made after the Cut-off Date (all of them up to 100, else 100 drawn with the Seed, the same every time), asks Polymarket for the one-minute price history around each buy, and works out what a follower buying 1, 5 or 30 minutes later would have made. The progress bar says "Copy Test: 1,200 of 18,000 prices".
- **Who is priced.** Every Wallet that passed before the Cut-off Date, and every other Wallet of the Scan with at least 10 tested bets after it. The rest could never be in the group the luck check draws from, so no prices are fetched for them.
- **The follower's price.** The recorded price one delay after the buy, plus half a cent because the recorded price is the midpoint between buyers and sellers, never more than 1, plus the Market's fee. A bet bought in several fills is copied fill by fill. If any of its fills has no recorded price at a delay (nothing recorded in the two minutes before), the whole bet is left out of that delay and counted.
- **Time.** The form's rough estimate counts about 50 price requests per Wallet, so a Scan of 200 Wallets is about half an hour longer than before (on the live Scan the progress bar counted 8,240 prices, the ones a trial had already stored included, and the Copy Test took 27 minutes). Prices are kept for good, so a Scan that stops while fetching them resumes without asking for a stored price again.
- **If the Copy phase itself goes wrong.** When Polymarket stops answering, the Scan stops and can be resumed, as in every phase. Any other error in this last phase is written to the log and the Scan still finishes, with its Watchlist and Hold-up Test and without a Copy Test, so a long Scan is not lost at its last step.
- **A Scan that finished before this existed** (the live Scan above) keeps everything it has. One exception: a Scan that got its follower numbers from the app as it was between Stories 6.2 and 6.3 has no luck check, so the update clears those numbers and says so in the terminal; nothing works them out again by itself, the same Copy phase does, from the prices already stored. The live Scan is not such a Scan. The app can run the Copy phase for it alone, from the data it stored, without reading any Wallet again: its *Copy Test* tab has a *Run Copy Test* button (see *The Copy Test page* below). The app never starts it by itself. That is how the live Scan got its Copy Test on 30 November 2026. Before the button existed it was tried by hand on a copy of the live database: the change to the new layout kept every row, and one real Wallet's 32 later bets were priced with 36 requests in 7 seconds (the counts are in [`docs/ai-logs/2026-11-28-story-6-2.md`](docs/ai-logs/2026-11-28-story-6-2.md); the copy is not in the repository).

### The Random Group Check, and why it gives no verdict

One Wallet's follower numbers prove nothing by themselves, so the Copy Test ends with a check on the group. The Wallets that passed before the Cut-off Date (the Passers) are scored by their average return for a follower who copies 5 minutes late, each Wallet counting equally. The app then draws 10,000 random groups of the same size from the Copy Pool, which is every Wallet of the Scan with at least 10 bets priced at 5 minutes, the Passers included. It counts how many random groups did at least as well. Only the 5-minute delay is checked, so luck does not get three tries. With no Passer in the Pool, or fewer than 1,000 different groups to draw from, the check says *Not enough data*. The Seed makes it repeatable: the same Scan and Seed give the same count.

The plan gave the check three planted tests, on made-up Scans where the right answer is known. They run the app's own follower and check code (`tests/test_randomgroup.py`), and two pass:

- **Real skill is found.** 10 forecasters as Passers among 100 coin-flippers: no random group did as well in 10,000 draws.
- **Luck is not mistaken for skill when the Passers are unrelated.** 1,000 Scans of 110 coin-flippers, 10 picked at random as Passers: the check said "beat random picks" in 53 (5.3%); 5% is what it is built to give, and the limit is 7%.
- **The shared-Markets gate fails.** 1,000 Scans in which the 10 coin-flipper Passers all hold the same 40 bets: the check said "beat random picks" in 301 (30.1%), against the same limit of 7%.

Why it fails: ten Wallets holding the same bets win and lose together, so their average swings as much as one Wallet's, while a random group of ten separate Wallets evens out. A lucky run then looks like skill about six times as often as it should. This matters for real data: a Scan finds its Wallets through the same 100 Markets, so real Passers are likely to share bets.

What follows from it (Edvard's decision, 28 November 2026, taken before the check was built, when a rough estimate already pointed this way):

- **No Copy Verdict is shown.** The plan's rule is that the check must first be changed to account for shared Markets, and that change did not fit before the code freeze on 1 December. The check is still worked out and stored with every Scan's Copy Test, together with how many of the Passers' Markets two or more of them share. The page shows that count, the size of the Copy Pool and the Passers in it, and one sentence saying the check gives no verdict. *Not enough data* is still said, since it claims nothing.
- **The luck number is not on the page either** (Edvard's decision, 28 November 2026). The check's result is a share: in how many of the 10,000 draws a random group did at least as well as the Passers. The other option was to show it inside a warning box, since it is a true count and this README gives it anyway. Edvard chose to leave it off, in his words: "a % sitting next to a list of traders reads like proof no matter what the box above it says, n people skip warning boxes. the readme is where someone actually reads the reasoning so it can live there". For the same reason the Passers' average return is not shown over the table. So the number lives here, with what it is worth: on planted Scans where the Passers share their bets, it came out "below 5%" in 30.1% of the cases where nothing but luck was at work. A small share on a real Scan would therefore not show that the Passers beat random picks.
- **The failure is a test, not a footnote.** `test_fr18b_the_shared_markets_gate_fails_so_no_copy_verdict_is_shown` asserts that the gate fails, and fails itself if the verdict is switched on while it does.
- **Offline the check says *Not enough data*.** In the Sample Dataset only the forecaster and the speed trader have prices, both are Passers, so the Pool is those two and there is one possible group.

On the short test run (100 planted Scans, see *Tests*) the counts are 8 of 100 for the unrelated Passers and 25 of 100 for the shared Markets. 100 Scans are too few to hold a 7% line: a check working exactly as designed shows 8 or more in about one run of eight. So the short run only asks whether the count is on the far side of 16 of 100, the most a check sitting right at the limit shows in all but 1 run of 1,000. The full run asserts the 7% as written.

**Limits to know about:**

- **The fee is today's rate.** The follower's fee uses the rate Polymarket lists for the Market today. Polymarket has changed rates, so a follower back then may have paid another fee.
- **The half cent is an allowance, not a measurement** for each Market: it comes from large liquid Markets, thin ones may cost more, and the follower's own effect on the price is ignored. So the follower's profit is an upper bound.
- **Offline, six Wallets have recorded prices.** The forecaster and the speed trader are made-up Wallets with price paths built for this test: a follower of the speed trader has lost a little at every delay, a follower of the forecaster is still in profit at 30 minutes. Four real Wallets have prices recorded by Polymarket (see *Where the real Sample Wallets come from*). None of the four passed before the Cut-off Date, so they are in the Copy Pool but not in the table, and their follower numbers are not written up here: results on real Wallets belong to the run on a live Scan (*The Copy Test on a live Scan*). A bet with no recorded price is counted as left out, never priced at a guess: that is all 100 sampled bets of the steady sharp, which was given no price path, and at 5 minutes 8 of the real Wallets' 212 sampled bets (7 with no recorded price at all, one with a hole in its prices). The prices were stored for the default Seed and Cut-off Date. With another Seed the app draws other bets for 0xd3a6e5 (it has 307 after the Cut-off Date, of which 100 are drawn), and the ones without stored prices are left out and counted.
- **The maths was checked against a calculation made without the app.** A separate AI helper, given only the PRD and a hand-made set of three bets, worked out the follower's profit step by step; the app's numbers equal its numbers to the cent (`tests/reference/follower-pnl-*`, `tests/test_reference_follower.py`). That covers the arithmetic. In the set every buy has a price at exactly each delay, so the rules for a missing or older price are checked only by tests written with the app.

### The Copy Test page

To see it, start the app in Offline Mode (`uv run liquidoracle run --offline`), open *Scan wallets*, press *Start Scan*, wait about a minute, click the Scan's number in the Watchlist column and then the *Copy Test* tab.

- **First card, the Random Group Check.** How many Wallets are in the Copy Pool, how many Passers are in it, how many Pool Wallets were not read in full, and "N of the Passers' M Markets are shared by two or more Passers". Under the title it says either *Not enough data* with the reason, or that the check gives no verdict. No percentage and no verdict, as explained above.
- **Second card, one row per Wallet that passed before the Cut-off Date** (a Passer: rated *Skilled (high confidence)* on its bets before that date; the card says so under its title). Each row says "priced N of M": N of the M bets the Wallet made after the Cut-off Date got a price at 5 minutes (at most 100 are drawn for pricing, with the Seed, so N is never more than 100). Then, for 1, 5 and 30 minutes: the follower's profit, the follower's return, and the Wallet's own profit on the same bets. The 1- and 30-minute columns are marked "Extra information". The rows are in address order, not by profit, so the table does not read as a ranking. A click on a row opens that Wallet's Verdict for the whole Scan, which also counts its bets after the Cut-off Date, so it can differ from the rating the row is listed for.
- **The caption says it plainly:** these per-Wallet numbers are not luck-checked and the check above gives no verdict, so nothing on the page says a result was more than luck. One Wallet with a fine follower profit is what luck looks like too.
- **Under the table:** how many bets were left out at each delay because no price was recorded, what "priced N of M" counts, and that the follower's profit is still an upper bound: it adds half a cent per share for the spread, measured on large Markets only, and ignores that the follower's own buying would move the price.
- **What you see on the Sample Dataset.** *Not enough data*: "Only 15 possible groups; at least 1,000 are needed", a Copy Pool of 6 with 2 Passers in it, and 0 of the Passers' 300 Markets shared. The Pool is the forecaster, the speed trader and the four real Wallets with recorded prices. One of those, 0x29306d, has exactly the 10 priced bets a Wallet needs to be in the Pool, with none to spare: had one of them no price, the Pool would be 5 and the possible groups 10 (a test pins this). The check does not draw offline and will not: the coin-flippers make no bets after the Cut-off Date, so they are never in the Pool (decision log, 30 November 2026). It draws in the planted Scans of the tests. The table has ten rows, all made-up Wallets, some of them coin-flippers that passed by luck (the page says so in an info box). No real Wallet is in it, because none passed before the Cut-off Date. Two rows have numbers and read "priced 100 of 100": the forecaster (0xf20f…3a13), whose follower still makes $1,700 at 30 minutes, and the speed trader (0x26e5…a7aa), whose follower loses $15 at every delay, because the price has already jumped. The steady sharp (0x875b…8b65) reads "priced 0 of 100", shows dashes and is the reason for the line "100 positions left out at 1 min, 100 at 5 min, 100 at 30 min": it was given no price path, so its row is what a Wallet without recorded prices looks like. The other seven read "priced 0 of 0", because they made no bets after the Cut-off Date: the sharp trader and six coin-flippers that passed by luck.
- **A Scan that has no Copy Test** shows a *Run Copy Test* button on this tab instead, with a rough count of the price requests it starts and roughly how long they take. The app's text says "up to about", but the count is not a ceiling: on live data a Copy Test made 546 requests against "up to about 500". Pressing it takes you to the Scans page, where the progress is. While another Scan or Copy Test is running the button is there but cannot be pressed, and the page says why. If a Copy Test stops because Polymarket stopped answering, the Scans page and the tab say how far it got, and pressing the button again reuses the prices already stored. In *Your Scans* such a Scan reads "Finished · no Copy Test".

## The Copy Test on a live Scan

On 30 November 2026 the Copy Test was run on the live Scan above (Story 6.6 in the plan): the 200 Wallets, Cut-off Date 1 July 2025, Seed 44, started with the app's own *Run Copy Test* button. Before any real Wallet's follower number had been read, the plan fixed what would be reported, and the sentence that follows the luck check's count for each way it could come out. That plan was pushed to GitHub at 12:38:33 Norwegian time by the PC's own record of the push (commits `995722c` and `38645c7`). GitHub's record is its [test run for that push](https://github.com/IBE160-2026/G44-tokle/actions/runs/46411197858), created 11:38:36 UTC, which is 12:38:36 in Norway. Everything after the push rests on the author's PC clock: the app was first started at 12:38:46, and the jobs stored with the Scan show a trial on the 10-Wallet Scan starting at 12:40:10 and the Copy Test of the 200-Wallet Scan at 12:47:41. This is its result, written here as it came out. The numbers were read from the stored Scan by a script and checked against the Copy Test page.

What was fixed before the run: the table and its order, which numbers of the check are reported, the sentence after the count, three standing caveats (the rows are not luck-checked, the follower's profit is an upper bound, it is one Scan, date and Seed) and the line for buys just before a Market closes. What was written after the result was seen: the notes on how to read a row, why two rows are empty, and the other limits at the end.

**Nothing below is a verdict.** The numbers for each Wallet are not luck-checked, and the check on the group failed one of its own planted tests (see *The Random Group Check, and why it gives no verdict* above).

One row for each Wallet that passed before the Cut-off Date, in address order, as the page lists them:

| Wallet | Bets priced | 1 min: Follower PnL | 1 min: Follower Return | 1 min: own Real PnL | 5 min: Follower PnL | 5 min: Follower Return | 5 min: own Real PnL | 30 min: Follower PnL | 30 min: Follower Return | 30 min: own Real PnL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0x034f…f8b4 | priced 31 of 32 | $13,447 | 38.0% | $13,545 | $13,031 | 42.1% | $12,964 | $12,193 | 37.9% | $11,772 |
| 0x4344…caef | priced 0 of 0 | – | – | – | – | – | – | – | – | – |
| 0x614d…1546 | priced 97 of 330 | $335,444 | 24.1% | $344,165 | $339,178 | 23.8% | $350,317 | $340,268 | 23.8% | $351,452 |
| 0x68c2…1711 | priced 100 of 1,377 | $64,136 | 38.1% | $65,270 | $55,139 | 31.1% | $65,270 | $48,702 | 26.5% | $65,270 |
| 0x7c3d…5c6b (not fully read) | priced 96 of 713 | −$2,472 | −0.3% | $3,958 | −$3,548 | −0.5% | $1,539 | −$2,583 | −0.4% | $1,813 |
| 0xbaa2…2c73 | priced 97 of 237 | $406,985 | 34.5% | $410,832 | $395,184 | 33.2% | $411,465 | $376,592 | 31.1% | $410,752 |
| 0xbf5b…23ca | priced 0 of 0 | – | – | – | – | – | – | – | – | – |
| 0xdd22…9ef1 | priced 91 of 517 | $11,099 | 1.1% | $14,037 | $5,806 | 0.6% | $10,052 | $4,948 | 0.5% | $10,529 |
| 0xecaa…77a9 | priced 100 of 955 | $59,355 | 7.5% | $64,152 | $74,186 | 9.4% | $65,890 | $60,454 | 9.0% | $39,621 |

Under the table the page says: "3 positions left out at 1 min, 20 at 5 min, 27 at 30 min: no recorded price."

How to read a row:

- **"priced N of M":** the Wallet has M tested bets after the Cut-off Date. At most 100 of them are drawn for pricing, with the Seed, and N of those got a price at 5 minutes.
- **Follower PnL** is what copying those bets would have made after fees: every buy copied that many minutes late, at the recorded price plus half a cent, for as many shares as the Wallet held to the end. **Follower Return** is that profit divided by the money the follower spent. **Own Real PnL** is the Wallet's own profit on the same bets.
- **The two are not like for like.** The follower is given only the shares the Wallet still held when the Market resolved, while the Wallet's own profit also counts what it sold on the way. And each delay prices its own set of bets ("priced N" is the count at 5 minutes), so the three columns of a row do not cover exactly the same bets. That is why a follower's number can be above the Wallet's own.
- **5 minutes** is the delay the plan tests. 1 and 30 minutes are extra information.
- **Two rows read "priced 0 of 0"** because those Wallets have no bet after the Cut-off Date that could be copied. 0xbf5b…23ca stopped trading: the Scan stored nothing for it after 19 June 2025. 0x4344…caef only sold after the date (35 sells and 5 conversions in July and August 2025, no buy), and bets in Markets with a conversion are left out by the app's rule. They are the two Wallets the Hold-up Test above counts as dropped.
- **"not fully read"** is the page's own tag for a Wallet whose bets the app did not read in full. For 0x7c3d…5c6b the reading of its positions after the date stopped at the app's cap of 2,000 positions; 713 of those are tested bets, the M of its row.

The Random Group Check on these Wallets:

- **A Copy Pool of 110 Wallets:** every Wallet of the Scan with at least 10 bets priced at 5 minutes. 7 of the 9 Passers are in it. 6 of the Pool's Wallets were not fully read.
- **Shared Markets:** "16 of the Passers' 614 Markets are shared by two or more Passers."
- **The Passers' score:** the seven Passers' average Follower Return at 5 minutes was 20.0%, each Wallet counting equally.
- **The count:** the app drew 10,000 random groups of seven Wallets from the Pool. 17 of the 10,000 random groups did at least as well as the Passers.
- That is under the 5% line the plan set, and it is still not a verdict: on planted Scans where the Passers shared their bets, the check came out under 5% in 30.1% of the cases where only luck was at work. Here 16 of the Passers' 614 Markets are shared.
- The page shows the Pool and the shared Markets, and neither the average nor the count (why: *The Random Group Check, and why it gives no verdict*). Both are stored with the Scan and were read from there.

The run behind it:

- **The Scan** is the one described under *The Hold-up Test on a live Scan*: 200 Wallets, 77 of 100 Markets used, 7 of the 200 Wallets not fully read.
- **Who was priced:** 112 of the 200 Wallets: the 9 Passers and the 103 others with at least 10 tested bets after the date. The other 88 could never be in the Copy Pool, so no prices were fetched for them.
- **Bets:** the 112 Wallets have 41,268 tested bets after the date, and 8,464 of them were sampled (66 Wallets have more than 100, so 100 were drawn for each). Priced: 8,421 at 1 minute, 8,180 at 5 minutes and 7,834 at 30 minutes. Left out because no price was recorded: 43, 284 and 630.
- **Prices:** all from Polymarket's recorded one-minute price history, on the old route. 1,006,974 price points are stored, the trial's included. The plan's fallback for a route that no longer answers, a pool of 50 Wallets captured in October (FR-18c), was not needed, and the app has no code that reads it. Polymarket retired that route in December 2026: see the end of this section.
- **Time:** 12:47 to 13:14, 26 minutes 42 seconds in one run. Polymarket did not stop it. The progress bar counted 8,240 price requests, a count that includes the ones the trial had already stored. The button had said "up to about 10,000", about 35 minutes.
- **The trial before it** (the Copy Test of the 10-Wallet trial Scan, which has no Passers, run to see that button, job and page worked on live data): 546 price requests in 1 minute 51 seconds, no stop; *Not enough data*, "No Passer has enough priced bets after the Cut-off Date.", a Copy Pool of 5 Wallets with no Passer in it. The button had said "up to about 500", so its estimate is not a ceiling.
- **Kept:** the Scan with its Copy Test is in the author's `instance/live.db`, which is never committed; a copy with a SHA-256 checksum is kept outside the repository (the checksum is in the story's spec, [`spec-6-6-real-data-reported-either-way.md`](_bmad-output/implementation-artifacts/spec-6-6-real-data-reported-either-way.md)). The script that read the numbers is outside the repository too; what it printed is in [`docs/ai-logs/2026-11-30-story-6-6.md`](docs/ai-logs/2026-11-30-story-6-6.md).

What this result can and cannot tell you:

- **The count is not a verdict, and the rows are not luck-checked.** One Wallet with a fine follower profit is what luck looks like too.
- **How far the 30.1% applies here was not measured.** In the planted Scans behind that number the Passers shared every one of their bets; here 16 of their 614 Markets are shared. The only other planted case has Passers that share nothing, and there the check came out under 5% in 5.3% of the luck-only Scans. Nothing in between was tried, so how often luck alone gives a count like this one at this Scan's level of sharing is not known.
- **The follower's profit is an upper bound.** The follower is given as many shares as the Wallet held, at the recorded price plus half a cent. Several of these Wallets bet large sums, and a follower buying that much five minutes later would have moved the price. The half cent was measured on large Markets only.
- **It is one Scan, one Cut-off Date, one Seed.** Apart from the trial nothing else was run, on purpose, so that the result could not be picked.
- **"Random groups" are groups of Wallets from this Scan's Copy Pool,** not of Polymarket traders at large. The Pool is the 7 Passers and 103 other Wallets of the Scan: 12 rated *Likely skilled* before the date, 40 *No evidence of skill* and 51 *Not enough data*. All of them were picked for profit before the date.
- **A sample, not every bet.** Of the Passers' 4,161 tested bets after the date, 632 were sampled and 612 priced at 5 minutes.
- **Buys just before a Market closes.** In 115 of the Passers' 612 bets priced at 5 minutes, at least one buy was copied at a price of 0.99 or more, where there is almost nothing left to win; 1,275 of 8,180 in the whole Copy Pool. Such buys pull a return towards 0, for the Passers and for the random groups alike. (Worked out by a script outside the repository that calls the app's own functions; the app does not show it. The line, 0.99 or more at 5 minutes, was fixed before the run.)
- **Only 7 of the 9 Passers have a score,** and by the rule behind the Watchlist's luck line about 1 of the 71 Wallets with a Verdict before the date would pass by luck alone, so not all of them need be skilled.
- **Resolved bets only, at today's fee rate.** A bet still open when the Scan was made (27 November 2026) is not counted, and the follower's fee is the rate each Market lists today.
- It is not financial advice.

To run it yourself: make a Scan as described under *The Hold-up Test on a live Scan*. A new Scan runs the Copy Test as its last step; a Scan that finished without one has the *Run Copy Test* button on its *Copy Test* tab (see *The Copy Test page*). Polymarket's data changes, so your numbers will not match these exactly.

**Since December 2026 the Copy Test part of that no longer works for a date like this one.** Polymarket retired the old price route. The project's daily check of it reported a changed answer on 10 December 2026, and on 12 December the route answered "CLOB price history has been retired" (HTTP 410). The app then asks the replacement route, as the plan says it should, and that route gave no prices for 1 July 2025 when it was asked through the app's own client on 12 December (one request). The rest of a Scan does not use the price route. So a new Scan with a Cut-off Date that far back has no prices for its Copy Test; no such Scan was run to see what the page then shows. The plan's fallback, the captured pool of 50 Wallets, has no code that reads it, and the code has been frozen since 1 December 2026. The numbers above are from the run of 30 November, and its prices are kept. In Offline Mode the Copy Test reads the Sample Dataset's recorded prices and is not affected.

## Known small faults

Found in code reviews or while running the app, and not fixed before the code freeze on 1 December 2026. None of them changes a Verdict or a number.

- **Two Wallet counts for the offline Scan.** *Your Scans* says the Sample Dataset's Scan has 1,018 Wallets, and its Watchlist says "Scan of 1,012". The first counts every Sample Wallet; six of them (four small Synthetic Wallets and two real Wallets kept for lookup only) can never be found by a Scan.
- **A very large Scan number in the address** (2^63 or more, for example `/scans/9223372036854775808/watchlist`) gives the error page, not *Page not found*. Nothing is stored or shown wrongly.
- **While a Copy Test started from the button runs**, the box on the Scans page reads "A Copy Test is running (Copy Test)" until the first price is counted, and the browser tab's title still says "Scan".
- **"Wallets not fully read" on the Hold-up Test's two cards has no explanation there.** It means what the Watchlist's "Not fully read" tag says: the app did not read all of that Wallet's bets.

One rule was never decided: **Own Fees on shares that were later sold count in full.** The app subtracts the fee on every buy of a bet, also on the part sold before the Market resolved, while the profit on that sold part is in Exit PnL, not Real PnL. For 0x091596 that is $636.90 of its $1,087.34 in fees. The independent Real PnL calculation in the tests reads the definition the same way, so the two agree; whether the definition should mean this was left open (Story 2.7).

## Settings and keys

Settings come from three places. A command-line flag wins over `.env`, and `.env` wins over the default.

To change a setting, copy `.env.example` to `.env` in the project folder and edit it. `.env` is git-ignored and never committed.

```sh
cp .env.example .env              # macOS and Linux
Copy-Item .env.example .env       # Windows PowerShell
```

The app reads `.env` from the folder you start it in, so run the commands from the project folder. At start it prints which `.env` it read. Unknown keys get a warning and are ignored.

| Key | Default | What it does |
| --- | --- | --- |
| `PORT` | `8044` | Port the app serves on. Flag: `--port` |
| `SEED` | `44` | Random Seed for the Skill Test. The same Seed and data always give the same result. Flag: `--seed` |
| `POLYMARKET_REQUESTS_PER_SECOND` | `5` | Most requests per second sent to Polymarket. Above 5 is refused. |
| `OFFLINE` | `false` | Offline Mode: sample data only, no network. `true`/`false` (also `1`/`0`, `yes`/`no`, `on`/`off`). Flag: `--offline` |
| `ANTHROPIC_API_KEY` | empty | Key for the language model of stage 3, which is parked and not built. Nothing uses this key today; leave it empty. |

No key is needed to run the app or the tests. A bad value, such as a pace above 5, stops the start with a sentence that says what to fix.

## Tests

```sh
uv run pytest
```

Every test runs with the network blocked. Tests that need the real network live in `tests/online/` and are skipped unless you ask for them: `uv run pytest -m online --force-enable-socket tests/online`. Today that is two smoke tests, three requests in all (more if Polymarket is busy; no key): one reads the first page of one Sample Wallet's closed positions, the other checks that a random, never-used address gets empty lists rather than an error.

The browser tests in `tests/browser/` open the real pages in the Chrome or Edge already on your computer and check what only a browser can show. To run only them:

```sh
uv run pytest tests/browser
```

- **What they cover:** the copy button; that no page scrolls sideways at 320, 360, 600 and 900 px; that buttons do not move when your system is set to reduce motion; the Windows High Contrast (forced colours) rules; `chart.js` (`test_chart_script.py`: the chart's keys, the tooltip, the marker's highlight, the build-up, and the chart without the script); `progress.js` (`test_progress_script.py`: a live lookup polling, swapping in the Verdict or the matching message page, and giving up after 30 failed polls in a row); the Hold-up Test page (`test_holdup_cards.py`: the two group cards side by side only from 900 px, the Scan tabs by keyboard, and what a screen reader is given); the Copy Test page (`test_copytest_tab.py`: its wide table scrolling inside its own box on a phone, a row opening its Verdict and the link back, and the *Run Copy Test* button with and without JavaScript); and the accessibility checklist (`test_checklist.py`: the 12 items walked with the keyboard only, reading the role, name, state and reading order a screen reader is given, plus every page with JavaScript off). What the checklist found, failures included, and what it cannot prove are in [`docs/accessibility-check.md`](docs/accessibility-check.md).
- **What they need:** Google Chrome or Microsoft Edge. Playwright for Python drives it; it is a test-only package that `uv sync` installs (about 40 MB, with its own small Node.js helper inside), and no browser is downloaded. Without Chrome or Edge the tests are skipped and the test summary says why; on GitHub Actions (where `CI` is set) a browser that cannot start fails the run instead, so a green check means they ran.
- **No network:** they start the app on 127.0.0.1 only, and any request a page makes to anywhere else is blocked and fails the test. The live-lookup tests run the app with its real job queue and worker in front of a stand-in Polymarket that serves the Synthetic Wallets from files.
- **Time:** each live-lookup test takes a few seconds; the slowest ones move the page's clock through 30 or more failed polls.

Checks marked `slow` repeat a whole test 100 times by default. `uv run pytest --repetitions 1000` runs them in full, as CI does on Linux with Python 3.14. The two planted checks of the Random Group Check never run fewer than 100 planted Scans, whatever `--repetitions` says. They take about 8 seconds each on the short run and about 77 seconds each in full, and they also assert the exact counts measured on those two runs; what each asserts on which run is under *The Random Group Check, and why it gives no verdict*.

GitHub Actions runs the tests on every push on Windows, macOS and Linux with Python 3.12 and 3.14 ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)). One more job runs the three commands above on a fresh checkout and checks that the sharp trader's page says *Skilled (high confidence)*. A third job does the same with the two Docker commands, once on an x86 and once on an ARM runner: it builds the image, starts it and checks the same page, then checks that files planted in the folder (a `.env`, a database, private notes) and the test-only packages are not in the image, runs an offline Scan in the container and opens its three tabs, starts it once more with `--seed 7` on another port, and checks that `docker stop` ends it at once. Which tests check the PRD's success metrics SM-1 and SM-2 is in [`docs/stage-1-check.md`](docs/stage-1-check.md).

## Project layout

```text
src/liquidoracle/   the app: __main__.py (commands), settings.py, records.py,
                    web/ (pages, templates, CSS, the bundled IBM Plex Serif font under the SIL Open Font License,
                    the start page's two pictures),
                    services/ (workflows), core/ (pure maths), data/ (outside systems)
tests/              automated tests; tests/browser/ drives Chrome or Edge, tests/online/ never runs in CI
sample_data/        Sample Dataset: real/ (10 real Wallets), synthetic/, and the hand labels
spike/              data spike and architecture probes (historical, not used by the app)
Dockerfile          the container way to start the app, with .dockerignore (see "Or run it in Docker")
_bmad-output/       the plan: brief, PRD, UX, architecture, epics, story specs
docs/               the accessibility check, the stage 1 check, the real Wallets explained
docs/ai-logs/       logs of the AI sessions
```
