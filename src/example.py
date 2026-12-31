"""An independent check of the user's eight slides, with hypothetical A–F inputs."""

import numpy as np
import pandas as pd

from .engine import ranks, trade_plan


def tutorial(cap=0.30):
    frame = pd.DataFrame(
        dict(
            p12=[80, 50, 100, 150, 75, 40],
            p1=[100, 52, 98, 180, 81, 36],
            close=[100, 50, 100, 200, 80, 40],
            eps=[4, 5, 5, 16, 4.8, -2],
            gp=[45, 40, 120, 125, 90, 60],
            assets=[150, 200, 200, 250, 200, 150],
        ),
        index=list("ABCDEF"),
    )
    x = ranks(frame, cap)
    h = np.array([200, 200, 100, 200, 0, 0])
    plan = trade_plan(
        10000000, x.target.values, x.close.values, h, x.close.values * 100, 2000000, 10, cap
    )
    x["held"] = h
    x["shares"] = plan["target"]
    x["order"] = plan["delta"]
    x["fee"] = plan["fee"] / 100
    x["pnl"] = x.shares * x.close * np.array([0.04, -0.02, 0.01, -0.08, 0, 0])
    final = 100000 + x.pnl.sum() - x.fee.sum()
    return x, dict(
        cash=plan["cash"] / 100,
        fees=x.fee.sum(),
        final=final,
        next_D=int(np.floor(final * min(0.30, cap) / 184)) - int(x.shares.loc["D"]),
    )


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
        f"Ending balance ${summary['final']:,.2f} | Change from $100,000 ${summary['final'] - 100_000:+,.2f}"
    )
    print(f"Next hypothetical adjustment for D {summary['next_D']:+d} shares")
