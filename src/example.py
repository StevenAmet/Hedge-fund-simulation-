"""One fictional retail month, sized to a user-supplied USD balance."""

import re
from decimal import Decimal

import numpy as np
import pandas as pd

from .engine import RETAIL_CAPITAL, ranks, trade_plan

# Leave headroom for additions and fee arithmetic without losing single cents.
MAX_CENTS = (1 << 52) - 1
PRICES = [100, 50, 100, 200, 80, 40]
OPENING_PCT = [20, 10, 10, 40, 0, 0]


def balance_cents(amount):
    """Allow plain USD, thousands separators, cents and optional k shorthand."""
    message = "Enter a positive USD balance, such as 5000, $5,000.50 or 5k."
    raw = str(amount).strip()
    match = re.fullmatch(r"\$? *([0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(\.[0-9]{1,2})? *([kK]?)", raw)
    if not match or len(raw) > 32:
        raise ValueError(message)
    whole, fraction, suffix = match.groups()
    dollars = Decimal(whole.replace(",", "") + (fraction or ""))
    cents = int(dollars * (100_000 if suffix else 100))
    if cents <= 0:
        raise ValueError(message)
    if cents > MAX_CENTS:
        raise ValueError("This amount is too large to calculate the balance to the cent.")
    return cents


def example_inputs(*, start_in_cash=False, capital=RETAIL_CAPITAL):
    """Scale the sample positions to whole shares. Any unspent amount stays in cash."""
    cents = balance_cents(capital)
    quantities = [cents * pct // (price * 10_000) for pct, price in zip(OPENING_PCT, PRICES)]
    return pd.DataFrame(
        dict(
            p12=[80, 50, 100, 150, 75, 40],
            p1=[100, 52, 98, 180, 81, 36],
            close=PRICES,
            eps=[4, 5, 5, 16, 4.8, -2],
            gp=[45, 40, 120, 125, 90, 60],
            assets=[150, 200, 200, 250, 200, 150],
            held=[0] * 6 if start_in_cash else quantities,
        ),
        index=list("ABCDEF"),
    )


def simulate_month(frame, cap=0.30, *, capital=RETAIL_CAPITAL, equal=False, fee_bps=10):
    """Recalculate the worked month for edited signals and starting quantities."""
    if not frame.index.equals(pd.Index(list("ABCDEF"))):
        raise ValueError("The worked example requires stocks A through F in order.")
    x = ranks(frame, cap)
    if equal:
        x["target"] = 0.15
    held = x.held.to_numpy(dtype=float)
    if not np.isfinite(held).all() or (held < 0).any() or (held % 1 != 0).any():
        raise ValueError("Enter a non-negative whole number of shares for each stock.")
    prices = np.rint(x.close.values * 100).astype(np.int64)
    cents = balance_cents(capital)
    opening_cash = cents - sum(int(n) * int(price) for n, price in zip(held, prices))
    if opening_cash < 0:
        raise ValueError(
            f"Holdings exceed the ${cents / 100:,.2f} balance by ${-opening_cash / 100:,.2f}. "
            "Reduce the share counts in Mandate or select All cash."
        )
    plan = trade_plan(
        cents,
        x.target.values,
        x.close.values,
        held,
        prices,
        opening_cash,
        fee_bps,
        0.30 if equal else cap,
    )
    x["shares"] = plan["target"]
    x["order"] = plan["delta"]
    x["fee"] = plan["fee"] / 100
    x["pnl"] = (x.shares * x.close * np.array([0.04, -0.02, 0.01, -0.08, 0, 0])).round(2)
    final_cents = cents + round(x.pnl.sum() * 100) - int(plan["fee"].sum())
    next_shares = int(Decimal(final_cents) * Decimal(str(min(0.30, cap))) // 18_400)
    return x, dict(
        cash=plan["cash"] / 100,
        fees=int(plan["fee"].sum()) / 100,
        final=final_cents / 100,
        next_D=next_shares - int(x.shares.loc["D"]),
    )


def tutorial(cap=0.30, *, start_in_cash=False, capital=RETAIL_CAPITAL):
    frame = example_inputs(start_in_cash=start_in_cash, capital=capital)
    return simulate_month(frame, cap, capital=capital)


def lesson_data(capital=RETAIL_CAPITAL):
    """Always render both answer keys from the same model, even with cached study data."""
    ledger, answer = tutorial(capital=capital)
    first, first_answer = tutorial(start_in_cash=True, capital=capital)
    return {
        "capital": balance_cents(capital) / 100,
        "maxCents": MAX_CENTS,
        "openingPct": OPENING_PCT,
        "lesson": ledger.rename_axis("symbol").reset_index().to_dict("records"),
        "answer": answer,
        "cashLesson": first.rename_axis("symbol").reset_index().to_dict("records"),
        "cashAnswer": first_answer,
    }


if __name__ == "__main__":
    ledger, summary = tutorial()
    print(
        ledger[
            [
                "momentum",
                "value",
                "quality",
                "votes",
                "target",
                "held",
                "shares",
                "order",
                "fee",
                "pnl",
            ]
        ]
        .round(4)
        .to_string()
    )
    print(f"Cash after orders ${summary['cash']:,.2f} | Fees ${summary['fees']:,.2f}")
    print(
        f"Ending balance ${summary['final']:,.2f} | Change from ${RETAIL_CAPITAL:,} ${summary['final'] - RETAIL_CAPITAL:+,.2f}"
    )
    print(f"Next hypothetical adjustment for D {summary['next_D']:+d} shares")
