"""The Random Group Check: could the Passers' copy result be luck (FR-18b; AD-15, AD-20, AD-22; Story 6.3).

The core tests hand in Copy results with chosen Follower Returns. The planted Scans are made of Positions, buy
fills and price points and are copied by the app's own follower code before the check runs on them, so the
three planted checks of FR-18b test the code a real Scan uses. Their design was fixed in the plan before
anything was measured (epics.md, Story 6.3): a planted coin-flipper has 40 bets after the Cut-off Date by the
coin-flipper rules and the price recorded 5 minutes after each buy is the buy price; a planted forecaster has
100 bets at 0.50 with 70 won and the forecaster's price path.

The Scan tests run a real offline Scan over planted Wallets with the worker. No socket is opened (AD-17).
"""

from __future__ import annotations

import json
import math
import os
import sqlite3
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

import pytest
from test_copytest import (
    FIVE,
    ONE,
    T0,
    THIRTY,
    Planted,
    buy,
    condition,
    market,
    pathed_wallet,
    position,
    token,
    twin_of,
)
from test_holdup import DAY, SEED, address, planted_wallet

from liquidoracle.core import copytest, holdup, rng
from liquidoracle.data import synthetic
from liquidoracle.data.store import COPY_TEST, JobStatus, ScanStep, Store
from liquidoracle.services import scan as scan_module
from liquidoracle.records import CopyCheck, CopyResult, CopyVerdict, FollowerResult, PricePoint

BEAT, NO_BETTER, NOT_ENOUGH = CopyVerdict.BEAT_RANDOM, CopyVerdict.NO_BETTER, CopyVerdict.NOT_ENOUGH_DATA
BET_DAY = 86_400  # the planted bets are bought a day apart


# --- Copy results with chosen Follower Returns ----------------------------------------------------------


def wallet(n: int) -> str:
    return f"0x{n:040x}"


def result(n: int, follower_return: float, *, priced: int = 10, one_minute: int | None = None,
           unread: bool = False) -> CopyResult:
    """Wallet `n` with this Follower Return at 5 minutes over `priced` Positions ($100 spent), and the same numbers
    at the other two delays unless `one_minute` gives the 1-minute count."""
    main = FollowerResult(FIVE, priced, 0, follower_return * 100.0, 100.0 if priced else 0.0, 0.0)
    first = replace(main, delay=ONE) if one_minute is None else FollowerResult(ONE, one_minute, 0, 5.0, 100.0, 0.0)
    return CopyResult(wallet(n), priced, priced, unread, (first, main, replace(main, delay=THIRTY)))


def pool_of(returns: Sequence[float]) -> list[CopyResult]:
    return [result(n, value) for n, value in enumerate(returns)]


def check(results: Sequence[CopyResult], passers: Sequence[int], seed: int = SEED) -> CopyCheck:
    return copytest.random_group_check(results, {wallet(n) for n in passers}, seed=seed, shared=0, passer_markets=0)


SPREAD_OUT = [n / 100 for n in range(20)]  # 20 Wallets with Follower Returns of 0% to 19%


def test_fr18b_passers_with_the_highest_returns_beat_random_picks() -> None:
    """FR-18b (matrix "Passers clearly ahead"): a Pool of 20 whose 3 Passers have the 3 highest Follower Returns.
    1,140 different groups exist, so the check runs: 10,000 groups are drawn, the only ones scoring at or above
    the Passers are draws of those same 3 Wallets (about 9 expected), the Copy p-value is (1 + those) / 10,001 and
    the Copy Verdict is Beat random picks. The Passers' score is their average, each Wallet equal."""
    found = check(pool_of(SPREAD_OUT), [17, 18, 19])
    assert math.comb(20, 3) == 1140 and (found.pool, found.passers, found.drawn) == (20, 3, 10_000)
    assert found.score == pytest.approx(0.18)
    assert 1 <= found.at_or_above <= 30
    assert found.p_value == (1 + found.at_or_above) / 10_001 < 0.05
    assert copytest.copy_verdict(found) is BEAT


def test_fr18b_passers_in_the_middle_are_no_better_than_random_picks() -> None:
    """FR-18b (matrix "Passers in the middle"): with the 3 Passers' Follower Returns around the Pool's median, about
    half of the random groups score at or above them: No better than random picks."""
    found = check(pool_of(SPREAD_OUT), [8, 10, 11])
    assert 4_000 < found.at_or_above < 6_000 and found.p_value == (1 + found.at_or_above) / 10_001
    assert copytest.copy_verdict(found) is NO_BETTER


def test_fr18b_the_copy_verdict_turns_at_a_p_value_of_five_percent() -> None:
    """FR-18b (matrix "The 0.05 line"): 499 groups at or above the Passers give 500/10,001, below 0.05: Beat random
    picks. 500 give 501/10,001, not below it: No better than random picks. No p-value: Not enough data. The three
    texts are the Glossary's."""
    drawn = check(pool_of(SPREAD_OUT), [8, 10, 11])
    beat = replace(drawn, at_or_above=499, p_value=500 / 10_001)
    not_quite = replace(drawn, at_or_above=500, p_value=501 / 10_001)
    assert beat.p_value < copytest.COPY_ALPHA == 0.05 < not_quite.p_value
    assert copytest.copy_verdict(beat) is BEAT and copytest.copy_verdict(not_quite) is NO_BETTER
    assert copytest.copy_verdict(replace(drawn, drawn=0, at_or_above=None, p_value=None)) is NOT_ENOUGH
    assert [v.value for v in CopyVerdict] == ["Beat random picks", "No better than random picks", "Not enough data"]
    assert (copytest.GROUPS, copytest.MIN_GROUPS) == (10_000, 1_000)


def test_fr18b_a_pool_of_6_with_3_passers_is_not_enough_data() -> None:
    """FR-18b check (matrix "Pool of 6 with 3 Passers"): only 20 different groups exist, fewer than 1,000, so
    nothing is drawn, there is no Copy p-value and the Copy Verdict is Not enough data. The Pool's size, the
    Passers in it and their score are still given."""
    found = check(pool_of(SPREAD_OUT[:6]), [3, 4, 5])
    assert math.comb(6, 3) == 20
    assert (found.pool, found.passers, found.drawn, found.at_or_above, found.p_value) == (6, 3, 0, None, None)
    assert found.score == pytest.approx(0.04) and copytest.copy_verdict(found) is NOT_ENOUGH


@pytest.mark.parametrize(("size", "passers", "groups", "runs"), [
    (14, 4, 1001, True), (13, 4, 715, False), (1000, 1, 1000, True), (999, 1, 999, False), (46, 2, 1035, True),
])
def test_fr18b_the_check_needs_1000_different_groups(size: int, passers: int, groups: int, runs: bool) -> None:
    """FR-18b: the check draws when at least 1,000 different groups of the Passers' size exist in the Pool
    (exactly 1,000 is enough) and says Not enough data with fewer."""
    found = check(pool_of([n / 1000 for n in range(size)]), list(range(passers)))
    assert math.comb(size, passers) == groups and (found.pool, found.passers) == (size, passers)
    assert (found.drawn == 10_000 and found.p_value is not None) is runs
    assert (copytest.copy_verdict(found) is NOT_ENOUGH) is not runs


def test_fr18b_no_passer_in_the_pool_is_not_enough_data() -> None:
    """FR-18b (matrix "No Passer in the Pool"): the Scan has Passers, but each has fewer than 10 Positions priced
    at 5 minutes. The Pool is the other Wallets; no Passer is in it, so there is no score and no Copy p-value."""
    others = pool_of(SPREAD_OUT)
    passers = [result(100, 0.5, priced=9), result(101, 0.5, priced=0)]
    found = copytest.random_group_check([*others, *passers], {wallet(100), wallet(101)}, seed=SEED, shared=0, passer_markets=0)
    assert (found.pool, found.passers, found.score, found.drawn, found.p_value) == (20, 0, None, 0, None)
    assert copytest.copy_verdict(found) is NOT_ENOUGH
    nobody = copytest.random_group_check([], set(), seed=SEED, shared=0, passer_markets=0)  # no Wallet was priced at all
    assert nobody == CopyCheck(0, 0, None, 0, None, None, 0, 0, 0) and copytest.copy_verdict(nobody) is NOT_ENOUGH


def test_fr18b_a_pool_of_passers_only_is_not_enough_data() -> None:
    """FR-18b (matrix "Every Pool Wallet is a Passer"): the only group of that size is the Passers themselves."""
    found = check(pool_of(SPREAD_OUT), list(range(20)))
    assert (found.pool, found.passers, found.drawn, found.p_value) == (20, 20, 0, None)


def test_fr18b_who_is_in_the_copy_pool() -> None:
    """FR-18b, PRD Glossary Copy Pool (matrix "Who is in the Pool"): a Wallet is in with at least 10 Copy Sample
    Positions priced at the Main Copy Delay, 5 minutes: 9 is out, 10 is in, and 10 at 1 minute with 9 at 5 is out.
    A Passer is in by the same rule, and a Wallet with nothing spent has no Follower Return to average."""
    assert copytest.MAIN_COPY_DELAY == FIVE and holdup.MIN_AFTER_BETS == 10
    nine, ten, early = result(1, 0.1, priced=9), result(2, 0.1, priced=10), result(3, 0.1, priced=9, one_minute=10)
    assert [copytest.in_pool(r) for r in (nine, ten, early)] == [False, True, False]
    unspent = replace(ten, delays=tuple(replace(r, spent=0.0, follower_pnl=0.0) for r in ten.delays))
    assert unspent.at(FIVE).follower_return is None and not copytest.in_pool(unspent)
    found = check([nine, ten, early, *pool_of(SPREAD_OUT)[4:]], [1, 2])
    assert (found.pool, found.passers) == (17, 1)  # the 16 others and Wallet 2; Wallet 1 is a Passer outside the Pool
    assert found.score == pytest.approx(0.1)


def test_fr18b_the_pools_wallets_not_fully_read_are_counted() -> None:
    """FR-18b, AD-9: the check counts the Pool's Wallets that were not fully read; one outside the Pool is not counted."""
    results = [*pool_of(SPREAD_OUT[:10]), result(10, 0.1, unread=True), result(11, 0.2, unread=True),
               result(12, 0.3, priced=4, unread=True)]
    assert check(results, [0, 10]).not_fully_read == 2


def test_fr18b_the_same_data_and_seed_give_the_identical_copy_p_value() -> None:
    """FR-18b check, AD-15 (matrix "Same data, same Seed"): the check run twice, the second time with the Wallets
    handed in in another order, gives the identical result; another Seed draws other groups."""
    results = pool_of(SPREAD_OUT)
    first = check(results, [8, 10, 11])
    assert check(results[::-1], [11, 10, 8]) == first == check(results[7:] + results[:7], [8, 10, 11])
    assert check(results, [8, 10, 11], seed=SEED + 1).at_or_above != first.at_or_above


def test_ad15_a_draw_of_the_passers_themselves_always_ties_with_them() -> None:
    """AD-15, FR-18b: scores are compared as exact sums, so a random group that is the Passers themselves scores
    "at or above" them in whatever order it was drawn. 0.1 + 0.2 + 0.3 differs in its last bit with the order of
    the additions; with exactly representable returns (1/8, 1/4, 1/2) it cannot. Both Pools see the same 10,000
    draws, and both count the same number of groups: the draws of the three Passers. The returns are negative
    because added one by one they then come out below the exact sum in some orders, which would lose the tie."""
    floats, exact = [-0.1, -0.2, -0.3], [-0.125, -0.25, -0.5]
    assert (-0.1 + -0.2) + -0.3 < math.fsum(floats) == -0.1 + (-0.2 + -0.3)
    low = [-1.5 - n / 100 for n in range(17)]
    awkward, plain = check(pool_of([*floats, *low]), [0, 1, 2]), check(pool_of([*exact, *low]), [0, 1, 2])
    assert awkward.at_or_above == plain.at_or_above >= 1
    level = check(pool_of([0.07] * 20), [0, 1, 2])  # every group ties with the Passers
    assert (level.at_or_above, level.p_value) == (10_000, 1.0)


def test_ad15_the_random_group_check_has_its_own_random_purpose(monkeypatch: pytest.MonkeyPatch) -> None:
    """AD-15: the check's purpose is `randomgroup`, code 4, a code that never changes, and its unit is the check
    itself (`copy`), so the result does not depend on the Scan's id. Under another purpose the same Seed draws
    other groups; a Wallet handed in twice is refused."""
    assert (copytest.GROUP_PURPOSE, copytest.GROUP_UNIT, rng.PURPOSES["randomgroup"]) == ("randomgroup", "copy", 4)
    results = pool_of(SPREAD_OUT)
    first = check(results, [8, 10, 11])
    monkeypatch.setattr(copytest, "GROUP_PURPOSE", "copysample")
    assert check(results, [8, 10, 11]).at_or_above != first.at_or_above
    with pytest.raises(ValueError, match="twice"):
        check([*results, results[0]], [8, 10, 11])


def test_ad15_how_many_numbers_are_drawn_at_once_does_not_change_the_result(monkeypatch: pytest.MonkeyPatch) -> None:
    """AD-15: the 10,000 groups are drawn in blocks to keep a large Pool's memory small; the block size changes
    nothing, down to one group at a time."""
    results = pool_of(SPREAD_OUT)
    first = check(results, [8, 10, 11])
    for cells in (20, 20 * 333, 20 * 10_000):
        monkeypatch.setattr(copytest, "_DRAW_CELLS", cells)
        assert check(results, [8, 10, 11]) == first


GOLDEN = {"middle": 4779, "ahead": 10}  # from a first run (2026-11-28), reproduced on every system


def test_ad17_golden_counts_are_reproduced() -> None:
    """AD-17, AD-15: the number of random groups at or above the Passers for two fixed Pools under the default test
    Seed, recorded on 2026-11-28, is reproduced exactly on every system and Python version."""
    results = pool_of(SPREAD_OUT)
    assert check(results, [8, 10, 11]).at_or_above == GOLDEN["middle"]
    assert check(results, [17, 18, 19]).at_or_above == GOLDEN["ahead"]


SUBPROCESS_SCRIPT = f"""
import json
from liquidoracle.core import copytest
from liquidoracle.records import CopyResult, FollowerResult
results = {{CopyResult(f"0x{{n:040x}}", 10, 10, False, (FollowerResult(300, 10, 0, float(n), 100.0, 0.0),)) for n in range(20)}}
passers = {{f"0x{{n:040x}}" for n in (8, 10, 11)}}
found = copytest.random_group_check(list(results), passers, seed={SEED}, shared=0, passer_markets=0)
print(json.dumps([found.pool, found.passers, found.score, found.at_or_above, found.p_value]))
"""


def test_two_hash_seeds_give_the_same_random_group_check() -> None:
    """FR-7, AD-15: two subprocesses with different PYTHONHASHSEED values, handed the results and the Passers as
    sets, give the identical check, to the last bit."""
    outputs = []
    for hash_seed in ("0", "12345"):
        env = {**os.environ, "PYTHONHASHSEED": hash_seed}
        done = subprocess.run([sys.executable, "-c", SUBPROCESS_SCRIPT], env=env, capture_output=True,
                              text=True, timeout=120, check=True)
        outputs.append(json.loads(done.stdout))
    assert outputs[0] == outputs[1]
    assert outputs[0][:2] == [20, 3] and outputs[0][3] == GOLDEN["middle"]


def test_fr18b_markets_shared_by_two_or_more_passers_are_counted() -> None:
    """FR-18b, AD-20 (matrix "Shared Markets"): of the Markets in the Passers' Copy Samples, those held by two or
    more Passers are counted, by Market: two Passers on opposite sides of Market A share it. B is held by all
    three, C by one Passer only (a Wallet that is not a Passer holds it too, but its sample is not handed in)."""
    a, b, c = 1, 2, 3
    other_side = replace(position(a), token_id=token(a) + "9")
    first, second, third = [position(a), position(b), position(c)], [other_side, position(b)], [position(b)]
    assert copytest.shared_markets([first, second, third]) == (2, 3)
    assert copytest.shared_markets([first]) == (0, 3) and copytest.shared_markets([]) == (0, 0)
    assert copytest.shared_markets([[position(a), other_side]]) == (0, 1)  # one Passer on both sides shares with no one
    found = copytest.random_group_check(pool_of(SPREAD_OUT), {wallet(1)}, seed=SEED, shared=2, passer_markets=3)
    assert (found.shared_markets, found.passer_markets) == (2, 3)
    thin = copytest.random_group_check(pool_of(SPREAD_OUT[:6]), {wallet(1)}, seed=SEED, shared=2, passer_markets=3)
    assert (thin.drawn, thin.shared_markets, thin.passer_markets) == (0, 2, 3)  # carried when nothing is drawn, too
    with pytest.raises(TypeError):  # the two counts have no default: leaving them out cannot store "0 of 0 shared"
        copytest.random_group_check(pool_of(SPREAD_OUT), {wallet(1)}, seed=SEED)  # type: ignore[call-arg]


# --- planted Scans, copied by the app's own follower code (FR-18b's checks) -----------------------------


Bet = tuple[int, float, bool]  # (Market number, buy price, did the bought outcome win)
PLANTED_BETS = 40  # [ASSUMPTION] a planted coin-flipper's bets after the Cut-off Date (epics.md, Story 6.3)
POOL, PASSERS = 110, 10  # FR-18b: 110 Wallets in a planted Scan, 10 of them the Passers


def copied(index: int, bets: Sequence[Bet], *, path: str | None = None) -> CopyResult:
    """Wallet number `index` holding these bets (100 shares each, bought a day apart), copied by `core/copytest`.

    With no `path` the one recorded price of each bet is its buy price, 5 minutes after the buy: copying gives
    no edge, and only the Main Copy Delay is priced. With a `path` the bet has that Synthetic Wallet's price
    points around the buy and every delay is priced."""
    sample = [position(n, won=won, price=price) for n, price, won in bets]
    rows = [buy(n, T0 + i * BET_DAY, price=price) for i, (n, price, _) in enumerate(bets)]
    markets = {condition(n): market(n, won=won) for n, _, won in bets}
    points: dict[str, list[PricePoint]] = {}
    for i, (n, price, won) in enumerate(bets):
        bought_at = T0 + i * BET_DAY
        if path is None:
            points[token(n)] = [PricePoint(token(n), bought_at + FIVE, price)]
        else:
            points[token(n)] = [PricePoint(token(n), t, p) for t, p in synthetic.price_path(path, bought_at, price, won)]
    fills = copytest.buy_fills(sample, rows)
    if path is not None:
        return copytest.copy_result(wallet(index), len(sample), sample, fills, markets, lambda t: points.get(t, ()))
    main = copytest.follow(sample, fills, markets, lambda t: points.get(t, ()), FIVE)
    return CopyResult(wallet(index), len(sample), len(sample), False, (main,))


def fair_bets(name: str, first_market: int, count: int = PLANTED_BETS) -> list[Bet]:
    """`count` bets by the coin-flipper rules (whole-cent prices 0.10 to 0.90, won when a draw is below the price),
    in Markets numbered from `first_market`; the draws are fixed by `name`."""
    drawn = [synthetic._fair_bet(name, i) for i in range(count)]  # noqa: SLF001
    return [(first_market + i, bet.price, bet.won) for i, bet in enumerate(drawn)]


def planted_scan(run: int, *, shared: bool) -> tuple[list[CopyResult], set[str]]:
    """Planted Scan number `run` of 110 coin-flippers, each with 40 bets in Markets of its own, and its 10 Passers.

    `shared` False: 10 of the 110 are picked at random as the Passers. `shared` True (the shared-Markets gate):
    Wallets 0 to 9 are the Passers and hold the same side of the same 40 Markets, bought at the same time and
    price, instead of bets of their own."""
    name = f"planted-{'shared' if shared else 'apart'}-{run}"
    together = fair_bets(f"{name}-passers", 900_000)
    results = [
        copied(n, together if shared and n < PASSERS else fair_bets(f"{name}-{n}", 1000 * n))
        for n in range(POOL)
    ]
    if shared:
        picked = range(PASSERS)
    else:
        picked = sorted(range(POOL), key=lambda n: synthetic.uniform(name, n, "passer"))[:PASSERS]
    return results, {wallet(n) for n in picked}


def beat_random(runs: int, *, shared: bool) -> int:
    """In how many of the first `runs` planted Scans the Copy p-value is below 0.05."""
    below = 0
    for run in range(runs):
        results, passers = planted_scan(run, shared=shared)
        found = copytest.random_group_check(results, passers, seed=SEED + run, shared=0, passer_markets=0)
        assert (found.pool, found.passers, found.drawn) == (POOL, PASSERS, copytest.GROUPS)
        below += found.p_value < copytest.COPY_ALPHA
    return below


def test_fr18b_a_planted_coin_flipper_is_copied_at_its_buy_price() -> None:
    """FR-18b check ("copy prices give the coin-flippers no edge"), FR-13: a planted coin-flipper has 40 bets at
    whole-cent prices of 0.10 to 0.90, each won when its draw was below the price, all priced at 5 minutes at the
    buy price plus the Spread Allowance; the same name gives the same Wallet. Sharing Passers get identical
    numbers, and the other Wallets' Markets are their own."""
    bets = fair_bets("planted-apart-0-7", 7000)
    assert len(bets) == 40 and all(0.10 <= price <= 0.90 and round(price * 100) == pytest.approx(price * 100) for _, price, _ in bets)
    one = copied(7, bets).at(FIVE)
    paid = math.fsum(100 * (price + copytest.SPREAD_ALLOWANCE) for _, price, _ in bets)
    won = math.fsum(100.0 for _, _, w in bets if w)
    assert (one.priced, one.left_out) == (40, 0) and one.spent == pytest.approx(paid)
    assert one.follower_pnl == pytest.approx(won - paid)
    results, passers = planted_scan(0, shared=True)
    assert passers == {wallet(n) for n in range(10)} and len({r.wallet for r in results}) == 110
    assert len({(r.at(FIVE).follower_pnl, r.at(FIVE).spent) for r in results[:10]}) == 1
    assert len({(r.at(FIVE).follower_pnl, r.at(FIVE).spent) for r in results[10:]}) > 90
    again, same = planted_scan(0, shared=True)
    assert again == results and same == passers
    apart, picked = planted_scan(0, shared=False)
    assert len(picked) == 10 and picked != passers and len({(r.at(FIVE).follower_pnl, r.at(FIVE).spent) for r in apart}) > 100


def test_fr18b_ten_forecaster_passers_beat_a_hundred_coin_flippers() -> None:
    """FR-18b check, SM-4: a planted Scan of 10 forecaster Passers (100 bets at 0.50, 70 won, the price drifting to
    the outcome over hours) and 100 coin-flippers gets a Copy p-value below 0.01. A follower of a forecaster is
    still well in profit at 5 minutes; a follower of a coin-flipper pays the spread for nothing."""
    forecasters = []
    for n in range(PASSERS):
        made = synthetic._exact(f"planted-forecaster-{n}", 100, 0.50, won=70)  # noqa: SLF001
        forecasters.append(copied(n, [(1000 * n + i, bet.price, bet.won) for i, bet in enumerate(made)], path="drift"))
    flippers = [copied(n, fair_bets(f"planted-forecast-{n}", 1000 * n)) for n in range(PASSERS, POOL)]
    assert all(r.at(FIVE).priced == 100 and r.at(FIVE).follower_return > 0.3 for r in forecasters)
    assert sum(r.at(FIVE).follower_return for r in flippers) / len(flippers) < 0.02
    found = check([*forecasters, *flippers], list(range(PASSERS)))
    assert (found.pool, found.passers, found.at_or_above) == (110, 10, 0)
    assert found.p_value == 1 / 10_001 < 0.01 and copytest.copy_verdict(found) is BEAT


def clear_failure_line(runs: int, limit: float = 0.07) -> int:
    """The most planted Scans below 0.05 that a gate just holding (a true share of exactly `limit`) shows in all but
    1 of 1,000 sets of `runs` runs. A count above this line says "the gate fails" on that run count alone."""
    tail, count = 1.0, 0
    while True:
        # P(exactly `count`), by logarithms: the binomial coefficient of a few thousand runs does not fit a float.
        log_term = (math.lgamma(runs + 1) - math.lgamma(count + 1) - math.lgamma(runs - count + 1)
                    + count * math.log(limit) + (runs - count) * math.log(1 - limit))
        tail -= math.exp(log_term)  # now P(more than `count`)
        if tail < 0.001:
            return count
        count += 1


FULL_RUN = 1_000  # FR-18b states its two limits for 1,000 planted Scans
SHORT_RUN = 100  # AD-17: what every job but CI's Linux 3.14 one runs
# Planted Scans with a Copy p-value below 0.05, measured 2026-11-28 with this code, by run count. The planted Scans
# and the draws are fixed by their names and Seeds, so the counts are reproduced exactly; the README, FR-18b and
# AD-20 quote them.
MEASURED_APART = {SHORT_RUN: 8, FULL_RUN: 53}  # 10 Passers picked at random
MEASURED_SHARED = {SHORT_RUN: 25, FULL_RUN: 301}  # 10 Passers holding the same 40 Markets


def planted_runs(repetitions: int) -> int:
    """How many planted Scans a `slow` check runs: `--repetitions`, and never fewer than the short run of 100."""
    return max(repetitions, SHORT_RUN)


def test_fr18b_what_a_hundred_planted_scans_can_tell() -> None:
    """FR-18b, AD-17 (Edvard, 2026-11-28: the checks must make sense on the short run too): 100 planted Scans cannot
    hold a 7% line. A check that passes by luck in exactly 5% of Scans, as designed, still shows 8 or more of 100
    in about 1 run set of 8. So below 1,000 runs the checks use the line a gate just holding (7%) stays at or
    under in all but 1 of 1,000 run sets: 16 of 100 and 96 of 1,000. A check failing at 30% is under 17 of 100
    in fewer than 1 run set of 500."""
    def at_least(count: int, runs: int, share: float) -> float:
        return sum(math.comb(runs, k) * share**k * (1 - share) ** (runs - k) for k in range(count, runs + 1))

    assert 0.12 < at_least(8, 100, 0.05) < 0.13
    assert (clear_failure_line(100), clear_failure_line(1_000)) == (16, 96)
    assert 700 < clear_failure_line(10_000) < 800  # any `--repetitions` works: 7% of 10,000 and three standard errors
    assert at_least(17, 100, 0.07) < 0.001 <= at_least(16, 100, 0.07)
    assert 1 - at_least(17, 100, 0.30) < 0.002
    assert planted_runs(1) == planted_runs(100) == 100 and planted_runs(1_000) == 1_000


@pytest.mark.slow
def test_fr18b_passers_picked_at_random_rarely_beat_random_picks(repetitions: int) -> None:
    """FR-18b check, SM-4: across planted Scans of 110 coin-flippers, each with 10 of them picked at random as the
    Passers, the Copy p-value is below 0.05 in at most 7%. Measured 2026-11-28: 53 of 1,000 (5.3%). On CI's Linux
    3.14 job all 1,000 run and the 7% limit is asserted as written. The short run of 100 shows 8 (8%), which a
    check at its designed 5% does in 1 run set of 8, so there the count must only stay at or under the line of
    a clear failure (16 of 100; `test_fr18b_what_a_hundred_planted_scans_can_tell`)."""
    runs = planted_runs(repetitions)
    below = beat_random(runs, shared=False)
    if runs in MEASURED_APART:
        assert below == MEASURED_APART[runs]  # the measured count itself, so the documents' numbers cannot drift
    if runs >= FULL_RUN:
        assert below <= 0.07 * runs
    else:
        assert below <= clear_failure_line(runs)


@pytest.mark.slow
def test_fr18b_the_shared_markets_gate_fails_so_no_copy_verdict_is_shown(repetitions: int) -> None:
    """FR-18b's shared-Markets gate, AD-20 (Edvard, 2026-11-28: its result must be a real test, and make sense on
    the short run too): across planted Scans in which 10 coin-flipper Passers hold the same side of the same 40
    Markets beside 100 other coin-flippers, the Copy p-value may be below 0.05 in at most 7%. THE GATE FAILS.
    Measured 2026-11-28 with the app's own code: 301 of 1,000 (30.1%), and 25 of the first 100 (25%).

    Ten Wallets holding the same bets win and lose together, so their average swings like one Wallet's, and the
    check compares it with groups of ten separate Wallets. The count is asserted above the line of a clear failure
    on either run count (16 of 100, 96 of 1,000), so 100 runs alone tell this from a gate that holds. While it
    fails, no Copy Verdict is shown: this test fails if `COPY_VERDICT_SHOWN` is switched on. A check that accounts
    for shared Markets (a plan change) turns both assertions round: at most 7%, and the Verdict on."""
    runs = planted_runs(repetitions)
    below = beat_random(runs, shared=True)
    if runs in MEASURED_SHARED:
        assert below == MEASURED_SHARED[runs]  # the measured share itself: 25% of 100, 30.1% of 1,000
    assert below > clear_failure_line(runs) >= 0.07 * runs
    assert copytest.COPY_VERDICT_SHOWN is False


def test_fr18b_no_copy_verdict_is_shown_while_the_gate_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    """FR-18b, AD-20 (Edvard, 2026-11-28): while the shared-Markets gate fails, a check that drew gives no Copy
    Verdict to show, whatever its Copy p-value; Not enough data is still shown, since it claims nothing. With the
    switch on, the Verdict shown is the one the rule gives."""
    drawn = check(pool_of(SPREAD_OUT), [17, 18, 19])
    thin = check(pool_of(SPREAD_OUT[:6]), [3, 4, 5])
    assert copytest.COPY_VERDICT_SHOWN is False
    assert copytest.copy_verdict(drawn) is BEAT and copytest.shown_verdict(drawn) is None
    assert copytest.shown_verdict(check(pool_of(SPREAD_OUT), [8, 10, 11])) is None
    assert copytest.shown_verdict(thin) is NOT_ENOUGH
    monkeypatch.setattr(copytest, "COPY_VERDICT_SHOWN", True)
    assert copytest.shown_verdict(drawn) is BEAT and copytest.shown_verdict(thin) is NOT_ENOUGH


# --- the check in a Scan (AD-5, AD-22) -------------------------------------------------------------------


def checked_cast() -> list:
    """Twenty planted Wallets with prices, three of them Passers: one with 100 later bets, a second that bought
    the same 100 outcomes six hours later, and a third with 30 later bets of its own. The 17 others have no edge
    before the Cut-off Date and 12 to 28 later bets."""
    first = pathed_wallet("copied", (100, 70), (100, 70), "drift")
    others = [pathed_wallet(f"other-{n}", (100, 50), (12 + n, 6 + n // 2), "drift") for n in range(17)]
    return [first, twin_of(first, "twin", 6), pathed_wallet("third", (100, 70), (30, 20), "drift"), *others]


def test_fr18b_a_scan_stores_its_random_group_check_with_its_copy_rows(tmp_path: Path) -> None:
    """FR-18b, AD-22, AD-5 (matrix "A new Scan finishes", "Finished Scan with no Copy Test"): a Scan run by the
    worker over 20 planted Wallets ends with its Copy rows and its Random Group Check. The stored check is the
    core's check on the stored rows under the Scan's own Seed (7 here, not the default, which draws other groups):
    a Pool of 20 with the 3 Passers in it, 10,000 groups drawn. 100 of the Passers' 130 Markets are held by two
    of them. Run again by a Copy Test job on the same Scan without one, the phase stores the same check and asks
    for no price a second time."""
    made = Planted(tmp_path, checked_cast(), seed=7)
    try:
        scan_id, _ = made.scan()
        assert made.store.scan(scan_id).step is ScanStep.DONE and made.store.scan(scan_id).copied
        results, stored = made.store.copy_results(scan_id), made.store.copy_check(scan_id)
        passers = {address(name) for name in ("copied", "twin", "third")}
        assert {m.wallet for m in holdup_passers(made, scan_id)} == passers
        assert made.store.scan(scan_id).seed == 7 != SEED
        assert stored == copytest.random_group_check(results, passers, seed=7, shared=100, passer_markets=130)
        assert stored != copytest.random_group_check(results, passers, seed=SEED, shared=100, passer_markets=130)
        assert (stored.pool, stored.passers, stored.drawn, stored.not_fully_read) == (20, 3, 10_000, 0)
        assert stored.p_value == (1 + stored.at_or_above) / 10_001
        by_wallet = {r.wallet: r.at(FIVE).follower_return for r in results}
        assert stored.score == pytest.approx(sum(by_wallet[w] for w in passers) / 3)
        other = made.other_results(scan_id)

        made.forget_the_copy_test(scan_id, prices_too=False)
        assert made.store.copy_check(scan_id) is None and not made.store.scan(scan_id).copied
        job_id = made.jobs.start_copy_test(scan_id)
        assert job_id is not None and made.worker.run_once()
        job = made.store.job(job_id)
        assert (job.kind, job.status) == (COPY_TEST, JobStatus.DONE) and made.client.tokens == []
        assert made.store.copy_check(scan_id) == stored and made.store.copy_results(scan_id) == results
        assert made.other_results(scan_id) == other
    finally:
        made.store.close()


def holdup_passers(made: Planted, scan_id: int) -> list:
    return [m for m in scan_module.hold_up_members(made.store, scan_id) if holdup.group_of(m.verdict_before) == holdup.PASSERS]


def test_fr18b_a_scan_with_no_priced_wallet_has_a_check_that_says_so(tmp_path: Path) -> None:
    """FR-18b, AD-22 (matrix "Scan with no priced Wallet"): a Scan with no Passer and no Wallet with 10 later bets
    prices nobody. It still has a Copy Test: no Copy rows, and a check with an empty Pool, nothing drawn and Not
    enough data."""
    made = Planted(tmp_path, [planted_wallet("quiet", (100, 50), (9, 5)), planted_wallet("thin", (100, 50), (3, 1))])
    try:
        scan_id, _ = made.scan()
        assert made.store.scan(scan_id).copied and made.store.copy_results(scan_id) == ()
        stored = made.store.copy_check(scan_id)
        assert stored == CopyCheck(0, 0, None, 0, None, None, 0, 0, 0)
        assert copytest.shown_verdict(stored) is NOT_ENOUGH
    finally:
        made.store.close()


@pytest.mark.parametrize(("spoiled", "refusal"), [
    ({"pool": 99}, "larger than the Copy Test"),  # the store's own rule
    ({"shared_markets": 7, "passer_markets": 3}, "CHECK constraint"),  # the schema's
])
def test_ad5_a_check_the_store_refuses_does_not_cost_a_new_scan_its_results(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture,
    spoiled: dict[str, int], refusal: str,
) -> None:
    """AD-5, AD-22 (Edvard, 2026-11-28: a bug in the Copy phase must not cost a Scan its results; found by a planted
    bug in Story 6.3): a Random Group Check the store will not take is refused when the Scan is finished, one step
    after the Copy phase. The refusal is logged and the Scan finishes without a Copy Test, no Copy rows and no
    check, with its Hold-up results; the job is done, not failed. Once the cause is gone a Copy Test job gives it
    one. Anything else still fails the job, and is not logged as a refused Copy Test: a refusal that is not about
    the Copy Test, and a database that was locked for a moment, which must not cost the Scan a sound Copy Test."""
    made = Planted(tmp_path, [pathed_wallet("copied", (100, 70), (12, 8), "drift"), planted_wallet("quiet", (100, 50), (9, 5))])
    real = copytest.random_group_check
    try:
        with monkeypatch.context() as patched, caplog.at_level("ERROR", logger="liquidoracle.services.scan"):
            patched.setattr(scan_module.copytest, "random_group_check", lambda *a, **k: replace(real(*a, **k), **spoiled))
            scan_id, job_id = made.scan()
        assert "was refused by the store" in caplog.text and refusal in caplog.text
        scan = made.store.scan(scan_id)
        assert made.store.job(job_id).status is JobStatus.DONE and scan.step is ScanStep.DONE and not scan.copied
        assert made.store.copy_results(scan_id) == () and made.store.copy_check(scan_id) is None
        assert len(made.store.group_results(scan_id)) == 2
        assert made.jobs.start_copy_test(scan_id) is not None and made.worker.run_once()
        assert made.store.scan(scan_id).copied and made.store.copy_check(scan_id).pool == 1

        caplog.clear()
        with monkeypatch.context() as patched, caplog.at_level("ERROR", logger="liquidoracle.services.scan"):
            patched.setattr(scan_module, "hold_up_scan", lambda *a, **k: [])  # the Hold-up rows refused: not the Copy Test
            other, failing = made.jobs.start_scan(DAY, made.size, seed=SEED)
            assert made.worker.run_once()
        assert made.store.job(failing).status is JobStatus.FAILED and made.store.scan(other).step is ScanStep.RANKED
        assert "refused by the store" not in caplog.text

        finish, calls = Store.finish_scan, []

        def locked(self: Store, scan_id: int, groups: object, copy: object) -> None:
            calls.append(copy)
            raise sqlite3.OperationalError("database is locked")

        with monkeypatch.context() as patched, caplog.at_level("ERROR", logger="liquidoracle.services.scan"):
            patched.setattr(Store, "finish_scan", locked)
            third, stuck = made.jobs.start_scan(DAY, made.size, seed=SEED)
            assert made.worker.run_once()
        assert Store.finish_scan is finish and len(calls) == 1 and calls[0] is not None  # tried once, with its Copy Test
        assert made.store.job(stuck).status is JobStatus.FAILED and made.store.scan(third).step is ScanStep.RANKED
        assert "refused by the store" not in caplog.text
    finally:
        made.store.close()
