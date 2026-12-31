"""Research simulator. No broker code. Prices, cash, commissions and P&L settle in integer cents."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .inputs import DECADE, MAIN, OUT, load

RETAIL_CAPITAL = 10_000
FACTORS = ("momentum", "value", "quality")
STUDIES = {"smurfit": (MAIN, "2025-12", "2026-11"), "decade": (DECADE, "2016-01", "2025-12")}


@dataclass(frozen=True)
class Mandate:
    capital: int = RETAIL_CAPITAL
    cap: float = 0.30
    fee_bps: int = 10

    def __post_init__(self):
        if not (
            0 < self.cap <= 0.30
            and 0 <= self.fee_bps <= 100
            and int(self.fee_bps) == self.fee_bps
            and 1000 <= self.capital <= 100000000
        ):
            raise ValueError("Check capital, position limit and transaction fee")


def ranks(frame, cap=0.30):
    """Tie-break by ticker. Exactly two votes per factor, each worth 15% of NAV."""
    if len(frame) != 6 or frame.index.has_duplicates or not (0 < cap <= 0.30):
        raise ValueError("Six distinct names and a positive cap no higher than 30% are required")
    x = frame.copy()
    if (
        not np.isfinite(
            x[["p1", "p12", "close", "eps", "gp", "assets"]].to_numpy(dtype=float)
        ).all()
        or (x[["p1", "p12", "close", "assets"]] <= 0).any().any()
    ):
        raise ValueError("Missing or invalid inputs")
    x["momentum"] = x.p1 / x.p12 - 1
    x["value"] = x.eps / x.close
    x["quality"] = x.gp / x.assets
    x["votes"] = 0
    for col in FACTORS:
        x[col + "_rank"] = x[col].sort_index().rank(method="first", ascending=False).astype(int)
        x["votes"] += x[col + "_rank"].le(2).astype(int)
    x["raw"] = x.votes * 0.15
    x["target"] = x.raw.clip(upper=cap)
    if x.votes.sum() != 6 or x.target.sum() > 0.900000001:
        raise ArithmeticError("Allocation failed")
    return x


def weight_target(frame, style, cap):
    if style == "equal":
        return np.full(len(frame), 0.15)
    if style == "uncapped":
        return frame.raw.to_numpy()
    if style == "model":
        return np.minimum(frame.raw.to_numpy(), cap)
    raise ValueError("Unknown portfolio")


class Dataset:
    def __init__(self, prices, quarters, names=MAIN):
        self.names = list(names)
        sub = prices[prices.symbol.isin(names)].sort_values("date")
        self.p = {
            c: sub.pivot(index="date", columns="symbol", values=c)[self.names]
            for c in ("open", "close", "adj_close", "dividend", "split")
        }
        self.dates = self.p["close"].index
        self.months = self.dates.to_period("M")
        self.q = {s: quarters.loc[quarters.symbol == s].sort_values("end") for s in names}
        self.splits = {s: self.p["split"][s].dropna().loc[lambda r: r != 1] for s in names}
        self.bounds = {m: np.flatnonzero(self.months == m) for m in self.months.unique()}

    def signals(self, i):
        t = self.dates[i]
        m = self.months[i]
        a = self.bounds[m - 12][-1]
        b = self.bounds[m - 1][-1]
        out = []
        for j, s in enumerate(self.names):
            q = self.q[s]
            # Conservative one-date lag because SEC Company Facts gives a date, not the close time.
            seen = q.loc[q.filed < t].tail(4)
            if (
                len(seen) != 4
                or (t - seen.end.iloc[-1]).days > 185
                or not seen.end.diff().dt.days.dropna().between(75, 105).all()
            ):
                raise ValueError(f"{s} has no usable trailing four quarters at {t.date()}")
            if s == "SW" and seen.end.iloc[0] < pd.Timestamp("2024-12-31"):
                raise ValueError("Require four complete post-combination quarters")
            split = self.splits[s]
            eps = sum(
                row.eps / float(split.loc[(split.index > row.filed) & (split.index <= t)].prod())
                for row in seen.itertuples()
            )
            out.append(
                dict(
                    symbol=s,
                    close=float(self.p["close"].iat[i, j]),
                    p12=float(self.p["adj_close"].iat[a, j]),
                    p1=float(self.p["adj_close"].iat[b, j]),
                    date12=str(self.dates[a].date()),
                    date1=str(self.dates[b].date()),
                    eps=round(eps, 7),
                    gp=float(seen.gp.sum()),
                    assets=int(seen.assets.iloc[-1]),
                    period_end=str(seen.end.iloc[-1].date()),
                    filed=str(seen.filed.max().date()),
                    filings="|".join(seen.accession.tolist()),
                )
            )
        return ranks(pd.DataFrame(out).set_index("symbol"))

    def schedule(self, start, end):
        result = []
        for m in pd.period_range(start, end, freq="M"):
            group = self.bounds[m]
            i = group[0] - 1
            if i < 0:
                raise ValueError("Missing prior close")
            if self.p["close"].iloc[i : group[-1] + 1].isna().any().any():
                raise ValueError(f"Missing price for {m}")
            result.append((i, group, self.signals(i)))
        return result


def delta_orders(nav, weights, prior_close, held, pending=None):
    """Dollars in, signed whole shares out. Net open orders only if they point towards target."""
    p = np.asarray(prior_close, float)
    w = np.asarray(weights, float)
    h = np.asarray(held, float)
    o = np.zeros_like(h) if pending is None else np.asarray(pending, float)
    if (
        not (p.shape == w.shape == h.shape == o.shape)
        or not np.isfinite(np.r_[nav, p, w, h, o]).all()
        or nav <= 0
        or (p <= 0).any()
        or (h < 0).any()
        or (h % 1 != 0).any()
        or (o % 1 != 0).any()
        or (w < 0).any()
        or w.sum() > 0.900000001
    ):
        raise ValueError("Invalid order inputs")
    target = np.floor(nav * w / p + 1e-10).astype(np.int64)
    needed = target - h
    if ((o != 0) & ((o * needed <= 0) | (np.abs(o) > np.abs(needed)))).any():
        raise ValueError("Pause and reconcile conflicting open orders")
    return target, (needed - o).astype(np.int64)


def reserve_batch(target, op, weights, after, cash):
    """Cover part of a large cash deficit before trimming the last whole shares."""
    gap = (after - 10 * cash) / 10
    if gap <= 20 * op.max():
        return None
    # Cut only overweight lines, by at most half their excess. The next pass
    # recalculates both commissions and the exact cash floor.
    excess = target * op - np.asarray(weights) * after
    cuts = np.floor(np.maximum(0, excess) / (2 * op)).astype(np.int64)
    if 0 < cuts @ op < gap:
        return cuts
    return None


def trade_plan(nav_cents, weights, last, held, op, opening_cash, fee_bps, cap):
    """Commit prior-close quantities, then trim for opening gaps and the cash floor."""
    held = np.asarray(held, dtype=np.int64)
    op = np.asarray(op, dtype=np.int64)
    if (op <= 0).any():
        raise ValueError("Opening price must be positive")
    requested, _ = delta_orders(nav_cents / 100, weights, last, held)
    nav = int(opening_cash + held @ op)
    # A gap may require a smaller order. Never chase lower prices by increasing the plan.
    target = np.minimum(requested, np.floor(nav * cap / op + 1e-10).astype(np.int64))
    while True:
        delta = target - held
        fee = (np.abs(delta) * op * fee_bps + 5000) // 10000
        cash = int(opening_cash - delta @ op - fee.sum())
        after = int(nav - fee.sum())
        if after <= 0:
            raise ArithmeticError("No equity remaining")
        # The stock limit is on the pre-cost target, as in the slides. Cash is tested after fees.
        if cash * 10 < after:
            batch = reserve_batch(target, op, weights, after, cash)
            if batch is not None:
                target -= batch
                continue
            # Remove one share from the most overweight line, then recheck fees.
            k = int(
                np.argmax(np.where(target > 0, target * op - np.asarray(weights) * after, -np.inf))
            )
            target[k] -= 1
        else:
            break
        if (target < 0).any():
            raise ArithmeticError("Insufficient funds")
    return dict(requested=requested, target=target, delta=delta, fee=fee, cash=cash, open_nav=after)


def reconcile(expected, statement):
    """The next paper run must be paused on a cash or quantity mismatch."""
    if set(expected) != set(statement):
        return False
    return all(
        round(float(expected[k]) * 100) == round(float(statement[k]) * 100)
        if k == "cash"
        else expected[k] == statement[k]
        for k in expected
    )


def replay(ds, schedule, c=Mandate(), style="model"):
    """Previous close -> next opening fill -> closes. An ex-date dividend belongs to prior owners."""
    names = ds.names
    cash = int(round(c.capital * 100))
    held = np.zeros(len(names), dtype=np.int64)
    close = np.rint(ds.p["close"].to_numpy() * 100)
    opening = np.rint(ds.p["open"].to_numpy() * 100)
    dv = ds.p["dividend"].to_numpy()
    splits = ds.p["split"].to_numpy()
    account = []
    journal = []
    marks = []
    equity = cash
    for i, interval, frame in schedule:
        before = equity
        start_cash = cash
        start_pos = held * close[i].astype(np.int64)
        start_qty = held.copy()
        weights = weight_target(frame, style, c.cap)
        dividends = np.zeros(len(names), dtype=np.int64)
        fee = trade = op = plan = None
        month = str(ds.months[i + 1])
        for j in interval:
            if not np.isfinite(splits[j]).all() or not np.isfinite(dv[j]).all():
                raise ValueError("Incomplete corporate actions")
            if np.any(splits[j] != 1):
                units = held * splits[j]
                if (units % 1).any():
                    raise ValueError("Fractional corporate action requires review")
                held = units.astype(np.int64)
            credit = np.floor(held * dv[j] * 100 + 0.5 + 1e-7).astype(np.int64)
            cash += int(credit.sum())
            dividends += credit
            if j == i + 1:
                op = opening[j].astype(np.int64)
                plan = trade_plan(
                    before,
                    weights,
                    close[i] / (100 * splits[j]),
                    held,
                    op,
                    cash,
                    c.fee_bps,
                    0.45 if style == "uncapped" else (0.30 if style == "equal" else c.cap),
                )
                trade = plan["delta"] * op
                cash = plan["cash"]
                held = plan["target"].copy()
                fee = plan["fee"]
                if 10 * cash < plan["open_nav"]:
                    raise ArithmeticError("Cash reserve failed")
            equity = int(cash + held @ close[j].astype(np.int64))
            if cash < 0 or (held < 0).any():
                raise ArithmeticError("Leverage or short detected")
            marks.append(
                dict(
                    date=str(ds.dates[j].date()), month=month, equity=equity / 100, cash=cash / 100
                )
            )
        end_pos = held * close[interval[-1]].astype(np.int64)
        price_pnl = end_pos - start_pos - trade
        pnl = price_pnl + dividends - fee
        if before + int(pnl.sum()) != equity or cash != start_cash + int(
            dividends.sum() - trade.sum() - fee.sum()
        ):
            raise ArithmeticError("Unreconciled monthly ledger")
        row = dict(
            month=month,
            signal=str(ds.dates[i].date()),
            fill=str(ds.dates[i + 1].date()),
            end=str(ds.dates[interval[-1]].date()),
            start=before / 100,
            start_cash=start_cash / 100,
            opening_cash=plan["cash"] / 100,
            buys=int(trade[trade > 0].sum()) / 100,
            sales=-int(trade[trade < 0].sum()) / 100,
            fees=int(fee.sum()) / 100,
            dividends=int(dividends.sum()) / 100,
            market=int(price_pnl.sum()) / 100,
            turnover=int(abs(trade).sum()) / before,
            cash=cash / 100,
            equity=equity / 100,
            pnl=(equity - before) / 100,
            ret=equity / before - 1,
            weight_cash=round(1 - weights.sum(), 6),
            post_cash=plan["cash"] / plan["open_nav"],
        )
        account.append(row)
        for k, s in enumerate(names):
            journal.append(
                dict(
                    month=month,
                    signal=row["signal"],
                    fill=row["fill"],
                    symbol=s,
                    start_qty=int(start_qty[k]),
                    start_value=start_pos[k] / 100,
                    weight=weights[k],
                    requested=int(plan["requested"][k]),
                    order=int(plan["delta"][k]),
                    pre_cost_weight=plan["target"][k] * op[k] / (plan["open_nav"] + int(fee.sum())),
                    open=op[k] / 100,
                    notional=trade[k] / 100,
                    fee=fee[k] / 100,
                    post_weight=plan["target"][k] * op[k] / plan["open_nav"],
                    end_qty=int(held[k]),
                    end_close=close[interval[-1], k] / 100,
                    end_value=end_pos[k] / 100,
                    price_pnl=price_pnl[k] / 100,
                    dividend=dividends[k] / 100,
                    pnl=pnl[k] / 100,
                )
            )
    return pd.DataFrame(account), pd.DataFrame(journal), pd.DataFrame(marks)


def stats(run, start=None, end=None):
    monthly, orders, daily = run
    start = start or monthly.month.iloc[0]
    end = end or monthly.month.iloc[-1]
    sub = monthly[monthly.month.between(start, end)]
    d = daily[daily.month.between(start, end)]
    nav = np.r_[sub.start.iloc[0], d.equity.values]
    total = nav[-1] / nav[0] - 1
    drawdown = nav / np.maximum.accumulate(nav) - 1
    return dict(
        start=start,
        end=end,
        months=len(sub),
        begin=float(nav[0]),
        equity=float(nav[-1]),
        total=float(total),
        cagr=float((1 + total) ** (12 / len(sub)) - 1),
        dd=float(drawdown.min()),
        fees=float(sub.fees.sum()),
        income=float(sub.dividends.sum()),
        turnover=float(sub.turnover.mean()),
        trades=int((orders.month.between(start, end) & (orders.order != 0)).sum()),
    )


def run_study(study, config=Mandate(), folder=OUT):
    names, start, end = STUDIES[study]
    ds = Dataset(*load(folder), names)
    schedule = ds.schedule(start, end)
    base = replay(ds, schedule, config)
    equal = replay(ds, schedule, config, "equal")
    return ds, schedule, base, equal
