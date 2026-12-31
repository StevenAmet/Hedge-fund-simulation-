"""A personal $10,000 paper account with two starting portfolios and six fictional stocks."""

import numpy as np
import pandas as pd

from .engine import RETAIL_CAPITAL, ranks, trade_plan


def example_inputs(*, start_in_cash=False):
    """Provide fresh inputs for a session, with the original fictional prices."""
    return pd.DataFrame(
        dict(
            p12=[80, 50, 100, 150, 75, 40],
            p1=[100, 52, 98, 180, 81, 36],
            close=[100, 50, 100, 200, 80, 40],
            eps=[4, 5, 5, 16, 4.8, -2],
            gp=[45, 40, 120, 125, 90, 60],
            assets=[150, 200, 200, 250, 200, 150],
            held=[0] * 6 if start_in_cash else [20, 20, 10, 20, 0, 0],
        ),
        index=list("ABCDEF"),
    )


def simulate_month(frame, cap=0.30, *, equal=False, fee_bps=10):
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
    opening_cash = RETAIL_CAPITAL * 100 - int(held @ prices)
    if opening_cash < 0:
        raise ValueError(
            f"Holdings exceed the ${RETAIL_CAPITAL:,} balance by ${-opening_cash / 100:,.2f}. "
            "Reduce the share counts in Mandate or select All cash."
        )
    plan = trade_plan(
        RETAIL_CAPITAL * 100,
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
    final = round(float(RETAIL_CAPITAL + x.pnl.sum() - x.fee.sum()), 2)
    return x, dict(
        cash=plan["cash"] / 100,
        fees=x.fee.sum(),
        final=final,
        next_D=int(np.floor(final * min(0.30, cap) / 184)) - int(x.shares.loc["D"]),
    )


def tutorial(cap=0.30, *, start_in_cash=False):
    return simulate_month(example_inputs(start_in_cash=start_in_cash), cap)


def lesson_data():
    """Always render both answer keys from the same model, even with cached study data."""
    ledger, answer = tutorial()
    first, first_answer = tutorial(start_in_cash=True)
    return {
        "capital": RETAIL_CAPITAL,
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
