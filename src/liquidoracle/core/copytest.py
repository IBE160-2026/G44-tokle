"""The Copy Test's per-Wallet maths: what a follower copying a Wallet's buys late would have made (FR-18a).

A follower sees a buy and copies it one Copy Delay later, at the price recorded then plus the Spread
Allowance, and pays the Market's fee. Each buy fill of a Position is copied at its own time, for the
part of it the Wallet still held at resolution. Pure: the prices are handed in, and the same Positions,
fills, prices and Seed always give the same numbers (AD-15).

The Random Group Check then asks whether the Passers' result could be luck (FR-18b): their average
Follower Return at the Main Copy Delay is set against that of 10,000 random groups of the same size
drawn from the Copy Pool, the Scan's Wallets with enough priced bets.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence

import numpy as np

from liquidoracle.core.holdup import MIN_AFTER_BETS
from liquidoracle.core.prices import price_at
from liquidoracle.core.rng import generator
from liquidoracle.core.skilltest import real_pnl
from liquidoracle.records import (
    ActivityRow,
    CopyCheck,
    CopyResult,
    CopyVerdict,
    FollowerResult,
    Market,
    Position,
    PositionSet,
    PricePoint,
)

COPY_DELAYS = (60, 300, 1800)  # PRD Glossary, Copy Delay: 1, 5 and 30 minutes, in seconds
MAIN_COPY_DELAY = 300  # PRD Glossary, Main Copy Delay: the only one that gives a Copy Verdict (FR-18b)
SPREAD_ALLOWANCE = 0.005  # [ASSUMPTION] PRD Glossary: half a cent added to the price a follower pays
SAMPLE_SIZE = 100  # [ASSUMPTION] PRD Glossary, Copy Sample: at most this many Positions per Wallet
PURPOSE = "copysample"  # AD-15: the random purpose of the Copy Sample draw; the unit is the Wallet
GROUP_PURPOSE = "randomgroup"  # AD-15: the random purpose of the Random Group Check
GROUP_UNIT = "copy"  # AD-15: the unit of a group test is the test itself, so every Scan's check has this one id
GROUPS = 10_000  # FR-18b: the random groups drawn
MIN_GROUPS = 1_000  # [ASSUMPTION] FR-18b: with fewer different groups possible the check says Not enough data
COPY_ALPHA = 0.05  # FR-18b: Beat random picks below this Copy p-value
# FR-18b, AD-20: no Copy Verdict is shown while the shared-Markets gate fails (Edvard, 2026-11-28). It fails:
# when 10 coin-flipper Passers hold the same 40 Markets the check passes in 301 of 1,000 planted Scans, against
# a limit of 7% (tests/test_randomgroup.py, which also fails if this is True while the gate still fails). The
# check does not know that Wallets sharing their bets win and lose together. Changing that is a plan change.
COPY_VERDICT_SHOWN = False
_DRAW_CELLS = 2_000_000  # the most random numbers held at once while drawing; never changes a result

Key = tuple[str, str]  # (condition_id, token_id): one Position
Fills = Mapping[Key, Sequence[ActivityRow]]


def is_priced(passer: bool, after_positions: int) -> bool:
    """Is this Scan Wallet priced? Every Before-Cut-off Passer is (FR-18a shows each one), and every other
    Wallet with at least the Minimum After-bets tested after Positions: with fewer it can never be in the
    Copy Pool (FR-18b), so its prices would be fetched for nothing."""
    return passer or after_positions >= MIN_AFTER_BETS


def copy_sample(tested: Iterable[Position], *, seed: int, wallet: str) -> tuple[Position, ...]:
    """The Copy Sample (PRD Glossary): all of the Wallet's tested after Positions if at most `SAMPLE_SIZE`,
    otherwise that many drawn without replacement with the Seed.

    The Positions are sorted by (condition, token) before the draw and the Wallet has its own random
    stream (AD-15), so the sample depends on the Positions and the Seed only, not on their order or on
    which Wallets were sampled before. Returned in that sorted order.
    """
    ordered = sorted(tested, key=_key)
    if len(ordered) <= SAMPLE_SIZE:
        return tuple(ordered)
    picks = generator(seed, PURPOSE, wallet).choice(len(ordered), size=SAMPLE_SIZE, replace=False)
    return tuple(ordered[i] for i in sorted(int(i) for i in picks))


def buy_fills(sample: Iterable[Position], activity: Iterable[ActivityRow]) -> dict[Key, tuple[ActivityRow, ...]]:
    """The buy fills of each sampled Position, oldest first: the fills a follower copies (AD-10)."""
    wanted = {_key(position) for position in sample}
    found: dict[Key, list[ActivityRow]] = {key: [] for key in wanted}
    for row in activity:
        if row.type == "TRADE" and row.side == "BUY" and row.token_id is not None:
            key = (row.condition_id, row.token_id)
            if key in wanted:
                found[key].append(row)
    # Sorted, so the sums below do not depend on the order the rows arrived in.
    return {key: tuple(sorted(rows, key=lambda r: (r.timestamp, r.size, r.price, r.usdc_size))) for key, rows in found.items()}


def fill_times(fills: Fills) -> dict[str, tuple[int, ...]]:
    """Each token's buy times: what the price windows are planned from (`core/prices.fill_windows`)."""
    return {token_id: tuple(row.timestamp for row in rows) for (_, token_id), rows in fills.items()}


def follower_fee(shares: float, price: float, market: Market) -> float:
    """The Follower Fee (PRD Glossary): what the Market would charge for buying `shares` at `price`.

    shares x rate x (p(1 - p))^exponent, the formula the Own Fee check uses (AD-12), with the rate the
    Market lists today (Edvard, 2026-11-28). 0 where the Market charges no fee or lists no schedule,
    and 0 at a price of 1 (the cap) or 0, where p(1 - p) is 0 whatever the exponent.
    """
    if not market.fees_enabled or market.fee_rate is None or market.fee_exponent is None:
        return 0.0
    base = price * (1.0 - price)
    if base <= 0.0:  # 0 ** 0 would charge the full rate, and 0 to a negative power is an error
        return 0.0
    return shares * market.fee_rate * base**market.fee_exponent


def follow(
    sample: Sequence[Position],
    fills: Fills,
    markets: Mapping[str, Market],
    points_of: Callable[[str], Sequence[PricePoint]],
    delay: int,
) -> FollowerResult:
    """The Copy Sample copied at one Copy Delay (FR-18a).

    Each buy fill is copied at its own time plus `delay`, at the recorded price then (`price_at`) plus
    the Spread Allowance, capped at 1. Its size s is the fill's share of the shares held at resolution:
    the held shares are split over the buy fills in proportion to their size, so a sell is not taken
    off the first or the last fill. A copy time after the Market closed gets no rule of its own: it
    is priced if a price was recorded then and left out if none was.
    Follower PnL = sum of s x (o - price paid) - Follower Fee; money spent = sum of s x price paid +
    Follower Fee. A Position is priced only when every one of its buy fills has a price; otherwise the
    whole Position is left out and counted (Edvard, 2026-11-28). `points_of(token_id)` gives one
    token's price points, oldest first.
    """
    pnl: list[float] = []
    spent: list[float] = []
    priced: list[Position] = []
    for position in sample:
        rows = fills.get(_key(position), ())
        market = markets[position.condition_id]
        if not rows or position.outcome is None:
            raise ValueError(f"Copy Sample Position {position.token_id} has no buy fill or no outcome")
        bought = math.fsum(row.size for row in rows)
        points = points_of(position.token_id)
        terms: list[tuple[float, float]] = []
        for row in rows:
            recorded = price_at(points, row.timestamp + delay)
            if recorded is None:
                break
            paid = min(1.0, recorded + SPREAD_ALLOWANCE)
            shares = row.size * position.shares_held / bought
            fee = follower_fee(shares, paid, market)
            terms.append((shares * (position.outcome - paid) - fee, shares * paid + fee))
        if len(terms) < len(rows):
            continue  # a fill with no recorded price: the whole Position is left out of this delay
        priced.append(position)
        pnl.extend(term[0] for term in terms)
        spent.extend(term[1] for term in terms)
    return FollowerResult(
        delay=delay,
        priced=len(priced),
        left_out=len(sample) - len(priced),
        follower_pnl=math.fsum(pnl),
        spent=math.fsum(spent),
        own_pnl=real_pnl(PositionSet(tested=tuple(priced), slivers=(), left_out=())),
    )


def copy_result(
    wallet: str,
    after_positions: int,
    sample: Sequence[Position],
    fills: Fills,
    markets: Mapping[str, Market],
    points_of: Callable[[str], Sequence[PricePoint]],
    *,
    not_fully_read: bool = False,
) -> CopyResult:
    """One priced Wallet's result at every Copy Delay, over its Copy Sample ("priced N of M", FR-18a)."""
    return CopyResult(
        wallet=wallet,
        after_positions=after_positions,
        sampled=len(sample),
        not_fully_read=not_fully_read,
        delays=tuple(follow(sample, fills, markets, points_of, delay) for delay in COPY_DELAYS),
    )


def in_pool(result: CopyResult) -> bool:
    """Is this priced Wallet in the Copy Pool (PRD Glossary)? It is with at least the Minimum After-bets Copy
    Sample Positions priced at the Main Copy Delay, a Passer by the same rule as any other Wallet. A Wallet
    with no Follower Return there (nothing spent) has no score to average and is not in it."""
    main = result.at(MAIN_COPY_DELAY)
    return main.priced >= MIN_AFTER_BETS and main.follower_return is not None


def shared_markets(samples: Iterable[Iterable[Position]]) -> tuple[int, int]:
    """Of the Markets in the Passers' Copy Samples, how many two or more Passers hold, and how many there are
    (FR-18b). `samples` is one Copy Sample per Passer. By Market, not by outcome: two Passers on opposite
    sides of one Market share it, because their results there are tied to each other all the same."""
    holders = Counter(condition_id for sample in samples for condition_id in {p.condition_id for p in sample})
    return sum(1 for count in holders.values() if count >= 2), len(holders)


def random_group_check(
    results: Sequence[CopyResult],
    passers: Collection[str],
    *,
    seed: int,
    shared: int,
    passer_markets: int,
) -> CopyCheck:
    """The Random Group Check on a Scan's Copy results (FR-18b).

    `passers` are the Scan's Before-Cut-off Passers; those in the Copy Pool are scored by their average
    Follower Return at the Main Copy Delay, each Wallet counting equally. `GROUPS` random groups of the
    same size are drawn from the Pool, no Wallet twice in a group, and the Copy p-value is
    (1 + groups scoring at or above the Passers) / (1 + `GROUPS`). Nothing is drawn, and there is no
    p-value, when no Passer is in the Pool or fewer than `MIN_GROUPS` different groups exist.

    The Pool is put in address order and the check has its own random stream (AD-15), so the result
    depends on the results and the Seed only. Scores are compared as exactly rounded sums (`math.fsum`),
    which do not depend on the order of their terms: a drawn group that is the Passers themselves always
    ties with them. `shared` and `passer_markets` (from `shared_markets`) are carried into the result; they
    have no default, so a caller cannot store "0 of 0 Markets shared" by leaving them out.
    """
    wallets = [result.wallet for result in results]
    if len(set(wallets)) != len(wallets):
        raise ValueError("a Wallet is in the Random Group Check twice")
    pool = sorted((result for result in results if in_pool(result)), key=lambda result: result.wallet)
    returns = [result.at(MAIN_COPY_DELAY).follower_return for result in pool]
    inside = [i for i, result in enumerate(pool) if result.wallet in passers]
    size, picked = len(pool), len(inside)
    unread = sum(1 for result in pool if result.not_fully_read)
    target = math.fsum(returns[i] for i in inside)
    score = target / picked if picked else None
    if not picked or math.comb(size, picked) < MIN_GROUPS:
        return CopyCheck(
            pool=size, passers=picked, score=score, drawn=0, at_or_above=None, p_value=None,
            shared_markets=shared, passer_markets=passer_markets, not_fully_read=unread,
        )
    rng = generator(seed, GROUP_PURPOSE, GROUP_UNIT)
    at_or_above = 0
    rows = max(1, _DRAW_CELLS // size)
    for start in range(0, GROUPS, rows):
        # One uniform number per Wallet and group: the Wallets with the `picked` smallest are the group, so no
        # Wallet is in it twice. A stable sort has one answer whatever the system, also if two numbers tie.
        drawn = rng.random((min(rows, GROUPS - start), size))
        for group in np.argsort(drawn, axis=1, kind="stable")[:, :picked].tolist():
            if math.fsum(returns[i] for i in group) >= target:
                at_or_above += 1
    p_value = (1 + at_or_above) / (1 + GROUPS)
    return CopyCheck(
        pool=size, passers=picked, score=score, drawn=GROUPS, at_or_above=at_or_above, p_value=p_value,
        shared_markets=shared, passer_markets=passer_markets, not_fully_read=unread,
    )


def copy_verdict(check: CopyCheck) -> CopyVerdict:
    """The Copy Verdict a check's numbers give (FR-18b): *Beat random picks* below a Copy p-value of 0.05,
    else *No better than random picks*; *Not enough data* when the check drew nothing."""
    if check.p_value is None:
        return CopyVerdict.NOT_ENOUGH_DATA
    return CopyVerdict.BEAT_RANDOM if check.p_value < COPY_ALPHA else CopyVerdict.NO_BETTER


def shown_verdict(check: CopyCheck) -> CopyVerdict | None:
    """The Copy Verdict to show for a check, or None while none is shown (`COPY_VERDICT_SHOWN`). *Not enough
    data* is always shown: it claims nothing about the Passers, so the shared-Markets gate does not touch it."""
    verdict = copy_verdict(check)
    return verdict if COPY_VERDICT_SHOWN or verdict is CopyVerdict.NOT_ENOUGH_DATA else None


def _key(position: Position) -> Key:
    return position.condition_id, position.token_id
