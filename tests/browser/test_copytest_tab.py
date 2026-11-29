"""The Copy Test page in a real browser: no sideways page scroll with its wide table, the three Scan tabs by
keyboard, the "Run Copy Test" button with and without JavaScript, forced colours, and a row opening its Verdict
(FR-18, UX-DR9, UX-DR10, UX-DR12, UX-DR13, UX-DR33, UX-DR36, UX-DR37, AD-18; Story 6.4).

The app runs over a database whose finished Scans and Copy Tests are written by hand (`copy_scan`), so no worker
runs and nothing reaches Polymarket. The offline app is the same store behind an Offline Mode app.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

import pytest
from conftest import serving
from pages import MakePage, assert_no_sideways_scroll, box, style
from playwright.sync_api import Page, expect
from test_copytest_page import FIVE, ONE, THIRTY, TOO_FEW, at, copied, copy_scan, nothing
from test_holdup_page import comparison, hand_groups, passers

from liquidoracle.data.offline import OfflineClient
from liquidoracle.data.store import Store
from liquidoracle.services import copytest as words
from liquidoracle.services.jobs import Jobs
from liquidoracle.services.lookup import Lookup
from liquidoracle.services.scans_page import ScansPage
from liquidoracle.settings import Settings
from liquidoracle.web import create_app

BIG = (
    copied(1, at(ONE, 987_654_321.0, 2e9, 876_543_210.0), at(FIVE, -123_456_789.4, 2e9, 876_543_210.0),
           at(THIRTY, -987_654_321.0, 2e9, 876_543_210.0), after=1_234_567, sampled=100),
    copied(2, nothing(ONE, 100), nothing(FIVE, 100), nothing(THIRTY, 100), unread=True),
    copied(3),
)


@pytest.fixture
def copy_test(make_page: MakePage, tmp_path: Path) -> Iterator[MakePage]:
    """`make(scan="full" | "small" | "big" | "none", offline=False, **page options)`: the Copy Test tab of a Scan whose
    check drew (it also has its Hold-up result, so three tabs), of one with *Not enough data*, of one with nine-digit
    amounts, or of one with no Copy Test (the button), in a live run or in Offline Mode. Both apps have a job queue
    and no worker."""
    path = tmp_path / "live.db"
    store = Store(path)
    scans = {
        "full": copy_scan(path, store),
        "small": copy_scan(path, store, TOO_FEW),
        "big": copy_scan(path, store, copies=BIG),
        "none": copy_scan(path, store, None),
    }
    hand_groups(path, scans["full"], passers(), comparison())
    jobs = Jobs(store)
    live = create_app(Settings(offline=False), Lookup(None, store, seed=44, jobs=jobs),
                      ScansPage(store, jobs=jobs, seed=44, rate=5.0))
    sample = create_app(Settings(offline=True), Lookup(OfflineClient([]), store, seed=44),
                        ScansPage(store, jobs=jobs, seed=44, rate=5.0, sample_size=lambda: 12))
    try:
        with serving(live) as live_url, serving(sample) as sample_url:
            def make(scan: str = "full", *, offline: bool = False, **options) -> Page:
                return make_page(f"/scans/{scans[scan]}/copy-test", base=sample_url if offline else live_url, **options)
            yield make
    finally:
        store.close()


@pytest.mark.parametrize("width", [320, 400, 899, 1280])
@pytest.mark.parametrize("theme", ["dark", "light"])
def test_ux_dr10_the_page_never_scrolls_sideways_and_the_table_scrolls_in_its_box(
    copy_test: MakePage, width: int, theme: str
) -> None:
    """UX-DR10, UX-DR36 (acceptance: no sideways page scroll at 320 px): at every width and in both themes the page
    itself does not scroll sideways. The eleven-column table is wider than a phone, so it scrolls inside its own
    box, which is focusable; the caption and the sentences under the table stay at the card's width. The offline
    note stands over the check's card, which stands over the table."""
    page = copy_test(offline=True, width=width, theme=theme)
    assert_no_sideways_scroll(page, f"Copy Test at {width} px, {theme}")
    scroller = page.locator(".table-scroll")
    inner, outer = scroller.evaluate("e => [e.scrollWidth, e.clientWidth]")
    if width <= 400:
        assert inner > outer, f"the table should scroll inside its box at {width} px"
        scroller.focus()
        expect(scroller).to_be_focused()
    card = box(page, "section[aria-labelledby=copy-table-title]")
    for selector in ("#copy-caption", ".copy-left-out", ".copy-upper-bound", ".copy-sample-note"):
        inside = box(page, selector)
        assert inside["x"] >= card["x"] and inside["x"] + inside["width"] <= card["x"] + card["width"] + 0.5, selector
    assert box(page, "#offline-note")["y"] < box(page, ".copy-check")["y"] < card["y"]
    assert box(page, ".computed-on")["y"] >= card["y"] + card["height"]


@pytest.mark.parametrize("width", [320, 640, 1280])
def test_ux_dr10_nine_digit_amounts_stay_on_one_line(copy_test: MakePage, width: int) -> None:
    """UX-DR10, UX-DR14: a large live Scan can give amounts like −$123,456,789. Every number cell stays on one line
    (a negative amount never breaks after its minus sign), and the page still does not scroll sideways."""
    page = copy_test("big", width=width)
    assert_no_sideways_scroll(page, f"Copy Test with large amounts at {width} px")
    cells = page.locator(".copy-table tbody tr").first.locator("td.num")
    expect(cells).to_have_count(9)
    expect(cells.nth(3)).to_have_text("−$123,456,789")
    heights = {round(cell.bounding_box()["height"]) for cell in cells.all()}
    assert len(heights) == 1, f"a number cell wrapped at {width} px: {heights}"


def test_ux_dr33_the_three_scan_tabs_are_links_walked_by_keyboard(copy_test: MakePage) -> None:
    """UX-DR33, UX-DR13 (acceptance: each tab is one stop and the current one is marked): the tabs are links in a
    navigation region named "Scan", *Copy Test* the current one; Tab walks them in order with a visible focus ring;
    Enter on *Watchlist* opens that page under the same Scan header, and the *Copy Test* tab leads back."""
    page = copy_test()
    nav = page.get_by_role("navigation", name="Scan")
    expect(nav.get_by_role("link")).to_have_text(["Watchlist", "Hold-up Test", "Copy Test"])
    expect(nav.locator('[aria-current="page"]')).to_have_text("Copy Test")
    expect(page.get_by_role("tab")).to_have_count(0)
    title = page.locator("h1").inner_text()
    nav.get_by_role("link", name="Watchlist").focus()
    page.keyboard.press("Tab")
    expect(nav.get_by_role("link", name="Hold-up Test")).to_be_focused()
    page.keyboard.press("Tab")
    current = nav.get_by_role("link", name="Copy Test")
    expect(current).to_be_focused()
    assert current.evaluate("e => e.matches(':focus-visible') && getComputedStyle(e).outlineStyle !== 'none'")
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Enter")
    expect(page).to_have_url(re.compile(r"/scans/\d+/watchlist$"))
    expect(page.locator("h1")).to_have_text(title)
    page.get_by_role("navigation", name="Scan").get_by_role("link", name="Copy Test").click()
    expect(page).to_have_title("Copy Test · 1 Jul 2025 · LiquidOracle")


def test_ux_dr36_a_screen_reader_is_given_the_check_then_the_table(copy_test: MakePage) -> None:
    """UX-DR36, UX-DR11, UX-DR13: one main heading, then the check's card and the table's card as regions named by
    their titles, in that order; the table has its fourteen column headers, with "Extra information" read with the
    1- and 30-minute groups; a cell with nothing priced is read as "nothing priced", its dash hidden; the left-out
    line is a note starting with "Warning:"; nothing on the page is a Copy Verdict pill."""
    page = copy_test()
    expect(page.get_by_role("heading", level=1)).to_have_count(1)
    expect(page.get_by_role("heading", level=2)).to_have_text([words.CHECK_TITLE, words.TABLE_TITLE])
    expect(page.get_by_role("region", name=words.CHECK_TITLE)).to_have_count(1)
    expect(page.get_by_role("table")).to_have_count(1)
    expect(page.get_by_role("table")).to_have_accessible_description(words.CAPTION)
    expect(page.get_by_role("columnheader")).to_have_count(14)
    expect(page.get_by_role("columnheader", name="1 min Extra information")).to_have_count(1)
    expect(page.get_by_role("columnheader", name="5 min", exact=True)).to_have_count(1)
    expect(page.get_by_role("columnheader", name="30 min Extra information")).to_have_count(1)
    empty = page.locator(".copy-table tbody tr").nth(1).locator("td.num").last
    expect(empty).to_have_text("—nothing priced")
    expect(empty.locator("[aria-hidden=true]")).to_have_text("—")
    note = page.get_by_role("note")
    expect(note).to_have_count(1)  # a live run: no offline info box
    expect(note).to_have_text(re.compile(r"^\s*Warning: 3 positions left out at 1 min, 3 at 5 min, 100 at 30 min: no recorded price\.\s*$"))
    expect(page.locator(".verdict-pill")).to_have_count(0)
    expect(page.locator(".copy-line")).to_have_text(words.NO_VERDICT)
    order = page.evaluate(
        "() => [...document.querySelectorAll('main h1, main h2, main .copy-shared, main table, main [role=note], main .computed-on')]"
        ".map(e => e.className || e.tagName)"
    )
    assert order == ["H1", "H2", "copy-shared", "H2", "scan-table watch-table copy-table", "warning copy-left-out", "computed-on"]


def test_ux_dr37_a_row_opens_its_verdict_and_the_back_link_returns(copy_test: MakePage) -> None:
    """UX-DR37, UX-DR34: a click anywhere on a row opens that Wallet's Verdict page, whose back link says "Back to
    Copy Test (Cut-off Date 1 July 2025)" and returns to this tab; the address is the row's one link."""
    page = copy_test()
    row = page.locator(".copy-table tbody tr").first
    expect(row.get_by_role("link")).to_have_count(1)
    expect(row.get_by_role("link")).to_have_accessible_name("Open Verdict for Wallet 0x0000…0001")
    row.scroll_into_view_if_needed()
    cell = row.locator("td.num").nth(1).bounding_box()  # a number cell: the link's cover takes the click, as for a person
    assert cell
    page.mouse.click(cell["x"] + cell["width"] / 2, cell["y"] + cell["height"] / 2)
    expect(page).to_have_url(re.compile(r"/scans/\d+/wallet/0x0+1\?from=copy-test$"))
    back = page.get_by_role("link", name="Back to Copy Test (Cut-off Date 1 July 2025)")
    expect(back).to_be_visible()
    back.click()
    expect(page).to_have_url(re.compile(r"/scans/\d+/copy-test$"))
    expect(page.get_by_role("navigation", name="Scan").locator('[aria-current="page"]')).to_have_text("Copy Test")


def test_ux_dr34_the_not_fully_read_tag_shows_its_sentence_on_focus(copy_test: MakePage) -> None:
    """UX-DR34, WCAG 1.4.13: the "Not fully read" tag of a Passer is reached by keyboard, shows the Watchlist's
    sentence while focused, and Esc hides it (the Watchlist's own script, loaded here because a row is tagged)."""
    page = copy_test()
    tag = page.get_by_role("button", name="Not fully read")
    tip = page.get_by_role("tooltip")
    expect(tip).to_be_hidden()
    page.locator(".copy-table tbody tr").nth(1).get_by_role("link").focus()
    page.keyboard.press("Tab")
    expect(tag).to_be_focused()
    expect(tip).to_be_visible()
    expect(tip).to_have_text(words.TAG_TIP)
    page.keyboard.press("Escape")
    expect(tip).to_be_hidden()


def test_ad18_the_page_is_whole_without_javascript(copy_test: MakePage) -> None:
    """AD-18 (acceptance: the page is whole without JavaScript): with JavaScript off the offline page shows the
    info box, the check's card with its pill and reason, the table with its tags and the sentences under it; the
    tabs still work, because they are links."""
    page = copy_test("small", offline=True, java_script_enabled=False)
    expect(page.locator("#offline-note")).to_have_text(words.OFFLINE_NOTE)
    expect(page.locator(".verdict-pill.is-none")).to_have_text("Copy Verdict: Not enough data")
    expect(page.locator(".copy-line")).to_have_text("Only 3 possible groups; at least 1,000 are needed.")
    expect(page.locator(".copy-table tbody tr")).to_have_count(2)
    expect(page.locator(".delay-head .info-tag")).to_have_text([words.EXTRA, words.EXTRA])
    expect(page.locator(".copy-upper-bound")).to_have_text(words.UPPER_BOUND)
    page.get_by_role("link", name="Watchlist", exact=True).click()
    expect(page).to_have_url(re.compile(r"/watchlist$"))


@pytest.mark.parametrize("script", [True, False])
def test_fr18_the_button_starts_the_copy_test_and_is_then_unavailable(copy_test: MakePage, script: bool) -> None:
    """FR-18, AD-5, AD-18, UX-DR9 (matrix "Button pressed", "Pressed again"): with or without JavaScript, the tab of a
    Scan with no Copy Test names what starts, and the button, reached by keyboard and pressed with Enter, lands on
    the Scans page: a Copy Test is running, and the Scan's row says it is waiting. Back on the tab the button is
    still there and focusable but marked unavailable and described by why; pressing it goes nowhere."""
    page = copy_test("none", java_script_enabled=script)
    tab = page.url
    expect(page.get_by_role("heading", level=2)).to_have_text([words.START_TITLE])
    button = page.get_by_role("button", name="Run Copy Test")
    expect(button).to_be_enabled()
    expect(button).to_have_accessible_description(
        "It makes up to about 150 price requests to Polymarket (prices already stored are not asked for again): under 5 minutes at 5 requests per second."
    )
    button.focus()
    page.keyboard.press("Enter")
    expect(page).to_have_url(re.compile(r"/scans$"))
    expect(page.locator("#running-info")).to_contain_text("A Copy Test is running (")
    expect(page.locator("td.scan-status").first).to_have_text("Finished · Copy Test waiting to start")
    page.goto(tab)  # by its address: going Back raced the Scans page's loading on CI (Ubuntu, 29 November 2026)
    button = page.get_by_role("button", name="Run Copy Test")
    expect(button).to_have_attribute("aria-disabled", "true")
    expect(button).to_have_accessible_description("This Scan's Copy Test is waiting to start. The Scans page shows how far it got.")
    expect(page.locator("form")).to_have_count(0)
    button.focus()
    expect(button).to_be_focused()
    page.keyboard.press("Enter")
    button.click(force=True)  # Playwright itself will not click a control marked unavailable
    expect(page).to_have_url(re.compile(r"/scans/\d+/copy-test$"))


def test_ux_dr12_forced_colours_keep_the_pill_the_warning_and_the_unavailable_button(copy_test: MakePage) -> None:
    """UX-DR12: in forced colours the *Not enough data* pill keeps its dashed outline, the left-out warning keeps a
    border, the three numbers of a Copy Delay still have their dividing line, and an unavailable button is drawn in
    the system's greyed colour at full strength."""
    small = copy_test("small", forced_colors="active")
    assert style(small, ".verdict-pill.is-none", "border-top-style") == "dashed"
    assert style(small, ".copy-left-out", "border-left-style") == "solid"
    assert style(small, ".copy-table td.delay-first", "border-left-style") == "solid"
    start = copy_test("none", forced_colors="active")
    tab = start.url
    start.get_by_role("button", name="Run Copy Test").click()
    expect(start).to_have_url(re.compile(r"/scans$"))  # the press has landed, and the job is queued, before the tab is opened again
    expect(start.locator("#running-info")).to_be_visible()
    start.goto(tab)
    button = start.locator("#run-copy-test")
    expect(button).to_have_attribute("aria-disabled", "true")
    assert button.evaluate("e => getComputedStyle(e).opacity") == "1"
    grey = start.evaluate(
        "() => { const probe = document.createElement('span'); probe.style.color = 'GrayText';"
        " document.body.append(probe); const c = getComputedStyle(probe).color; probe.remove(); return c; }"
    )
    assert button.evaluate("e => [getComputedStyle(e).color, getComputedStyle(e).borderTopColor]") == [grey, grey]
