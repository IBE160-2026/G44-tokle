"""The Copy Test page of one finished Scan, and the start of a Copy Test for a Scan that has none (FR-18,
UX-DR33, UX-DR36, UX-DR37, AD-5, AD-22; Story 6.4).

The page shows what the Scan stored (Stories 6.2 and 6.3): the Random Group Check's counts, then the follower
numbers of each Before-Cut-off Passer. Nothing is priced, tested or drawn here. A Scan with no Copy Test gets a
"Run Copy Test" button instead, which queues the Copy phase as a job through the Scans page's job queue.

The Copy p-value is not shown, in any wording, and neither is the Passers' average Follower Return (Edvard,
2026-11-28): the Random Group Check failed its shared-Markets gate (FR-18b), so no Copy Verdict is shown but
*Not enough data*, and a percentage beside a list of traders would read as proof. The README has the numbers.

The maths is in `core/copytest`, the phase in `services/scan`. Words and numbers come from `core/phrases`
(AD-25); the template only places them.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from liquidoracle.core import phrases
from liquidoracle.core.copytest import COPY_DELAYS, MAIN_COPY_DELAY, MIN_GROUPS, SAMPLE_SIZE, shown_verdict
from liquidoracle.core.holdup import MIN_AFTER_BETS, group_of
from liquidoracle.data.store import SCAN_BEFORE, SCAN_WHOLE, JobStatus, Scan, Store
from liquidoracle.data.window import cutoff_day
from liquidoracle.records import PASSERS, CopyCheck, CopyResult, CopyVerdict, Verdict
from liquidoracle.services.holdup import NO_PASSERS, PILL_TONE, WHO, Figure
from liquidoracle.services.lookup import short_address
from liquidoracle.services.scans_page import ScansPage, copy_job_state
from liquidoracle.services.watchlist import (
    FROM_COPY,
    NOT_FULLY_READ,
    NOT_FULLY_READ_TIP,
    TAB_COPY,
    ScanHeader,
    finished_scan,
    scan_header,
)

_MAIN = phrases.copy_delay(MAIN_COPY_DELAY)  # "5 min"
_MINUTES = [delay // 60 for delay in COPY_DELAYS]
_DELAYS = f"{', '.join(str(m) for m in _MINUTES[:-1])} and {_MINUTES[-1]} minutes"  # "1, 5 and 30 minutes"

# --- the Random Group Check card (FR-18b, UX-DR36) ---------------------------------------------------------
CHECK_TITLE = "Random Group Check"
CHECK_SUB = (
    f"At the Main Copy Delay, {_MAIN}. The Copy Pool is every Wallet of this Scan with at least "
    f"{MIN_AFTER_BETS} bets priced there, Passers included."
)
# The one sentence in place of a Copy Verdict when the check drew its groups (Edvard, 2026-11-28).
NO_VERDICT = (
    "The Random Group Check gives no verdict, because in the app's own tests it passed by luck too often when "
    "Passers share Markets; the README says why."
)
NO_PASSER_IN_POOL = "No Passer has enough priced bets after the Cut-off Date."  # EXPERIENCE.md, word for word
FIGURES = ("Wallets in the Copy Pool", "Passers in the Copy Pool", "Pool Wallets not fully read")
PILL = PILL_TONE[Verdict.NOT_ENOUGH_DATA]  # the dashed pill: the only Copy Verdict shown

# --- the per-Wallet table (FR-18a, UX-DR36) ----------------------------------------------------------------
TABLE_TITLE = "Follower PnL per Passer"
WHO_PASSERS = WHO[PASSERS]  # who a Passer is, in the Hold-up page's own line: (text, in italics) parts
# Edvard, 2026-11-29, word for word
CAPTION = (
    "These per-Wallet numbers are not luck-checked, and the Random Group Check above gives no verdict: nothing "
    "on this page says a result was more than luck."
)
UPPER_BOUND = (
    "Follower PnL adds half a cent per share for the spread and ignores the follower's own price impact. The "
    "half cent comes from large liquid Markets; thin Markets were not measured and may cost more. So it is still "
    "an upper bound."
)
SAMPLE_NOTE = (  # FR-18a: what "priced N of M" counts, and that the numbers rest on a sample
    f"\"priced N of M\" counts the bets that got a price at {_MAIN}, out of all the Wallet's resolved bets after the "
    f"Cut-off Date. The numbers rest on a sample: at most {phrases.count(SAMPLE_SIZE)} of those bets are drawn for "
    "pricing, with the Seed."
)
# Offline Mode only (Edvard, 2026-11-29, after the review). Not the Hold-up page's sentence: that one says the
# Passers were "built to have skill", and this table also lists the coin-flippers that passed by luck.
# `test_fr18_the_offline_scans_copy_test_page` fails if a real Wallet is listed.
OFFLINE_NOTE = (
    "On the Sample Dataset, every Passer listed here is a made-up Wallet, not a real trader: no real Wallet passed "
    "before the Cut-off Date. Some are coin-flippers that passed by luck."
)
ORDER_NOTE = "Listed by Wallet address, not by result."  # Edvard, 2026-11-28: the table is not a ranking
# A Wallet is listed for its bets before the Cut-off Date, but the Verdict a row opens is the Scan's whole result.
VERDICT_NOTE = "A row opens that Wallet's Verdict for the whole Scan, which also counts its bets after the Cut-off Date."
EXTRA = "Extra information"  # FR-18a: the tag on every Copy Delay but the main one
COLUMNS = ("Follower PnL", "Follower Return", "Own Real PnL")  # under each Copy Delay
PRICED_HEADER = "Bets priced"
NOTHING_PRICED = "nothing priced"  # what a dash in a number cell is read aloud as
TAG, TAG_TIP = NOT_FULLY_READ, NOT_FULLY_READ_TIP  # a Wallet whose data was not read in full, as on the Watchlist (AD-9)

# --- a Scan with no Copy Test: the button's card (FR-18, AD-5; Edvard, 2026-11-28) -------------------------
START_TITLE = "No Copy Test yet"
CANNOT_TITLE = "No Copy Test"  # a Scan that cannot get one: no "yet", no button and no word about pressing one
START_LEDE = (
    "This Scan finished without a Copy Test. A Copy Test looks up what the bets its Wallets made after the Cut-off "
    f"Date cost {_DELAYS} later, on the data this Scan stored. It starts only when you press the button."
)
BUTTON = "Run Copy Test"
REBUILT = "This Scan's stored data was rebuilt, so a Copy Test cannot be run for it."
# The button is unavailable while a Scan or Copy Test is queued or running: this Scan's own job, or another's.
BLOCKED_OWN = "This Scan's Copy Test is {state}. The Scans page shows how far it got."
BLOCKED_OTHER = "Another Scan or Copy Test is waiting or running. This one can start when it finishes."
LAST = "The last Copy Test {state}. Running it again reuses the prices already stored."
_PASSIVE = "interrupted"  # the one state that reads "was …" in that sentence
_OPEN = (JobStatus.QUEUED, JobStatus.RUNNING)


@dataclass(frozen=True, slots=True)
class CheckCard:
    """The Random Group Check's card. Never a Copy p-value, and no Copy Verdict but *Not enough data*."""

    verdict: str  # "Not enough data", or "" when the check drew its groups
    line: str  # the reason for *Not enough data*, or the no-verdict sentence
    figures: tuple[Figure, ...]
    shared: str  # "0 of the Passers' 300 Markets are shared by two or more Passers."


@dataclass(frozen=True, slots=True)
class DelayHead:
    """One Copy Delay's column group in the table's header."""

    label: str  # "5 min"
    extra: bool  # tagged "Extra information": every delay but the main one


@dataclass(frozen=True, slots=True)
class CopyRow:
    """One Before-Cut-off Passer in the table (FR-18a)."""

    address: str
    short_address: str
    link_label: str  # "Open Verdict for Wallet 0x1a2b…9f0e"
    priced: str  # "priced 97 of 250": sampled Positions priced at the Main Copy Delay, of all its after Positions
    not_fully_read: bool
    cells: tuple[str, ...]  # per Copy Delay: Follower PnL, Follower Return, own Real PnL; "" where nothing was priced


@dataclass(frozen=True, slots=True)
class StartCard:
    """What the tab shows for a Scan that has no Copy Test."""

    last: str  # what became of the last Copy Test job, if one stopped, was interrupted or failed
    cannot: str  # why no Copy Test can be run (the Scan's data was rebuilt): then there is no button
    estimate: str  # what the button starts; "" in Offline Mode, where nothing is requested
    blocked: str  # why the button is unavailable now; "" when it can be pressed


@dataclass(frozen=True, slots=True)
class CopyTestView:
    header: ScanHeader
    title: str  # the tab title: "Copy Test · 1 Jul 2025 · LiquidOracle"
    start: StartCard | None  # set, and nothing else below, for a Scan with no Copy Test
    check: CheckCard | None = None
    delays: tuple[DelayHead, ...] = ()
    rows: tuple[CopyRow, ...] = ()  # empty: the Scan has no Before-Cut-off Passer
    left_out: str = ""  # "3 positions left out at 5 min, 1 at 30 min: no recorded price."
    offline_note: str = ""  # what the page adds in Offline Mode; the web layer knows the mode (AD-13)
    seed: str = ""  # "Seed 44"
    from_page: str = FROM_COPY  # what a row's link carries, so its Verdict page links back here (UX-DR37)


class CopyTests:
    """The Copy Test pages over one run's store (AD-13). Reading is all a page does; `start` queues a job
    through the Scans page's service, which holds the job queue in a live run and in Offline Mode alike."""

    def __init__(self, store: Store, scans: ScansPage) -> None:
        self._store = store
        self._scans = scans

    def view(self, scan_id: int) -> CopyTestView | None:
        """The Copy Test page of a finished Scan; None for an unknown or unfinished Scan."""
        scan = finished_scan(self._store, scan_id)
        if scan is None:
            return None
        results = self._store.scan_results(scan_id)
        header = scan_header(self._store, scan, [r for r in results if r.scope == SCAN_WHOLE])
        title = f"{TAB_COPY} · {phrases.short_date(cutoff_day(scan.cutoff))} · LiquidOracle"
        check = self._store.copy_check(scan_id)
        if check is None:
            return CopyTestView(header, title, self._start(scan))
        # The Before-Cut-off Passers by the Scan's own rule (`services.scan.copy_wallets`): each has a Copy row,
        # also one with nothing to price. The store hands the rows back in address order.
        passers = {r.wallet for r in results if r.scope == SCAN_BEFORE and group_of(Verdict(r.verdict)) == PASSERS}
        copies = [copy for copy in self._store.copy_results(scan_id) if copy.wallet in passers]
        return CopyTestView(
            header,
            title,
            start=None,
            check=_check_card(check),
            delays=tuple(DelayHead(phrases.copy_delay(delay), delay != MAIN_COPY_DELAY) for delay in COPY_DELAYS),
            rows=tuple(_row(copy) for copy in copies),
            left_out=phrases.positions_left_out(
                [(delay, sum(copy.at(delay).left_out for copy in copies)) for delay in COPY_DELAYS]
            ),
            offline_note=OFFLINE_NOTE if copies else "",
            seed=f"Seed {scan.seed}",
        )

    def start(self, scan_id: int) -> bool:
        """Queue the Scan's Copy Test (the button's POST). False when nothing was queued: it changes nothing
        for an unknown or unfinished Scan, one that has a Copy Test or was rebuilt, or while a job is open."""
        return self._scans.start_copy_test(scan_id)

    def _start(self, scan: Scan) -> StartCard:
        if scan.data_rebuilt:  # no frozen snapshots to price from (AD-6)
            return StartCard(last="", cannot=REBUILT, estimate="", blocked="")
        state = copy_job_state(scan)
        own_open = scan.job is not None and scan.job.status in _OPEN  # a finished Scan's open job is its Copy Test
        blocked = ""
        if own_open and state is not None:
            blocked = BLOCKED_OWN.format(state=state)
        elif self._scans.open_scan() is not None:
            blocked = BLOCKED_OTHER
        ended = "" if state is None or own_open else f"was {state}" if state.startswith(_PASSIVE) else state
        return StartCard(
            last=LAST.format(state=ended) if ended else "",
            cannot="",
            estimate=self._scans.copy_estimate(scan.size) or "",
            blocked=blocked,
        )


def _check_card(check: CopyCheck) -> CheckCard:
    not_enough = shown_verdict(check) is CopyVerdict.NOT_ENOUGH_DATA  # else the check drew its groups
    if not not_enough:
        line = NO_VERDICT
    elif check.passers == 0:
        line = NO_PASSER_IN_POOL
    else:
        groups = math.comb(check.pool, check.passers)
        line = (
            f"Only {phrases.count(groups)} possible {'group' if groups == 1 else 'groups'}; "
            f"at least {phrases.count(MIN_GROUPS)} are needed."
        )
    values = (check.pool, check.passers, check.not_fully_read)
    return CheckCard(
        verdict=CopyVerdict.NOT_ENOUGH_DATA.value if not_enough else "",
        line=line,
        figures=tuple(Figure(label, phrases.count(value)) for label, value in zip(FIGURES, values, strict=True)),
        shared=_shared(check.shared_markets, check.passer_markets),
    )


def _shared(shared: int, markets: int) -> str:
    """FR-18b: how many of the Passers' Copy Sample Markets two or more Passers hold."""
    return (
        f"{phrases.count(shared)} of the Passers' {phrases.count(markets)} {'Market' if markets == 1 else 'Markets'} "
        f"{'is' if shared == 1 else 'are'} shared by two or more Passers."
    )


def _row(copy: CopyResult) -> CopyRow:
    short = short_address(copy.wallet)
    cells: list[str] = []
    for delay in COPY_DELAYS:
        result = copy.at(delay)
        earned = result.follower_return
        if result.priced == 0 or earned is None:
            cells += ["", "", ""]
        else:
            cells += [phrases.money(result.follower_pnl), phrases.follower_return(earned), phrases.money(result.own_pnl)]
    return CopyRow(
        address=copy.wallet,
        short_address=short,
        link_label=f"Open Verdict for Wallet {short}",
        # N is what got a price at the Main Copy Delay, not the sample's size (Edvard, 2026-11-29): a Wallet whose
        # sampled bets have no recorded price reads "priced 0 of 100", beside its row of dashes.
        priced=f"priced {phrases.count(copy.at(MAIN_COPY_DELAY).priced)} of {phrases.count(copy.after_positions)}",
        not_fully_read=copy.not_fully_read,
        cells=tuple(cells),
    )

