"""The Scans page: the New Scan form, the Scan list and the running Scan's progress (FR-16, UX-DR30 to
UX-DR32; Story 4.4).

The page calls this module only. It checks the form, starts or resumes a Scan through the job queue
(`services.jobs`, Story 4.3) and turns the stored Scans into finished text, taking dates and numbers
from `core/phrases` (AD-25). How a Scan runs is not here: that is `services.scan`. Its name is
`scans_page`, not `scans`, so it is not mixed up with that module.

In Offline Mode (Story 4.6) the form is read-only: "Start Scan" starts a Scan of the whole Sample Dataset
with its Cut-off Date through the same job queue and worker as a live run, whatever the POST says.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from enum import StrEnum

from liquidoracle.core import phrases
from liquidoracle.data.polymarket import GAMMA_LIST_PAGES
from liquidoracle.data.real_sample import CUTOFF as SAMPLE_CUTOFF
from liquidoracle.data.store import COPY_TEST, Job, JobStatus, Scan, ScanStep, Store
from liquidoracle.data.window import cutoff_day
from liquidoracle.records import Verdict
from liquidoracle.services.jobs import FINISHED as JOB_ENDED
from liquidoracle.services.jobs import Jobs
from liquidoracle.services.scan import DEFAULT_SIZE, MARKET_COUNT, SHORTLIST_FACTOR
from liquidoracle.services.watchlist import watchlist_label

# The form's limits and messages, word for word from EXPERIENCE.md (UX-DR30).
MIN_SIZE, MAX_SIZE = 10, 500  # [ASSUMPTION] EXPERIENCE.md: revisit after real Scans
WARN_DAYS = 90  # a Cut-off Date fewer days back than this gets the warning (Edvard, 2026-10-24)
NO_DATE = "Choose a Cut-off Date."
NOT_PAST = "The Cut-off Date must be in the past."
BAD_SIZE = f"Enter a whole number from {MIN_SIZE} to {MAX_SIZE}."
FEW_AFTER = "Very few bets were resolved after this date, so the Hold-up Test and Copy Test may have too little to test."
NO_SCANS = "No Scans yet. A Scan checks the top Wallets by profit made before a date you choose."
OFFLINE_INFO = (
    "Offline Mode scans the whole Sample Dataset with its Cut-off Date, "
    f"{phrases.long_date(date.fromisoformat(SAMPLE_CUTOFF))}."
)
WHOLE_SAMPLE = "Whole Sample Dataset"
PAGE_TITLE = "Scans · LiquidOracle"  # UX-DR8
RUNNING_INFO = ("A Scan is running (", "). You can start a new one when it finishes.")  # EXPERIENCE.md
# The same box while a Copy Test job is the queued or running work (Story 6.4)
COPY_RUNNING_INFO = ("A Copy Test is running (", "). You can start a new Scan when it finishes.")
# The Scan list's status of a finished Scan (EXPERIENCE.md *Scan list*, Story 6.4). Each starts with "Finished",
# which the container CI step reads.
FINISHED = "Finished"
NO_COPY_TEST = f"{FINISHED} · no Copy Test"
COPY_TEST_STATE = f"{FINISHED} · Copy Test "  # before `copy_job_state`: "Finished · Copy Test running"
RUNNING_TITLE = "Scan · LiquidOracle"  # after "84/200 · " while a Scan runs (EXPERIENCE.md)

# The rough time estimate (UX-DR30): the requests a Scan plans today, at the set pace (Edvard, 2026-11-26).
MARKET_REQUESTS = 15  # [ASSUMPTION] typical pages for one Market's two holder lists (at most 30)
PART_REQUESTS = 40  # [ASSUMPTION] typical requests for one Wallet part: positions pages, Gamma batches, activity pages
# [ASSUMPTION] price requests per Wallet in the Copy phase (Story 6.2): the live Scan of 200 Wallets had at most
# 9,644 Copy Sample Positions, at about one request per token (measured 2026-11-28).
COPY_REQUESTS = 50
_DAY = timedelta(days=1)
_WHOLE = re.compile(r"\d{1,9}")
_ISO_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


class Submitted(StrEnum):
    """What a form POST led to."""

    STARTED = "started"  # a new Scan was queued: back to the list
    INVALID = "invalid"  # errors under the fields, nothing started
    WARNED = "warned"  # valid but recent: the warning shows and a second submit starts it
    REFUSED = "refused"  # a Scan already running, or no job queue: nothing started


@dataclass(frozen=True, slots=True)
class NewScanForm:
    """The New Scan form's values and messages (UX-DR30). Values are the text the user typed."""

    cutoff: str
    size: str
    cutoff_error: str | None = None
    size_error: str | None = None
    warning: str | None = None  # FEW_AFTER when the date is recent
    confirmed: bool = False  # the warning was shown, so the next submit starts
    estimate: str | None = None
    read_only: bool = False  # Offline Mode: the fixed date and the whole Sample Dataset
    blocked: bool = False  # a Scan is running: "Start Scan" is unavailable but focusable, its info box says why (UX-DR9)
    today: str = ""  # "2026-11-26": today in UTC, for scans.js's warning
    latest: str = ""  # "2026-11-25": the latest day allowed, the date field's `max`


@dataclass(frozen=True, slots=True)
class RunningScan:
    """The Scan whose job is queued or running, for the info box, the progress bar and the tab title."""

    scan_id: int
    job_id: int
    step: str  # the job's progress text: "Reading Markets: 34 of 100", "84 of 200 Wallets checked"
    done: int
    total: int  # 0 while the step has no count yet: the bar then shows no value
    info: tuple[str, str]  # the words around the step: "A Scan is running (" … "). You can start a new one when it finishes."
    title: str  # "84/200 · Scan · LiquidOracle"


@dataclass(frozen=True, slots=True)
class ScanRow:
    """One line of the Scan list (UX-DR31)."""

    scan_id: int
    run_date: str  # "26 Nov 2026"
    cutoff: str  # "1 July 2025"
    wallets: str  # "200"
    watchlist: str | None  # "3"; None until the Scan is finished
    watchlist_label: str | None  # the link name to its Watchlist (Story 4.5); None until finished
    status: str
    resume_label: str | None  # "Resume Scan (Cut-off Date 1 July 2025)" when it can resume now


@dataclass(frozen=True, slots=True)
class ScansView:
    form: NewScanForm
    rows: tuple[ScanRow, ...]
    running: RunningScan | None
    empty: str = NO_SCANS

    @property
    def title(self) -> str:
        return self.running.title if self.running is not None else PAGE_TITLE


class ScansPage:
    """One run's Scans page over its store and job queue (AD-13).

    `sample_size` is set in Offline Mode only: it counts the Sample Wallets, the N of an offline Scan
    (Story 4.6). With no job queue (`jobs` None, an app built without one) nothing can start.
    """

    def __init__(
        self, store: Store, *, jobs: Jobs | None, seed: int, rate: float, sample_size: Callable[[], int] | None = None
    ) -> None:
        self._store = store
        self._jobs = jobs
        self._seed = seed
        self._rate = rate
        self._sample_size = sample_size

    def view(self, form: NewScanForm | None = None) -> ScansView:
        """The whole page: the form (blank, or as submitted), the Scan list and the running Scan."""
        scans = self._store.scans()
        running = next((s for s in scans if _open(s)), None)
        sizes = self._store.watchlist_sizes(Verdict.SKILLED.value)
        rows = tuple(self._row(s, sizes.get(s.scan_id, 0), resumable=running is None) for s in scans)
        progress = None if running is None or running.job is None else _running(running.scan_id, running.job)
        return ScansView(self._form(form, running=progress is not None), rows, progress)

    def submit(self, cutoff: str, size: str, *, confirmed: bool) -> tuple[Submitted, ScansView | None]:
        """The form POST (UX-DR30): start a Scan, or the page again with what stopped it."""
        if self._jobs is None:
            return Submitted.REFUSED, None
        if self._sample_size is not None:  # Offline Mode: the fixed date and the whole Sample Dataset (UX-DR30)
            started = self._jobs.start_scan(date.fromisoformat(SAMPLE_CUTOFF), self._sample_size(), seed=self._seed)
            return (Submitted.STARTED if started is not None else Submitted.REFUSED), None
        cutoff, size = cutoff.strip(), size.strip()
        day, cutoff_error = self._check_date(cutoff)
        number, size_error = _check_size(size)
        warning = FEW_AFTER if day is not None and cutoff_error is None and self._recent(day) else None
        form = NewScanForm(cutoff, size, cutoff_error, size_error, warning, confirmed=warning is not None)
        if cutoff_error or size_error:
            return Submitted.INVALID, self.view(form)
        if warning and not confirmed:
            return Submitted.WARNED, self.view(form)
        if day is None or number is None:  # never: both were checked above
            return Submitted.INVALID, self.view(form)
        started = self._jobs.start_scan(day, number, seed=self._seed)
        return (Submitted.STARTED if started is not None else Submitted.REFUSED), None

    def resume(self, scan_id: int) -> bool:
        """Resume a stopped or interrupted Scan (AD-5), offline too; False when it cannot."""
        return self._jobs is not None and self._jobs.resume_scan(scan_id) is not None

    def start_copy_test(self, scan_id: int) -> bool:
        """Queue the Copy Test of a finished Scan that has none (FR-18, AD-5; Story 6.4), offline too. False
        when nothing was queued: no such Scan, it may not have one (`Jobs.start_copy_test`), or a Scan or Copy
        Test is already queued or running, so a second press starts nothing new."""
        return self._jobs is not None and self._jobs.start_copy_test(scan_id) is not None

    def copy_estimate(self, size: int) -> str | None:
        """What "Run Copy Test" starts for a Scan of `size` Wallets (Story 6.4): about how many price requests
        at most, and roughly how long at the set pace. None in Offline Mode, where nothing is requested. It
        rests on the form's own assumption of `COPY_REQUESTS` per Wallet; a run after a stopped one makes
        fewer, since stored prices are kept."""
        if self._sample_size is not None:
            return None
        requests = size * COPY_REQUESTS
        unit = "request" if self._rate == 1 else "requests"
        return (
            f"It makes up to about {phrases.count(requests)} price requests to Polymarket (prices already stored "
            f"are not asked for again): {phrases.rough_time(requests / self._rate)} at {self._rate:g} {unit} per second."
        )

    def open_scan(self) -> Scan | None:
        """The Scan whose Scan or Copy Test job is queued or running, if any: one at a time (AD-5)."""
        return next((scan for scan in self._store.scans() if _open(scan)), None)

    def estimate(self, size: str) -> str | None:
        """The rough time estimate for this many Wallets, or None when the number is not allowed or offline."""
        number, error = _check_size(size.strip())
        if self._jobs is None or self._sample_size is not None or error is not None or number is None:
            return None
        planned = planned_requests(number)
        for scan in self._store.scans():  # newest first: the last finished Scan whose time is known
            finished = scan.step is ScanStep.DONE and not scan.data_rebuilt
            seconds, copy = self._pace(scan) if finished else (None, False)
            if seconds:
                time = phrases.rough_time(planned * seconds / planned_requests(scan.size, copy=copy))
                return f"Rough estimate: {time}, based on your last Scan"
        unit = "request" if self._rate == 1 else "requests"
        return f"Rough estimate: {phrases.rough_time(planned / self._rate)} at {self._rate:g} {unit} per second"

    # --- helpers ---------------------------------------------------------------------------------

    def _pace(self, scan: Scan) -> tuple[int | None, bool]:
        """A finished Scan's known time in seconds, and whether that time covers its price requests.

        The Scan's own runs always count. Its Copy Test jobs (Story 6.2) count only once it has its Copy
        Test and their time is known: a stopped or failed attempt on a Scan that still has none, or one
        the app was closed on, leaves the Scan's own time as it was, measured without the price requests.
        """
        own = self._store.scan_seconds(scan.scan_id)
        if not own or not scan.copied:
            return own, False
        later = self._store.scan_seconds(scan.scan_id, kind=COPY_TEST)
        if later is None:
            return own, False
        if later:
            return own + later, True
        return own, True  # no Copy Test job: the Scan ran the Copy phase itself

    def _today(self) -> date:
        return datetime.fromtimestamp(self._store.now(), UTC).date()

    def _check_date(self, text: str) -> tuple[date | None, str | None]:
        if not _ISO_DAY.fullmatch(text):
            return None, NO_DATE
        try:
            day = date.fromisoformat(text)
        except ValueError:
            return None, NO_DATE
        return day, NOT_PAST if day >= self._today() else None

    def _recent(self, day: date) -> bool:
        return (self._today() - day) < WARN_DAYS * _DAY

    def _form(self, form: NewScanForm | None, *, running: bool) -> NewScanForm:
        today = self._today()
        days = {"today": today.isoformat(), "latest": (today - _DAY).isoformat()}
        if self._sample_size is not None:  # Offline Mode: fixed values, read-only, no estimate (UX-DR30)
            return NewScanForm(SAMPLE_CUTOFF, WHOLE_SAMPLE, read_only=True, blocked=running, **days)
        form = form or NewScanForm("", str(DEFAULT_SIZE))
        return replace(form, estimate=self.estimate(form.size), blocked=running, **days)

    def _row(self, scan: Scan, watchlist: int, *, resumable: bool) -> ScanRow:
        cutoff = phrases.long_date(cutoff_day(scan.cutoff))
        finished = scan.step is ScanStep.DONE
        can_resume = (
            resumable and not finished and not scan.data_rebuilt and scan.job is not None
            and scan.job.status in (JobStatus.STOPPED, JobStatus.INTERRUPTED)
        )
        return ScanRow(
            scan.scan_id,
            phrases.run_date(scan.as_of),
            cutoff,
            phrases.count(scan.size),
            phrases.count(watchlist) if finished else None,
            watchlist_label(watchlist, cutoff) if finished else None,
            status_text(scan),
            f"Resume Scan (Cut-off Date {cutoff})" if can_resume else None,
        )


def status_text(scan: Scan) -> str:
    """The Scan list's status column (UX-DR31, EXPERIENCE.md *Scan stopped*, *Scan list*). A finished Scan's
    status says whether it has a Copy Test, and what became of a Copy Test job for it (Story 6.4)."""
    job = scan.job
    if scan.step is ScanStep.DONE:
        if scan.copied:
            return FINISHED
        state = copy_job_state(scan)
        return NO_COPY_TEST if state is None else COPY_TEST_STATE + state
    if scan.data_rebuilt:
        return "Data rebuilt, cannot resume"
    if job is None or job.status is JobStatus.QUEUED:
        return "Waiting to start"
    if job.status is JobStatus.RUNNING:
        return f"Running: {job.message}"
    if job.status is JobStatus.INTERRUPTED:
        return f"Interrupted{_at(job)}"
    if job.status is JobStatus.STOPPED:
        return f"Stopped{_at(job)}: {JOB_ENDED[JobStatus.STOPPED]}"
    return "Failed"  # failed, or a job marked done on a Scan that never finished


def copy_job_state(scan: Scan) -> str | None:
    """What became of the last Copy Test job of a finished Scan that still has no Copy Test, in the words after
    "Copy Test": "waiting to start", "running", "stopped at 1,200 of 18,000: Polymarket did not answer",
    "interrupted at 1,200 of 18,000", "failed". None when its latest job is not a Copy Test job, or is one that
    ended without a Copy Test and without an error."""
    job = scan.job
    if job is None or job.kind != COPY_TEST:
        return None
    if job.status is JobStatus.QUEUED:
        return "waiting to start"
    if job.status is JobStatus.RUNNING:
        return "running"
    if job.status is JobStatus.STOPPED:
        return f"stopped{_at(job)}: {JOB_ENDED[JobStatus.STOPPED]}"
    if job.status is JobStatus.INTERRUPTED:
        return f"interrupted{_at(job)}"
    return "failed" if job.status is JobStatus.FAILED else None


def _at(job: Job) -> str:
    """How far a job got, when it had a count: " at 84 of 200"."""
    return f" at {phrases.of_total(job.done, job.total)}" if job.total > 0 else ""


def planned_requests(size: int, *, copy: bool = True) -> int:
    """The requests a Scan of `size` Wallets plans today (Edvard, 2026-11-26): the Gamma list, the Market
    reads, 3 x N before parts, N after parts and the Copy phase's price requests (Story 6.2). `copy` False
    leaves the price requests out: what a Scan without a Copy Test did."""
    planned = GAMMA_LIST_PAGES + MARKET_COUNT * MARKET_REQUESTS + (SHORTLIST_FACTOR + 1) * size * PART_REQUESTS
    return planned + (size * COPY_REQUESTS if copy else 0)


def _check_size(text: str) -> tuple[int | None, str | None]:
    if not _WHOLE.fullmatch(text) or not MIN_SIZE <= int(text) <= MAX_SIZE:
        return None, BAD_SIZE
    return int(text), None


def _open(scan: Scan) -> bool:
    return scan.job is not None and scan.job.status in (JobStatus.QUEUED, JobStatus.RUNNING)


def _running(scan_id: int, job: Job) -> RunningScan:
    title = f"{job.done}/{job.total} · {RUNNING_TITLE}" if job.total > 0 else PAGE_TITLE
    return RunningScan(
        scan_id, job.id, job.message, job.done, job.total,
        COPY_RUNNING_INFO if job.kind == COPY_TEST else RUNNING_INFO, title,
    )
