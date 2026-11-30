"""The Copy Test page of a finished Scan, its tab, its "Run Copy Test" button and the Verdict page a row opens
(FR-18, FR-18a, FR-18b, UX-DR33, UX-DR36, UX-DR37, AD-5, AD-13, AD-22; Story 6.4).

The page only shows what a Scan stored (Stories 6.2 and 6.3), so most tests write a finished Scan's rows straight
into the database (`hand_scan`) and give it a Copy Test through the store (`save_copy_test`), for exact numbers.
Three tests use a Scan the worker ran: the offline Scan of the committed Sample Wallets, and a planted Scan that
gets its Copy Test from the button. No socket is opened (AD-17).
"""

from __future__ import annotations

import re
import sqlite3
from html import unescape
from collections.abc import Iterator
from pathlib import Path

import pytest
from flask.testing import FlaskClient
from markupsafe import escape
from test_copytest import Planted, copy_cast
from test_holdup import BUILT_TO_HOLD_UP, SEED, address, offline_scan  # noqa: F401
from test_holdup_page import comparison, hand_groups, passers
from test_watchlist import Row, hand_scan, wallet, web_over

from liquidoracle.core import copytest as core
from liquidoracle.core import holdup, phrases
from liquidoracle.data import offline as offline_module
from liquidoracle.data.offline import OfflineClient
from liquidoracle.data.store import COPY_TEST, JobStatus, Store
from liquidoracle.records import CopyCheck, CopyResult, CopyTest, CopyVerdict, FollowerResult, Verdict
from liquidoracle.services import copytest as page
from liquidoracle.services import holdup as holdup_page
from liquidoracle.services import scan as scan_module
from liquidoracle.services.copytest import CopyTests
from liquidoracle.services.jobs import Jobs
from liquidoracle.services.lookup import Lookup
from liquidoracle.services.scans_page import ScansPage
from liquidoracle.settings import Settings
from liquidoracle.web import create_app

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src" / "liquidoracle"
ONE, FIVE, THIRTY = core.COPY_DELAYS
NO_EVIDENCE = Verdict.NO_EVIDENCE.value
CAPTION = (
    "These per-Wallet numbers are not luck-checked, and the Random Group Check above gives no verdict: nothing on "
    "this page says a result was more than luck."
)
UPPER_BOUND = (
    "Follower PnL adds half a cent per share for the spread and ignores the follower's own price impact. The half "
    "cent comes from large liquid Markets; thin Markets were not measured and may cost more. So it is still an upper "
    "bound."
)
# The words that would carry the luck number, or a verdict the page must not give (Edvard, 2026-11-28).
NEVER = ("draws", "random groups did", "no random group", "p-value", CopyVerdict.BEAT_RANDOM.value, CopyVerdict.NO_BETTER.value)
# A check that drew its groups: a Copy p-value of 40/10,001, which would read "0.4%", and a score that would read "12.3%".
DREW = CopyCheck(pool=3, passers=2, score=0.1234, drawn=10_000, at_or_above=39, p_value=40 / 10_001,
                 shared_markets=100, passer_markets=130, not_fully_read=1)
TOO_FEW = CopyCheck(pool=3, passers=2, score=0.1234, drawn=0, at_or_above=None, p_value=None,
                    shared_markets=1, passer_markets=1, not_fully_read=0)  # 3 possible groups of 2 from a Pool of 3


def at(delay: int, pnl: float, spent: float, own: float, *, priced: int = 100, left_out: int = 0) -> FollowerResult:
    return FollowerResult(delay, priced, left_out, pnl, spent, own)


def nothing(delay: int, left_out: int = 0) -> FollowerResult:
    return FollowerResult(delay, 0, left_out, 0.0, 0.0, 0.0)


def copied(n: int, *delays: FollowerResult, after: int = 250, sampled: int = 100, unread: bool = False) -> CopyResult:
    """Wallet `n`'s Copy rows; by default in profit at every delay, less the later the copy."""
    return CopyResult(wallet(n), after, sampled, unread, delays or (
        at(ONE, 1_240.4, 4_000.0, 2_000.0), at(FIVE, 500.0, 4_000.0, 2_000.0), at(THIRTY, -160.0, 4_000.0, 2_000.0),
    ))


# Three Wallets: 1 and 2 passed before the Cut-off Date, 3 did not but was priced (it is in the Copy Pool).
ROWS = [Row(wallet(2)), Row(wallet(1)), Row(wallet(3), verdict=NO_EVIDENCE, p_value=0.4)]
COPIES = (
    copied(1),
    copied(2, at(ONE, 90_000.0, 100_000.0, 95_000.0, priced=97, left_out=3), at(FIVE, -3_456.7, 100_000.0, 95_000.0, priced=97, left_out=3),
           nothing(THIRTY, left_out=100), unread=True),
    copied(3, at(ONE, 7.0, 70.0, 7.0), at(FIVE, 7.0, 70.0, 7.0), at(THIRTY, 7.0, 70.0, 7.0), after=40, sampled=40),
)


@pytest.fixture
def path(tmp_path: Path) -> Path:
    return tmp_path / "live.db"


@pytest.fixture
def store(path: Path) -> Iterator[Store]:
    made = Store(path)
    yield made
    made.close()


def copy_scan(path: Path, store: Store, check: CopyCheck | None = DREW, *, rows: list[Row] | None = None,
              copies: tuple[CopyResult, ...] = COPIES, seed: int = SEED, step: str = "done") -> int:
    """A finished Scan written by hand, with this Copy Test stored through the store; `check` None leaves it without one."""
    scan_id = hand_scan(path, ROWS if rows is None else rows, seed=seed, step=step)
    if check is not None:
        store.save_copy_test(scan_id, CopyTest(copies, check))
    return scan_id


def pages_over(store: Store, *, offline: bool = False, rate: float = 5.0) -> tuple[FlaskClient, ScansPage, CopyTests]:
    """The app over this store with a job queue, live or in Offline Mode, and the two services behind the page."""
    jobs = Jobs(store)
    scans = ScansPage(store, jobs=jobs, seed=SEED, rate=rate, sample_size=(lambda: 12) if offline else None)
    lookup = Lookup(OfflineClient([]), store, seed=SEED) if offline else Lookup(None, store, seed=SEED, jobs=jobs)
    return create_app(Settings(offline=offline), lookup, scans).test_client(), scans, CopyTests(store, scans)


def view_of(store: Store, scan_id: int) -> page.CopyTestView:
    view = pages_over(store)[2].view(scan_id)
    assert view is not None
    return view


def get(web: FlaskClient, scan_id: int) -> str:
    reply = web.get(f"/scans/{scan_id}/copy-test")
    assert reply.status_code == 200, reply.status_code
    return reply.get_data(as_text=True)


def text(html: str) -> str:
    """What a reader sees: the tags gone, `&#39;` an apostrophe again."""
    return unescape(" ".join(re.sub(r"<[^>]+>", " ", html).split()))


def section(html: str, title_id: str) -> str:
    found = re.search(rf'<section class="card[^"]*" aria-labelledby="{title_id}">(.*?)</section>', html, re.S)
    assert found, title_id
    return found.group(1)


def body_rows(html: str) -> list[list[str]]:
    body = re.search(r"<tbody>(.*?)</tbody>", html, re.S)
    assert body
    return [[text(cell) for cell in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)] for row in re.findall(r"<tr>(.*?)</tr>", body.group(1), re.S)]


def jobs_of(path: Path) -> list[tuple[str, str]]:
    with sqlite3.connect(path) as db:
        found = db.execute("SELECT kind, status FROM job ORDER BY id").fetchall()
    db.close()
    return found


# --- the Random Group Check card (FR-18b, UX-DR36) ----------------------------------------------------------


def test_fr18b_a_check_that_drew_shows_its_counts_and_no_luck_number(store: Store, path: Path) -> None:
    """FR-18b, UX-DR36 (matrix "The check drew"; Edvard, 2026-11-28): a stored check with a Copy p-value shows no pill,
    the one no-verdict sentence, the Pool's size, the Passers in it, the Pool Wallets not fully read and the
    shared-Markets sentence. The page holds no "0.4%", no "draws", no "random groups did", no Copy Verdict's name,
    and not the Passers' average Follower Return (12.3% here) either."""
    scan_id = copy_scan(path, store)
    assert core.copy_verdict(DREW) is CopyVerdict.BEAT_RANDOM  # what the page does not say
    card = view_of(store, scan_id).check
    assert card is not None and card.verdict == "" and card.line == page.NO_VERDICT
    assert [(f.label, f.value) for f in card.figures] == [
        ("Wallets in the Copy Pool", "3"), ("Passers in the Copy Pool", "2"), ("Pool Wallets not fully read", "1"),
    ]
    assert card.shared == "100 of the Passers' 130 Markets are shared by two or more Passers."
    html = get(web_over(store), scan_id)
    check = section(html, "copy-check-title")
    assert "verdict-pill" not in check and page.NO_VERDICT in text(check) and card.shared in text(check)
    assert re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", check) == [(f.label, f.value) for f in card.figures]
    shown = text(html)
    for words in (*NEVER, "0.4%", "0.39", "0.40", "12.3%", "10,001"):
        assert words not in shown, words
    for words in ("39", "10,000", "%"):  # the stored count, the draws, and any percentage: not in the check's card
        assert words not in text(check), words
    assert phrases.follower_return(DREW.score) == "12.3%"  # the number that is not there


def test_fr18b_the_copy_verdict_switch_is_off_and_the_page_is_planned_for_that(
    store: Store, path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FR-18b, AD-20 (Edvard, 2026-11-28): this page is planned for a Random Group Check that gives no Copy Verdict.
    Turning the switch on is a plan change that plans the page again, so this test fails if it is on. The page's
    module and template name neither of the two other Copy Verdicts, and even with the switch forced on the page
    shows no pill for a check that drew."""
    assert core.COPY_VERDICT_SHOWN is False, "the Copy Test page must be planned again before a Copy Verdict is shown"
    sources = (SRC / "services" / "copytest.py").read_text(encoding="utf-8") + (SRC / "web" / "templates" / "copytest.html").read_text(encoding="utf-8")
    for verdict in (CopyVerdict.BEAT_RANDOM, CopyVerdict.NO_BETTER):
        assert verdict.value not in sources and verdict.name not in sources
    scan_id = copy_scan(path, store)
    monkeypatch.setattr(core, "COPY_VERDICT_SHOWN", True)
    html = get(web_over(store), scan_id)
    assert "verdict-pill" not in html and CopyVerdict.BEAT_RANDOM.value not in html


@pytest.mark.parametrize(
    ("check", "reason"),
    [
        (CopyCheck(2, 2, 0.05, 0, None, None, 0, 300, 0), "Only 1 possible group; at least 1,000 are needed."),
        (CopyCheck(6, 3, 0.05, 0, None, None, 0, 300, 0), "Only 20 possible groups; at least 1,000 are needed."),
        (TOO_FEW, "Only 3 possible groups; at least 1,000 are needed."),
        (CopyCheck(3, 0, None, 0, None, None, 0, 300, 0), "No Passer has enough priced bets after the Cut-off Date."),
    ],
)
def test_fr18b_not_enough_data_is_shown_with_its_reason(store: Store, path: Path, check: CopyCheck, reason: str) -> None:
    """FR-18b, UX-DR36 (matrix "Offline Scan", "No Passer in the Pool"; EXPERIENCE.md *Copy Verdict Not enough data*):
    a check that drew nothing shows the dashed *Not enough data* pill, read as "Copy Verdict: Not enough data" and
    without dots, and says why: too few possible groups (counted from the Pool and its Passers), or no Passer in
    the Pool. The counts and the table are still shown."""
    copies = (*COPIES, *(copied(n) for n in range(4, 4 + max(0, check.pool - len(COPIES)))))
    scan_id = copy_scan(path, store, check, copies=copies)
    card = view_of(store, scan_id).check
    assert card is not None and (card.verdict, card.line) == ("Not enough data", reason)
    html = get(web_over(store), scan_id)
    check_html = section(html, "copy-check-title")
    assert ('<span class="verdict-pill is-none"><span><span class="visually-hidden">Copy Verdict: </span>'
            "Not enough data</span></span>") in check_html
    assert "pill-dot" not in check_html and reason in text(check_html) and page.NO_VERDICT not in text(html)
    assert f"<dd>{check.pool}</dd>" in check_html and f"<dd>{check.passers}</dd>" in check_html
    assert len(body_rows(html)) == 2  # the two Passers' rows are still there


def test_fr18b_the_shared_markets_sentence_counts_in_words() -> None:
    """FR-18b, AD-25: the shared-Markets sentence with none, one and many, and one Market."""
    assert page._shared(0, 300) == "0 of the Passers' 300 Markets are shared by two or more Passers."
    assert page._shared(1, 1_300) == "1 of the Passers' 1,300 Markets is shared by two or more Passers."
    assert page._shared(1, 1) == "1 of the Passers' 1 Market is shared by two or more Passers."
    assert page._shared(1_040, 1_300) == "1,040 of the Passers' 1,300 Markets are shared by two or more Passers."


# --- the per-Wallet table (FR-18a, UX-DR36) -----------------------------------------------------------------


def test_fr18a_the_table_has_one_row_per_passer_in_address_order(store: Store, path: Path) -> None:
    """FR-18a, UX-DR36 (Edvard, 2026-11-28): one row per Before-Cut-off Passer, in Wallet address order although the
    second made far more, and none for a priced Wallet that did not pass. Each row says "priced N of M" and, per
    Copy Delay, Follower PnL, Follower Return (one decimal, a real minus sign) and the Wallet's own Real PnL on the
    same Positions; a delay with nothing priced shows three dashes, read as "nothing priced". N is the sampled bets
    that got a price at 5 minutes, M every bet the Wallet made after the Cut-off Date."""
    scan_id = copy_scan(path, store)
    view = view_of(store, scan_id)
    assert [row.address for row in view.rows] == [wallet(1), wallet(2)]
    first, second = view.rows
    # "priced N of M": N got a price at 5 min (Edvard, 2026-11-29), so 97 where 3 of the 100 sampled were left out
    assert first.priced == "priced 100 of 250" and second.priced == "priced 97 of 250" and not first.not_fully_read
    assert first.cells == ("$1,240", "31.0%", "$2,000", "$500", "12.5%", "$2,000", f"{phrases.MINUS}$160", f"{phrases.MINUS}4.0%", "$2,000")
    assert second.cells == ("$90,000", "90.0%", "$95,000", f"{phrases.MINUS}$3,457", f"{phrases.MINUS}3.5%", "$95,000", "", "", "")
    assert second.not_fully_read and second.link_label == "Open Verdict for Wallet 0x0000…0002"
    assert [(d.label, d.extra) for d in view.delays] == [("1 min", True), ("5 min", False), ("30 min", True)]
    html = get(web_over(store), scan_id)
    rows = body_rows(html)
    assert rows[0] == ["0x0000…0001", "priced 100 of 250", *first.cells]
    assert rows[1][2:8] == list(second.cells[:6]) and rows[1][8:] == ["— nothing priced"] * 3
    assert html.count('<span aria-hidden="true">—</span><span class="visually-hidden">nothing priced</span>') == 3
    assert wallet(3) not in html and "0x0000…0003" not in html


def test_fr18a_a_passer_is_one_by_its_bets_before_the_cut_off_date(store: Store, path: Path) -> None:
    """FR-18a, FR-17 (found by a planted fault, Story 6.4: no test told the two results apart): the table lists the
    Wallets rated *Skilled (high confidence)* on their bets before the Cut-off Date, the rule the Copy phase and
    the Hold-up Test use. A Wallet that passed before and reads otherwise over the whole Scan is listed; one that
    is only *Skilled* over the whole Scan is not."""
    scan_id = copy_scan(path, store)
    with sqlite3.connect(path) as db:
        for scope, address_, verdict in (("scan_whole", wallet(1), NO_EVIDENCE), ("scan_before", wallet(2), NO_EVIDENCE)):
            db.execute(
                "UPDATE scan_result SET verdict = ?, p_value = 0.4 WHERE scan_id = ? AND scope = ? AND wallet = ?",
                (verdict, scan_id, scope, address_),
            )
    db.close()
    assert [row.address for row in view_of(store, scan_id).rows] == [wallet(1)]


def test_ux_dr36_the_tables_header_tags_and_fixed_sentences(store: Store, path: Path) -> None:
    """UX-DR36, FR-18a, AD-25 (Edvard, 2026-11-29): the caption and the upper-bound sentence are the approved words;
    the 1- and 30-minute column groups carry "Extra information" and the 5-minute one does not; the header names
    each number under each delay; the table sits in a focusable scroll region named by its title and is described
    by the caption; under it stand the sample note and that the order is by address."""
    assert page.CAPTION == CAPTION and page.UPPER_BOUND == UPPER_BOUND
    assert page.SAMPLE_NOTE == (
        "\"priced N of M\" counts the bets that got a price at 5 min, out of all the Wallet's resolved bets after the "
        "Cut-off Date. The numbers rest on a sample: at most 100 of those bets are drawn for pricing, with the Seed."
    )
    assert str(core.SAMPLE_SIZE) in page.SAMPLE_NOTE and "half a cent" in page.UPPER_BOUND and core.SPREAD_ALLOWANCE == 0.005
    html = get(web_over(store), copy_scan(path, store))
    table = section(html, "copy-table-title")
    assert f'<p class="sub" id="copy-caption">{CAPTION}</p>' in table
    assert '<div class="table-scroll" role="region" aria-labelledby="copy-table-title" tabindex="0">' in table
    assert 'aria-describedby="copy-caption"' in table
    groups = re.findall(r'<th scope="colgroup" colspan="3" class="delay-head">(.*?)</th>', table, re.S)
    assert [text(g) for g in groups] == ["1 min Extra information", "5 min", "30 min Extra information"]
    assert groups[0].count('<span class="info-tag">Extra information</span>') == 1 and "info-tag" not in groups[1]
    heads = [text(h) for h in re.findall(r'<th scope="col"[^>]*>(.*?)</th>', table, re.S)]
    assert heads == ["Wallet", "Bets priced", *(["Follower PnL", "Follower Return", "Own Real PnL"] * 3)]
    shown = text(table)
    assert UPPER_BOUND in shown and page.SAMPLE_NOTE in shown and "Listed by Wallet address, not by result." in shown
    # Who a Passer is stands under the title, in the Hold-up page's line (review, Story 6.4), and the notes say
    # that the Verdict a row opens is the Scan's whole result, not the before-part rating the row is listed for.
    assert ('<p class="sub group-who copy-who">Passers: Wallets rated <em>Skilled (high confidence)</em> on their bets '
            "before the Cut-off Date.</p>") in table
    assert page.WHO_PASSERS is holdup_page.WHO[holdup.PASSERS]
    assert "A row opens that Wallet's Verdict for the whole Scan, which also counts its bets after the Cut-off Date." in shown
    assert "rank" not in shown.lower() and "sort" not in html.lower()


def test_fr18a_positions_left_out_are_counted_under_the_table(store: Store, path: Path) -> None:
    """FR-18a (matrix "Positions left out"; EXPERIENCE.md *Positions with no recorded price*): the Passers' left-out
    Positions are added up per Copy Delay into one warning under the table, read with "Warning:" first; a
    non-Passer's are not in it; with none left out there is no warning."""
    some = (
        copied(1, at(ONE, 1.0, 9.0, 1.0), at(FIVE, 1.0, 9.0, 1.0, priced=98, left_out=2), at(THIRTY, 1.0, 9.0, 1.0)),
        copied(2, at(ONE, 1.0, 9.0, 1.0), at(FIVE, 1.0, 9.0, 1.0, priced=99, left_out=1), at(THIRTY, 1.0, 9.0, 1.0, priced=99, left_out=1)),
        copied(3, nothing(ONE, 40), nothing(FIVE, 40), nothing(THIRTY, 40), after=40, sampled=40),
    )
    scan_id = copy_scan(path, store, copies=some)
    line = "3 positions left out at 5 min, 1 at 30 min: no recorded price."
    assert view_of(store, scan_id).left_out == line
    html = get(web_over(store), scan_id)
    assert re.search(r'<div class="warning copy-left-out" role="note">.*?<p><span class="visually-hidden">Warning: </span>'
                     + re.escape(line) + "</p>", html, re.S)
    clean = copy_scan(path, store, copies=(copied(1), copied(2), copied(3)))
    assert view_of(store, clean).left_out == "" and "copy-left-out" not in get(web_over(store), clean)


def test_fr18a_a_passer_with_nothing_priced_has_a_row_of_dashes(store: Store, path: Path) -> None:
    """FR-18a (matrix "A Passer with nothing priced"): a Passer with no bets after the Cut-off Date is still listed,
    "priced 0 of 0", with a dash in every number cell."""
    empty = CopyResult(wallet(2), 0, 0, False, tuple(nothing(delay) for delay in core.COPY_DELAYS))
    scan_id = copy_scan(path, store, TOO_FEW, copies=(copied(1), empty, copied(3)))
    row = view_of(store, scan_id).rows[1]
    assert (row.priced, row.cells) == ("priced 0 of 0", ("",) * 9)
    assert body_rows(get(web_over(store), scan_id))[1] == ["0x0000…0002", "priced 0 of 0", *["— nothing priced"] * 9]


def test_fr18_a_scan_with_no_passers_says_so_and_has_no_table(store: Store, path: Path) -> None:
    """FR-18, UX-DR36 (matrix "Scan with no Passers"; EXPERIENCE.md *No Before-Cut-off Passers*): when no Wallet
    passed before the Cut-off Date the table's card holds the one sentence and no table; the check's card still
    shows its counts and *Not enough data*; there is nothing for an Offline Mode note to describe."""
    nobody = [Row(wallet(1), verdict=NO_EVIDENCE, p_value=0.4), Row(wallet(2), verdict=Verdict.NOT_ENOUGH_DATA.value, p_value=None)]
    check = CopyCheck(1, 0, None, 0, None, None, 0, 0, 0)
    scan_id = copy_scan(path, store, check, rows=nobody, copies=(copied(1),))
    view = view_of(store, scan_id)
    assert view.rows == () and view.offline_note == "" and view.left_out == ""
    html = get(pages_over(store, offline=True)[0], scan_id)
    table = section(html, "copy-table-title")
    sentence = "No Wallet passed on its bets before the Cut-off Date, so the Hold-up Test and Copy Test have nothing to test."
    who = "Passers: Wallets rated Skilled (high confidence) on their bets before the Cut-off Date."
    assert text(table) == f"{page.TABLE_TITLE} {who} {sentence}" and "<table" not in html and "offline-note" not in html
    assert "No Passer has enough priced bets after the Cut-off Date." in text(section(html, "copy-check-title"))


def test_fr18a_a_not_fully_read_wallet_carries_the_watchlists_tag(store: Store, path: Path) -> None:
    """FR-18a, AD-9, UX-DR34: a Passer whose data was not read in full has the "Not fully read" tag with the
    Watchlist's tooltip, and the page then loads the tooltip's script; a page without one does not."""
    html = get(web_over(store), copy_scan(path, store))
    assert html.count('<button class="info-tag" type="button" aria-describedby="tip-2">Not fully read</button>') == 1
    assert '<span class="tooltip" role="tooltip" id="tip-2">' in html and "js/tag-tip.js" in html
    clean = copy_scan(path, store, copies=(copied(1), copied(2), copied(3)))
    assert "tag-tip" not in get(web_over(store), clean)


# --- the page as a whole (UX-DR33, AD-13, AD-15, AD-18, AD-22) ----------------------------------------------


def test_ux_dr33_the_copy_test_tab_is_the_third_and_marks_itself(store: Store, path: Path) -> None:
    """UX-DR33, UX-DR8: a Scan with its Hold-up result has three tabs, *Copy Test* last, and on its page it is the
    current one; a Scan from before the Hold-up Test has *Watchlist* and *Copy Test*. The tab title names the Cut-off
    Date; the Scan header is the Watchlist's; the top bar marks *Scan wallets* as the section, not as the page."""
    older = copy_scan(path, store)
    scan_id = copy_scan(path, store)
    hand_groups(path, scan_id, passers(), comparison())
    web = web_over(store)
    html = get(web, scan_id)
    tabs = r'<a href="([^"]+)"( aria-current="page")?>([^<]+)</a>'
    nav = re.search(r'<nav class="scan-tabs" aria-label="Scan">(.*?)</nav>', html, re.S)
    assert nav and re.findall(tabs, nav.group(1)) == [
        (f"/scans/{scan_id}/watchlist", "", "Watchlist"), (f"/scans/{scan_id}/hold-up", "", "Hold-up Test"),
        (f"/scans/{scan_id}/copy-test", ' aria-current="page"', "Copy Test"),
    ]
    two = re.search(r'<nav class="scan-tabs" aria-label="Scan">(.*?)</nav>', get(web, older), re.S)
    assert two and [label for _, _, label in re.findall(tabs, two.group(1))] == ["Watchlist", "Copy Test"]
    assert '<a href="/scans" aria-current="true">Scan wallets</a>' in html and html.count('aria-current="page"') == 1
    assert "<title>Copy Test · 1 Jul 2025 · LiquidOracle</title>" in html and "<h1>Scan of 3 Wallets</h1>" in html
    head = re.compile(r'<div class="scan-head">.*?</dl>\s*</div>', re.S)
    assert head.search(html).group(0) == head.search(web.get(f"/scans/{scan_id}/watchlist").get_data(as_text=True)).group(0)
    assert html.count("<h1") == 1 and [text(h) for h in re.findall(r"<h2[^>]*>(.*?)</h2>", html)] == [page.CHECK_TITLE, page.TABLE_TITLE]


def test_ad22_the_page_reads_the_store_and_writes_nothing(store: Store, path: Path) -> None:
    """AD-22, AD-17 (acceptance: "renders from the store alone and writes nothing"): opening the page, with sockets
    blocked as in every test, leaves every table of the database as it was, for a Scan with a Copy Test and for one
    without."""
    with_test, without = copy_scan(path, store), copy_scan(path, store, None)

    def dump() -> list[str]:
        with sqlite3.connect(path) as db:
            lines = list(db.iterdump())
        db.close()
        return lines

    before = dump()
    web = web_over(store)
    for scan_id in (with_test, without):
        assert get(web, scan_id)
    assert dump() == before


def test_ad15_the_page_names_the_scans_own_seed(store: Store, path: Path) -> None:
    """AD-15, FR-11: the Seed under the table is the Scan's, not the app's setting."""
    scan_id = copy_scan(path, store, seed=7)
    assert view_of(store, scan_id).seed == "Seed 7"
    assert '<p class="computed-on">Seed 7</p>' in get(web_over(store), scan_id)


def test_ad13_the_offline_note_shows_in_offline_mode_only(store: Store, path: Path) -> None:
    """AD-13, FR-13 (Edvard, 2026-11-29): in Offline Mode an info box over the cards says that every listed Passer
    is a made-up Wallet and that some are coin-flippers that passed by luck. A live run of the same Scan has no
    such box."""
    scan_id = copy_scan(path, store)
    assert page.OFFLINE_NOTE == (
        "On the Sample Dataset, every Passer listed here is a made-up Wallet, not a real trader: no real Wallet passed "
        "before the Cut-off Date. Some are coin-flippers that passed by luck."
    )
    # Not the Hold-up page's sentence, which says the Passers were "built to have skill" (review, Story 6.4).
    assert "built to have skill" in holdup_page.OFFLINE_PASSERS and "built to have skill" not in page.OFFLINE_NOTE
    assert view_of(store, scan_id).offline_note == page.OFFLINE_NOTE
    offline = get(pages_over(store, offline=True)[0], scan_id)
    assert f'<div class="info-box" role="note" id="offline-note"><p>{page.OFFLINE_NOTE}</p></div>' in offline
    assert offline.index('id="offline-note"') < offline.index('id="copy-check-title"')
    assert "offline-note" not in get(web_over(store), scan_id) and "made-up" not in get(web_over(store), scan_id)


@pytest.mark.parametrize("step", ["created", "markets", "shortlisted", "ranked"])
def test_fr18_an_unknown_or_unfinished_scan_has_no_copy_test_page(store: Store, path: Path, step: str) -> None:
    """FR-18, AD-5 (matrix "Unknown or unfinished Scan"): the page of a Scan that is not finished, or that does not
    exist, is *Page not found*, and a POST to it queues nothing."""
    scan_id = copy_scan(path, store, None, step=step)
    web, _, tests = pages_over(store)
    for target in (scan_id, scan_id + 99):
        assert tests.view(target) is None
        reply = web.get(f"/scans/{target}/copy-test")
        assert reply.status_code == 404 and "Page not found" in reply.get_data(as_text=True)
        posted = web.post(f"/scans/{target}/copy-test")
        assert posted.status_code == 303 and posted.headers["Location"].endswith("/scans")
        assert tests.start(target) is False
    assert jobs_of(path) == []


# --- the Verdict page a row opens (UX-DR37) -----------------------------------------------------------------


def test_ux_dr37_a_row_opens_the_verdict_with_a_back_link_to_the_copy_test(store: Store, path: Path) -> None:
    """UX-DR37 (matrix "Verdict from a table row"): a row's link carries where it came from, so the Verdict page it
    opens says "Back to Copy Test (Cut-off Date …)" and links back to this tab; the same Wallet opened from the
    Watchlist, or with an unknown origin, goes back to the Watchlist. An address in capitals keeps its origin."""
    scan_id = copy_scan(path, store)
    web = web_over(store)
    html = get(web, scan_id)
    link = f"/scans/{scan_id}/wallet/{wallet(1)}?from=copy-test"
    assert f'<a class="row-link" href="{link}" aria-label="Open Verdict for Wallet 0x0000…0001">0x0000…0001</a>' in html
    opened = web.get(link).get_data(as_text=True)
    assert (f'<a class="back-link" href="/scans/{scan_id}/copy-test"><span aria-hidden="true">← </span>'
            "Back to Copy Test (Cut-off Date 1 July 2025)</a>") in opened
    for other in ("", "?from=watchlist", "?from=elsewhere"):
        plain = web.get(f"/scans/{scan_id}/wallet/{wallet(1)}{other}").get_data(as_text=True)
        assert f'href="/scans/{scan_id}/watchlist"><span aria-hidden="true">← </span>Back to Watchlist (Cut-off Date 1 July 2025)</a>' in plain
    upper = "0x" + "A" * 40
    moved = web.get(f"/scans/{scan_id}/wallet/{upper}?from=copy-test")
    assert moved.status_code == 301 and moved.headers["Location"].endswith(f"/wallet/{upper.lower()}?from=copy-test")


# --- a Scan with no Copy Test: the button (FR-18, AD-5; Edvard, 2026-11-28) ----------------------------------


def test_fr18_a_scan_without_a_copy_test_gets_the_button_on_its_tab(store: Store, path: Path) -> None:
    """FR-18, AD-5 (matrix "Finished, no Copy Test"): the tab of a finished Scan with no Copy Test explains, says
    about how many price requests start and roughly how long they take, and has the "Run Copy Test" button in a
    form that posts to this Scan. Neither the check's card nor the table is there. The Scan list says "Finished ·
    no Copy Test", and the app has queued nothing by itself."""
    scan_id = copy_scan(path, store, None)
    web, scans, tests = pages_over(store)
    view = tests.view(scan_id)
    assert view is not None and view.check is None and view.rows == ()
    estimate = "It makes up to about 150 price requests to Polymarket (prices already stored are not asked for again): under 5 minutes at 5 requests per second."
    assert view.start == page.StartCard(last="", cannot="", estimate=estimate, blocked="")
    html = get(web, scan_id)
    card = section(html, "copy-start-title")
    assert text(card) == f"No Copy Test yet {page.START_LEDE} {estimate} Run Copy Test"
    assert "1, 5 and 30 minutes later" in page.START_LEDE and "starts only when you press the button" in page.START_LEDE
    assert f'<form action="/scans/{scan_id}/copy-test" method="post">' in card
    assert '<button class="btn-primary" id="run-copy-test" type="submit" aria-describedby="copy-estimate">Run Copy Test</button>' in card
    assert "copy-check-title" not in html and "<table" not in html and "aria-disabled" not in card
    assert scans.view().rows[0].status == "Finished · no Copy Test" and "Finished · no Copy Test" in web.get("/scans").get_data(as_text=True)
    assert jobs_of(path) == []  # opening the pages started nothing


def test_fr18_the_estimate_counts_the_forms_price_requests_and_is_left_out_offline(store: Store, path: Path) -> None:
    """FR-18, UX-DR30, AD-13: the line beside the button uses the New Scan form's assumption of price requests per
    Wallet and the set pace; in Offline Mode, where nothing is requested, there is no such line and the button
    is there all the same."""
    _, scans, _ = pages_over(store)
    assert scans.copy_estimate(200) == (
        "It makes up to about 10,000 price requests to Polymarket (prices already stored are not asked for again): about 35 minutes at 5 requests per second."
    )
    assert pages_over(store, rate=1.0)[1].copy_estimate(200) == (
        "It makes up to about 10,000 price requests to Polymarket (prices already stored are not asked for again): about 3 hours at 1 request per second."
    )
    scan_id = copy_scan(path, store, None)
    web, offline_scans, tests = pages_over(store, offline=True)
    assert offline_scans.copy_estimate(200) is None and tests.view(scan_id).start.estimate == ""
    card = section(get(web, scan_id), "copy-start-title")
    assert "copy-estimate" not in card and "price requests" not in card
    assert '<button class="btn-primary" id="run-copy-test" type="submit">Run Copy Test</button>' in card


@pytest.mark.parametrize("offline", [False, True])
def test_ad5_a_press_queues_the_copy_test_and_a_second_press_nothing(store: Store, path: Path, offline: bool) -> None:
    """AD-5, FR-18 (matrix "Button pressed", "Pressed again"; Offline Mode is the same as a live run): a press queues
    one Copy Test job and lands on the Scans page, whose box says a Copy Test is running and whose row says it is
    waiting. The tab then shows the button unavailable, outside a form, described by why. A second press, sent
    anyway, queues nothing and lands on the Scans page too."""
    scan_id = copy_scan(path, store, None)
    web, scans, tests = pages_over(store, offline=offline)
    reply = web.post(f"/scans/{scan_id}/copy-test")
    assert reply.status_code == 303 and reply.headers["Location"].endswith("/scans")
    assert jobs_of(path) == [(COPY_TEST, JobStatus.QUEUED.value)]
    listed = web.get("/scans").get_data(as_text=True)
    assert "A Copy Test is running (" in listed and "). You can start a new Scan when it finishes." in listed
    assert "A Scan is running" not in listed and scans.view().rows[0].status == "Finished · Copy Test waiting to start"
    waiting = "This Scan's Copy Test is waiting to start. The Scans page shows how far it got."
    start = tests.view(scan_id).start
    assert (start.blocked, start.last, start.cannot) == (waiting, "", "")
    card = section(get(web, scan_id), "copy-start-title")
    assert f'<div class="info-box" role="note" id="copy-blocked"><p>{escape(waiting)}</p></div>' in card
    assert ('<button class="btn-primary" id="run-copy-test" type="button" aria-disabled="true" '
            'aria-describedby="copy-blocked">Run Copy Test</button>') in card
    assert "<form" not in card
    again = web.post(f"/scans/{scan_id}/copy-test")
    assert again.status_code == 303 and again.headers["Location"].endswith("/scans") and tests.start(scan_id) is False
    assert jobs_of(path) == [(COPY_TEST, JobStatus.QUEUED.value)]
    job_id = store.scan(scan_id).job.id
    assert store.claim_job(job_id)
    assert tests.view(scan_id).start.blocked == "This Scan's Copy Test is running. The Scans page shows how far it got."


def test_ad5_the_button_is_unavailable_while_another_scan_is_open(store: Store, path: Path) -> None:
    """AD-5 (matrix "Pressed again, or another job open"): while another Scan is queued or running, the button is
    visible, unavailable and says why, and a POST queues nothing: one Scan or Copy Test at a time."""
    scan_id = copy_scan(path, store, None)
    web, scans, tests = pages_over(store)
    assert scans.open_scan() is None
    assert scans.submit("2025-07-01", "200", confirmed=False)[0].value == "started"
    assert scans.open_scan() is not None and scans.open_scan().scan_id != scan_id
    other = "Another Scan or Copy Test is waiting or running. This one can start when it finishes."
    assert tests.view(scan_id).start.blocked == other
    card = section(get(web, scan_id), "copy-start-title")
    assert other in text(card) and 'aria-disabled="true" aria-describedby="copy-blocked"' in card and "<form" not in card
    assert web.post(f"/scans/{scan_id}/copy-test").status_code == 303 and tests.start(scan_id) is False
    assert [kind for kind, _ in jobs_of(path)] == ["scan"]


def test_ad6_a_rebuilt_scan_has_no_button_and_says_why(store: Store, path: Path) -> None:
    """AD-6, FR-18 (matrix "Data rebuilt"): a finished Scan whose stored data was rebuilt has no frozen snapshots
    to price, so its tab has no button and one sentence saying a Copy Test cannot be run; a POST queues nothing."""
    scan_id = copy_scan(path, store, None)
    with sqlite3.connect(path) as db:
        db.execute("UPDATE scan SET data_rebuilt = 1 WHERE scan_id = ?", (scan_id,))
    db.close()
    web, scans, tests = pages_over(store)
    sentence = "This Scan's stored data was rebuilt, so a Copy Test cannot be run for it."
    assert tests.view(scan_id).start == page.StartCard(last="", cannot=sentence, estimate="", blocked="")
    card = section(get(web, scan_id), "copy-start-title")
    # No "yet" and no word about pressing a button that is not there (review, Story 6.4).
    assert text(card) == f"No Copy Test {sentence}" and "press the button" not in card
    assert "<button" not in card and "<form" not in card and "price requests" not in card
    assert web.post(f"/scans/{scan_id}/copy-test").status_code == 303 and jobs_of(path) == []
    assert scans.view().rows[0].status == "Finished · no Copy Test"


@pytest.mark.parametrize(
    ("status", "done", "total", "state"),
    [
        (JobStatus.STOPPED, 1_200, 18_000, "stopped at 1,200 of 18,000: Polymarket did not answer"),
        (JobStatus.STOPPED, 0, 0, "stopped: Polymarket did not answer"),
        (JobStatus.INTERRUPTED, 1_200, 18_000, "interrupted at 1,200 of 18,000"),
        (JobStatus.INTERRUPTED, 0, 0, "interrupted"),
        (JobStatus.FAILED, 30, 18_000, "failed"),
    ],
)
def test_ad5_after_a_copy_test_job_that_did_not_finish_the_tab_and_the_row_say_so(
    store: Store, path: Path, status: JobStatus, done: int, total: int, state: str
) -> None:
    """AD-5, UX-DR31 (matrix "Last Copy Test job stopped / interrupted / failed"): the Scan still has no Copy Test.
    Its row says "Finished · Copy Test …" with how far the job got, its tab says the same in a warning, and the
    button is offered again, in its form; pressing it queues a second job."""
    scan_id = copy_scan(path, store, None)
    web, scans, tests = pages_over(store)
    assert tests.start(scan_id)
    job_id = store.scan(scan_id).job.id
    assert store.claim_job(job_id)
    store.update_progress(job_id, phase="copy", done=done, total=total, message="Copy Test")
    if status is JobStatus.INTERRUPTED:
        store.interrupt_running_jobs()
    else:
        store.finish_job(job_id, status, message="x", keep_progress=True)
    assert scans.view().rows[0].status == f"Finished · Copy Test {state}"
    # "stopped at …", "failed", but "was interrupted at …": the sentence reads as one (review, Story 6.4)
    said = f"was {state}" if status is JobStatus.INTERRUPTED else state
    last = f"The last Copy Test {said}. Running it again reuses the prices already stored."
    assert tests.view(scan_id).start == page.StartCard(
        last=last, cannot="", estimate=scans.copy_estimate(3), blocked="",
    )
    card = section(get(web, scan_id), "copy-start-title")
    assert f'<p><span class="visually-hidden">Warning: </span>{last}</p>' in card
    assert f'<form action="/scans/{scan_id}/copy-test" method="post">' in card and "aria-disabled" not in card
    assert web.post(f"/scans/{scan_id}/copy-test").status_code == 303
    assert [s for _, s in jobs_of(path)] == [status.value, JobStatus.QUEUED.value]


def test_ad23_a_post_from_another_site_starts_nothing(store: Store, path: Path) -> None:
    """AD-23 (matrix "POST from another site"): the button's POST with another site's `Origin` is refused with 403
    and queues nothing; the same POST from the app's own page is taken."""
    scan_id = copy_scan(path, store, None)
    web = pages_over(store)[0]
    foreign = web.post(f"/scans/{scan_id}/copy-test", headers={"Origin": "https://example.com"})
    assert foreign.status_code == 403 and jobs_of(path) == []
    own = web.post(f"/scans/{scan_id}/copy-test", headers={"Origin": "http://localhost"})
    assert own.status_code == 303 and len(jobs_of(path)) == 1


# --- Scans the worker ran (FR-13, FR-18, AD-5, AD-22) -------------------------------------------------------


def test_fr18_the_offline_scans_copy_test_page(offline_scan: tuple[Store, int, dict[str, holdup.Member]]) -> None:  # noqa: F811
    """FR-18, FR-13, AD-22 (matrix "Offline Scan"; acceptance: the offline Scan run by the worker): the page of the
    offline Scan of the Sample Wallets shows *Not enough data* with "Only 15 possible groups; at least 1,000 are
    needed.", a Copy Pool of 6 with 2 Passers in it (Story 6.5: the four priced real Wallets are in the Pool, and
    one of them, 0x29306d, with exactly the 10 priced bets it needs), and "0 of the Passers' 300 Markets are
    shared …". The table is as before the real Wallets had prices, because it lists Passers only. The table's
    rows are exactly the Wallets the Copy phase treats as Passers, in address order, also those with nothing priced,
    and the forecaster's and the speed trader's rows are their stored Copy rows in the page's phrases. In Offline
    Mode the page says every listed Passer is a made-up Wallet, which the rows bear out."""
    db, scan_id, members = offline_scan
    web, _, tests = pages_over(db, offline=True)
    view = tests.view(scan_id)
    assert view is not None and view.start is None and view.check is not None
    assert (view.check.verdict, view.check.line) == ("Not enough data", "Only 15 possible groups; at least 1,000 are needed.")
    assert [f.value for f in view.check.figures] == ["6", "2", "0"]
    assert view.check.shared == "0 of the Passers' 300 Markets are shared by two or more Passers."
    passers = sorted(w for w, m in members.items() if holdup.group_of(m.verdict_before) == holdup.PASSERS)
    assert [row.address for row in view.rows] == passers
    assert passers == sorted(w.wallet for w in scan_module.copy_wallets(db, scan_id) if w.passer)
    stored = {r.wallet: r for r in db.copy_results(scan_id)}
    shown = {row.address: row for row in view.rows}
    for name in ("forecaster", "speed-trader"):
        result, row = stored[address(name)], shown[address(name)]
        assert row.priced == "priced 100 of 100"
        assert row.cells == tuple(
            cell for r in result.delays
            for cell in (phrases.money(r.follower_pnl), phrases.follower_return(r.follower_return), phrases.money(r.own_pnl))
        )
    assert shown[address("speed-trader")].cells[3] == f"{phrases.MINUS}$15" and shown[address("forecaster")].cells[6] == "$1,700"
    # What the README says of this page, row by row (review, Story 6.4). This Scan has 90 of the 1,000 coin-flippers,
    # one of them lucky (number 87), so 5 Passers; the full offline Scan has 10 (`OFFLINE_PASSER_SIZES`).
    assert len(view.rows) == 5 and {address(name) for name in ("sharp-trader", *BUILT_TO_HOLD_UP)} < set(shown)
    steady = shown[address("steady-sharp")]
    assert (steady.priced, steady.cells) == ("priced 0 of 100", ("",) * 9)  # 100 sampled; it has no price path (FR-13)
    nothing_after = [row for row in view.rows if row.priced == "priced 0 of 0"]
    assert shown[address("sharp-trader")] in nothing_after and len(nothing_after) == 2  # and the lucky coin-flipper
    assert all(row.cells == ("",) * 9 for row in nothing_after)
    assert view.left_out == "100 positions left out at 1 min, 100 at 5 min, 100 at 30 min: no recorded price."
    # The Offline Mode note holds for this table: no listed Passer is a real Wallet, and one is a lucky coin-flipper.
    real = {found.stem for found in (REPO / offline_module.REAL_DIR).glob("0x*.json")}
    assert len(real) == 10 and not real & set(shown)
    assert len(shown) > len({address(name) for name in ("sharp-trader", *BUILT_TO_HOLD_UP)})  # "some are coin-flippers"
    html = get(web, scan_id)
    assert page.OFFLINE_NOTE in html and len(body_rows(html)) == len(passers)
    assert "Only 15 possible groups; at least 1,000 are needed." in text(section(html, "copy-check-title"))
    # The four real Wallets with prices are in the Pool and in no row: the left-out line counts the rows' bets only.
    pool = {r.wallet for r in stored.values() if core.in_pool(r)}
    assert len(pool & real) == 4 and len(pool) == 6 and not pool & real & set(shown)
    for words in NEVER:
        assert words not in text(html), words


def test_fr18_the_button_gives_a_finished_scan_its_copy_test(tmp_path: Path) -> None:
    """FR-18, AD-5 (acceptance: "the button is pressed and the job runs"): a Scan the worker finished, left without a
    Copy Test as one from before Story 6.2 is, shows the button; the press queues the job; when the worker has run
    it the Scan has its Copy Test, its row says "Finished", and the tab shows the check's card and the table."""
    made = Planted(tmp_path, copy_cast())
    try:
        scan_id, _ = made.scan()
        made.forget_the_copy_test(scan_id)
        scans = ScansPage(made.store, jobs=made.jobs, seed=SEED, rate=5.0)
        web = create_app(Settings(offline=False), Lookup(None, made.store, seed=SEED, jobs=made.jobs), scans).test_client()
        assert "run-copy-test" in get(web, scan_id) and scans.view().rows[0].status == "Finished · no Copy Test"
        assert web.post(f"/scans/{scan_id}/copy-test").status_code == 303
        assert scans.view().rows[0].status == "Finished · Copy Test waiting to start"
        assert made.worker.run_once()
        assert made.store.scan(scan_id).copied and scans.view().rows[0].status == "Finished"
        html = get(web, scan_id)
        assert "run-copy-test" not in html and "copy-check-title" in html
        view = CopyTests(made.store, scans).view(scan_id)
        assert view is not None and view.start is None and view.check is not None
        assert view.check.figures[0].value == str(made.store.copy_check(scan_id).pool)
    finally:
        made.store.close()
