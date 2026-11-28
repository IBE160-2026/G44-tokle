---
title: 'Story 9.1: Run in a container'
type: 'chore'
created: '2026-11-28'
status: 'done'
baseline_commit: '383b4212439a85461de9bffbbcdb4e7f062209b0'
route: 'dispatch'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The README's way to start the app needs uv on the reader's own system. Edvard wants a second way that starts the app the same on any clean machine, before Story 6.3 (his request, 2026-11-28).

**Approach:** A `Dockerfile` builds an image with the app and the loaded Sample Dataset inside; two commands (build, run) start it in Offline Mode. A CI job runs those two commands on a fresh checkout and checks the sharp trader's Verdict. The plan is changed first (PRD §8, spine AD-17 and AD-23, epics, sprint status).

## Boundaries & Constraints

**Always:**
- The plan changes are committed before the Dockerfile.
- Offline Mode is the default: `docker run` with no command starts `liquidoracle run --offline`, with the Sample Dataset loaded at build time.
- The app still listens on 127.0.0.1 only (AD-23). A forwarder (socat) inside the container passes the published port to it (Edvard, 2026-11-28, AI rec; rejected: a `--host` flag in the app).
- The README's run command publishes the port on the reader's own computer only (`-p 127.0.0.1:8044:8080`).
- The image is built from an allowlist: only `pyproject.toml`, `uv.lock`, `.python-version`, `README.md`, `src/` and `sample_data/` can enter it. No `.env`, no `instance/`, no git history, no local notes.
- Packages come from `uv.lock` (`uv sync --locked --no-dev`), with uv 0.13.4 as in CI and the Python of `.python-version`. The app runs as a user that is not root.
- The README says what was tried and what was not: built and started on Linux (CI, and Docker inside WSL on the author's PC; Edvard chose that over Docker Desktop, 2026-11-28, AI rec); Docker Desktop on Windows and macOS was not tried.
- The uv commands stay the README's first way; the README CI job is unchanged.

**Never:**
- No change under `src/` or `tests/`.
- No compose file, no published image, no hosting.
- The tests do not run in the container.
- No new setting, no reading of the process environment by the app (AD-13).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Fresh checkout | `docker build -t liquidoracle .` then `docker run --rm -p 127.0.0.1:8044:8080 liquidoracle` | http://127.0.0.1:8044 shows the start page in Offline Mode; the sharp trader's page says *Skilled (high confidence)* | N/A |
| Offline Scan | *Start Scan* in the container | finishes; Watchlist and Hold-up Test tabs open | N/A |
| POST from another site | `Origin` of another host | 403, as outside the container | N/A |
| Stop | Ctrl+C, or `docker stop` | the app stops within a few seconds, exit code 0 | N/A |
| Another port | `-p 127.0.0.1:9000:8080` | the app answers on 9000; forms still work | N/A |
| Live mode | `docker run ... liquidoracle run` | the app starts on `instance/live.db` inside the container | N/A |
| Keeping data | `-v liquidoracle-data:/app/instance` | a Scan is still there after the container is removed and started again | N/A |
| Without a volume and with `--rm` | container stopped | its Scans are gone; the next start is the fresh image; the README says so | N/A |
| Clock | no `TZ` given | pages show UTC; `-e TZ=Europe/Oslo` gives local time; the README says so | N/A |
| Windows checkout | files with CRLF line endings | the image builds and starts the same | N/A |

</frozen-after-approval>

## Code Map

- `src/liquidoracle/__main__.py` -- `HOST = "127.0.0.1"`; `serve` refuses to start when something answers on `HOST:port` (`port_in_use`), so the forwarder must listen on another port (8080). `in_repository` needs `sample_data/` and `pyproject.toml` in the working folder: `WORKDIR /app` holds both. Do not change.
- `src/liquidoracle/settings.py` -- reads flags and `.env` in the working folder only; `.env` never enters the image. Do not change.
- `src/liquidoracle/web/__init__.py` (`same_origin_posts_only`) -- a POST needs a local `Host` and an `Origin` equal to it. A TCP forwarder leaves both as the browser sent them. Do not change.
- `src/liquidoracle/core/phrases.py` -- times are shown in the computer's local time (`astimezone()`); in the container that is UTC.
- `.github/workflows/tests.yml` -- job `readme` is the pattern for the new job (wait loop, `address_of('sharp-trader')`, grep the Verdict).
- `pyproject.toml` -- `readme = "README.md"` (the build needs the file); dev group = pytest, pytest-socket, playwright (left out of the image).
- `README.md` -- *Prerequisites*, *Install and run*, *Tests* (last paragraph names the CI jobs), *Project layout*.
- Plan: `prd.md` §8 *Runnable from the README*; `addendum.md` line "Install and tests"; spine AD-17, AD-23, the tree and the deployment diagram; `epics.md` NFR-1, NFR-3, Epic List.
- Probe, 2026-11-28 (scratchpad, Docker 29.1.3 in WSL, built with no cache from `git archive` of the baseline): build about 45 s, image 743 MB (instance 208 MB, .venv 124 MB); start page after 2 s; offline Scan finished in about a minute; foreign POST 403; the app's own port not reachable from outside the container; `docker stop` with `STOPSIGNAL SIGINT` 0.4 s, exit 0; Python 3.14.10, socat 1.8.0.3.

## Tasks & Acceptance

**Execution:**
- [x] `prd.md`, `addendum.md`, `ARCHITECTURE-SPINE.md`, `epics.md`, `sprint-status.yaml`, PRD and architecture memlogs -- add the container as a second, optional way to start (PRD §8); AD-17 gains the CI job; AD-23 says how the container keeps the 127.0.0.1 rule; new Epic 9 with Story 9.1 and its acceptance criteria; `epic-9: in-progress`, `9-1-run-in-a-container: in-progress` -- plan first.
- [x] `.dockerignore` -- allowlist (`*`, then the six paths) -- nothing private can enter an image.
- [x] `Dockerfile` -- `python:3.14-slim`, uv 0.13.4 copied in, socat, user `app`, `uv sync --locked --no-dev`, `liquidoracle load-sample` at build, `EXPOSE 8080`, `STOPSIGNAL SIGINT`, `HEALTHCHECK` through the forwarder, entry point starting the forwarder then `exec liquidoracle "$@"`, default command `run --offline`; a comment on each choice with its AD -- one readable file.
- [x] `.github/workflows/tests.yml` -- job `docker`: the README's two commands as written, wait for the start page, check the sharp trader's Verdict, print the logs on failure -- CI proves the README (AD-17).
- [x] `README.md` -- *Prerequisites* (Docker as the alternative), new *Or run it in Docker* under *Install and run* (two commands, address, stop, another port, keeping data, live mode, clock, what was and was not tried), *Tests* (the new CI job), *Project layout*.

**Acceptance Criteria:**
- Given a clean export of the commit and no build cache, when the two README commands run, then every row of the matrix holds, checked by hand in WSL and written into *Verification*.
- Given the Windows working copy (CRLF), when the image is built from it, then it starts and the sharp trader's page says *Skilled (high confidence)*.
- Given the built image, when its files are listed, then no `.env`, `.git`, `tests/`, `_bmad-output/`, `docs/` or `*.local.md` is in it.
- Given a push, when CI runs, then the `docker` job is green (seen only after the push; noted as open until then).
- Given the change, when `git diff main --stat -- src tests` runs, then it is empty, and `uv run pytest` passes as before (1,887).

## Implementation Notes

- Built by the AI directly, with no implementation helper (Edvard, 2026-11-28: helpers for the review only).
- Order: plan commit `a344242` first, then `.dockerignore` and `Dockerfile`, then the CI job, then the README.
- Files: `Dockerfile`, `.dockerignore` (new); `.github/workflows/tests.yml` (job `docker`, three steps); `README.md` (*Prerequisites*, *Or run it in Docker*, *Tests*, *Project layout*). Nothing under `src/` or `tests/`.
- Two claims in the plan commit were reasoned when the spec was written and measured before that commit: the forwarder on 8044 makes the app refuse to start ("port 8044 is already in use", exit 2), and `docker stop` with the default SIGTERM takes 10.3 s and ends with exit 137.
- Added to the probe's Dockerfile: socat `retry=20,interval=0.5`, so a request made before the app is up waits instead of failing (the probe logged "Connection refused" for the first second).
- The CI job got a third step beyond the spec's wording (not root, a foreign POST is 403, `docker stop` under 5 s), so that three matrix rows are checked on every push and not only once by hand. The other rows were checked once by scripts in the scratchpad, which are not in the repository; their output is under *Verification*.
- Not in the matrix, checked because the README says it: a flag after `run` (`--seed 7` shows "Seed 7"), and an image five days old (clock moved with faketime in a throwaway image on top; the app's own log lines read 3 December): the sharp trader's page and an offline Scan still work.
- Surprise: "Data stored" on a Sample Wallet's page is the time the image was built, since the Sample Dataset is loaded then.
- After the review: see the Spec Change Log and the Review Triage Log. The plan's wording was corrected in a second plan change (AD-23's limit, the decision log's correction, the Stack table, the Deployment note, Story 9.1's acceptance criteria, one timing line).
- The AI's own patch of the CI job was not enough at first: a planted fault (the coin-flipper files deleted after loading) still gave a green rehearsal, because the Scan finished on the 12 other Wallets in 9 seconds. The Scan step now also requires a Scan of more than 1,000 Wallets; the same fault then fails it.
- Not tried: Docker Desktop on Windows or macOS, an ARM computer, a real key press for Ctrl+C (a script sent SIGINT to the attached `docker run`). The README says all three.

## Spec Change Log

- 2026-11-28, after the review (no loopback: the frozen block is unchanged, and each change is a small patch to a file the story already made):
  - **`HEALTHCHECK` removed** (the task list above still names it). Trigger: three reviewers; measured 3 request lines per 30 seconds in the reader's terminal, and nothing reads the health status (no compose file, and the CI job waits with its own loop). Avoids: a terminal that scrolls for ever under the README's own command. KEEP: the forwarder's `retry`, which is what lets a first request wait.
  - **Base image pinned** to `python:3.14.10-slim-trixie` (the task says `python:3.14-slim`). Trigger: blind hunter; the examiner builds after the repository is locked, when no CI run can catch a moved tag. KEEP: uv 0.13.4 and the lockfile as before.
  - **`.dockerignore` names `.env`, `.env.*` and `*.local.md` again for inside `src/` and `sample_data/`.** Trigger: edge-case hunter; the allowlist takes those two folders whole, so "nothing private can enter" was not true for a file saved inside them. The frozen block's sentence holds for the six paths; the README and the comment now say exactly what is kept out.
  - **The CI job has six script steps, not one check** (the task says: the two commands, the start page, the Verdict). Trigger: verification-gap reviewer; the image's contents, the Scan, a flag after `run` and another port were checked by hand only.
  - **`README.md` is copied after the packages are installed**, not before (blind hunter): a README edit no longer reinstalls them.
- 2026-11-28, after Edvard's answer ("1 keep it, 2 yes, commit n push"): the forwarder stays, with its limit stated (frozen block unchanged). The CI job runs on two runners, `ubuntu-latest` and `ubuntu-24.04-arm` (finding BH7). The frozen block says Docker Desktop was not tried, which still holds; the README's sentence about ARM now says what the CI job does. Not rehearsed: no ARM computer here, so its first run is on GitHub.

## Review Triage Log

Review of 2026-11-28: blind hunter (BH, 13 findings and 3 notes), verification-gap (VG, 4 gaps and 3 other findings), edge-case hunter (EC, 11). 34 in all. Probe = run on the built image in WSL.

| Id | Finding | Verdict | Evidence and route |
|---|---|---|---|
| BH1, EC4 | "The rule holds unchanged" is too strong: the forwarder listens on every address of the container | medium | Probe: another container on the default Docker network got the start page (200) and started a Scan with `Host: 127.0.0.1:8044` and no `Origin` (303). Patched: AD-23, decision log, Dockerfile comment, README (*Another port*, *How it works*). To Edvard: one of the AI's two reasons for his pick was wrong. |
| BH2, EC9 | The pace and the key have no flag; "no `.env` is read" is not accurate | medium | `build_parser` has `--offline`, `--port`, `--seed` only. Probe: a mounted `.env` with `SEED=9` gives "Seed 9". Patched: README *Settings*. |
| BH3, EC8 | A kept volume goes stale after a newer build | medium | A named volume is filled from the image once. Probe: `load-sample` run in the image into a volume works (13 s). Patched: README. Not measured: a volume holding an older database layout. |
| BH4, VG other 1, EC6 | The health check writes a request line every 10 seconds | medium | Probe: 3 lines in 30 s with no request from outside. Patched: `HEALTHCHECK` removed. |
| EC7 | A proxy setting would send the health request to the proxy | false | Moot: there is no health check any more. |
| BH5 | The base image tag floats | medium | Probe: the built image is Python 3.14.10 on Debian 13; `python:3.14.10-slim-trixie` exists. Patched: pinned; Stack table. |
| BH6, VG2 | Nothing in the repository checks the image's contents | medium | True: the hand check lived in the scratchpad. Patched: the CI job plants a `.env`, `src/.env`, `instance/live.db` and two notes files, then checks `/app`, the planted names, the test-only packages and the user. Rehearsed: dropping the new ignore lines fails it (`sample_data/notes.local.md`); dropping `--no-dev` fails it. |
| BH7 | An ARM computer is "not tried", yet GitHub has a free ARM runner | low | Not done. It adds a second runner to the job and a sentence to AD-17, and cannot be tried before a push. To Edvard. |
| BH7, after Edvard's answer | The same finding | low | Edvard: yes. Patched: a two-runner matrix on the `docker` job, one sentence in AD-17, the README's and the epics' wording. Unproven until the push. |
| BH8 | No fallback when Ctrl+C does not stop the container | low | Patched: README (`docker ps`, `docker stop <id>`). |
| BH9, EC10 | With another port the app's start line still says 8044 | low | True (`__main__.serve` prints its own port). Patched: README. |
| BH10 | The Deployment note and diagram do not show the container | low | Patched: a paragraph under the Deployment line; the diagram itself still shows the first way. |
| BH11 | The plan does not say what Story 9.1 costs Epic 6 | low | Patched: one dated line in the epics' timing rules, with what Edvard said and nothing added as his reason. |
| BH12, EC2 | The third CI step: `docker ps -q` assumes one container, prints no log on failure, has no POST that should pass, does not read the exit code | medium | Patched: `--filter ancestor=liquidoracle`, a "not running" message, `server.log` on every failure, a same-origin POST that must give 303. Rejected: the exit code (the container runs with `--rm` in the background, so its code is gone; checked by hand: 0). |
| BH13 | `README.md` in the package layer; uv stays in the image | low | First part patched (the build passes without it there). Second rejected: a second build stage to save about 40 MB makes the file harder to read. |
| BH notes | The spec was untracked; no pytest line in it; no AI log | low | The spec is committed with the story; the pytest result is under *Verification*; the AI log is drafted. |
| VG1 | An offline Scan in the container is checked by hand only | medium | Patched: the CI job starts a Scan, waits, opens the Watchlist and the Hold-up Test. The reviewer's fault (files deleted after loading) was NOT caught by that first patch; with the added size check (more than 1,000 Wallets) it is. |
| VG3 | The README's other lines are checked by hand only | low | Patched for a flag after `run` and another port (one more start with `--seed 7` on 9000). Rejected for the volume, live mode and the clock: checked by hand, and the README says where and when. |
| VG4 | No automated check of the first-seconds retry or the exit code | low | Rejected: both checked by hand (a request made at once got 200; exit 0); nothing in the README depends on them. |
| VG other 2, EC1 | `curl | grep -q` can fail falsely under `pipefail` | low | Patched: the page is written to a file first. |
| VG other 3 | The job has not run on GitHub | medium | True, and open until the push. Its script blocks were cut out of `tests.yml` and run as written, on a clean copy, in WSL. |
| EC3 | If socat stops, the app runs on unreachable | low | Rejected: no way for socat to stop while the app runs was shown; the guard would put a second command into the one-line entry point. |
| EC5 | `--port` after `run`, or `PORT` in a mounted `.env`, leaves the app unreachable with no message | low | Rejected as code: the README says not to use `--port` and to leave `PORT` out. |
| EC11 | "Can never end up in an image" is not true for a file saved inside `src/` or `sample_data/` | medium | True. Patched: three ignore lines, the comment, the README sentence; the CI job plants `src/.env` and `sample_data/notes.local.md`. |

## Design Notes

- The forwarder listens on 8080, not 8044: the app's start check connects to 127.0.0.1:8044 and would find the forwarder there and refuse to start.
- No script file: the entry point is one `sh -c` line in the Dockerfile, so a Windows checkout cannot break it with CRLF.
- `STOPSIGNAL SIGINT`: the app is process 1 and Python handles Ctrl+C there; SIGTERM would be ignored for 10 seconds.
- Load at build, not at start: every start is the same image and takes 2 seconds instead of 30.

## Verification

**Commands:**
- `docker build --no-cache -t liquidoracle .` (in WSL, from a clean export) -- expected: exit 0
- `docker run --rm -p 127.0.0.1:8044:8080 liquidoracle`, then `curl` the sharp trader's page -- expected: *Skilled (high confidence)*
- `uv run pytest` -- expected: 1,887 pass
- `git diff main --stat -- src tests` -- expected: empty

**Outcome (2026-11-28, Docker Engine 29.1.3 in WSL Ubuntu 26.04 on the author's PC):**
- Build A, from scratch: every image and cache removed, `docker build --no-cache --pull` on a clean export of the commit (`git archive`) plus the two new files: exit 0 in 38 s, image 743 MB, Python 3.14.10, uv 0.13.4.
- Build B, the Windows working copy as the context (CRLF source files, `.git`, `instance/` of 1.5 GB, `.venv` and the local notes beside it), with the Dockerfile and the ignore file converted to CRLF: exit 0 in 31 s, 43.8 MB sent to Docker, sharp trader *Skilled (high confidence)*, `/app` holds only the six allowed paths plus `.venv` and `instance`, no private file found, and the same search finds two planted files.
- The matrix on build A, 36 checks, 0 failed:

| Matrix row | Checked | Result |
|---|---|---|
| Fresh checkout | start page, "Offline Mode", sharp trader, user, command line; a request made at once waits | 200, *Skilled (high confidence)*, `app`, `liquidoracle run --offline` |
| Offline Scan | POST with the page's own Origin, wait, Watchlist, Hold-up Test, the offline note, health | 303, finished in 61 s, 200, 200, present, healthy |
| POST from another site | `Origin: http://evil.example`; the app's port 8044 on the container's address; `docker port` | 403; no answer; `127.0.0.1:8044` |
| Stop | `docker stop`; SIGINT to the attached `docker run` | 0.5 s, exit 0; 0.3 s, exit 0, container gone |
| Another port | `-p 127.0.0.1:9000:8080`, start page, a form | 200, 303 |
| Live mode | `... liquidoracle run`: start page, `instance/live.db` (no request to Polymarket was made) | answers, no "Offline Mode", file exists |
| Keeping data | volume, Scan, new container on the same volume | Sample Dataset present, Scan still listed |
| `--rm`, no volume | after the stop; a new start | container gone; no Scans |
| Clock | utc offset with and without `TZ=Europe/Oslo`; the "Data stored" line on a page | 0:00 and 1:00; 12:18 and 13:18 |
| Windows checkout | build B | above |

- Image contents: no test-only package (`pytest`, `pytest_socket`, `playwright`), flask 3.1.3, numpy 2.5.4, requests 2.34.2.
- The CI job's two script blocks, cut out of `tests.yml` and run as written: both exit 0. Planted faults: the app as root, exit 1; stop with SIGTERM, exit 1 ("took 10"); no published port, exit 1.
- `git diff main -- src tests`: empty. `uv run pytest` with `CI=true`: 1,887 passed, 4 deselected, 427 s.
- **After the review** (the final files): build A again, from no images, 42 s, 743 MB; the matrix script, now 42 checks (the health check's row replaced by "no health check, no request lines in 12 s"; added: `load-sample` into a kept volume, a mounted `.env`, `--seed 7`, another container reaching the forwarder, which is the stated limit): 0 failed, run twice. Build B again: passes, no private file. The CI job's six script blocks on a clean copy with the planted files: all pass (the Scan step 65 s). Planted faults: ignore lines dropped, stopped at the contents step; `--no-dev` dropped, stopped there too; coin-flippers deleted, stopped at the Scan step.
- Open until the push: the `docker` CI job on GitHub itself.
- **After the push** (commit f7069ed, run 46151141577, first attempt): all nine jobs green. The `docker` job took 107 s on `ubuntu-latest` and 109 s on `ubuntu-24.04-arm`, so the ARM image builds and starts, and an offline Scan runs in it.
