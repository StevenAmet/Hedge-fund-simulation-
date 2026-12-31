"""Generate auditable CSV ledgers, a snapshot of decisions and reports for the two research cohorts."""

import json
from dataclasses import replace
from pathlib import Path

import pandas as pd

from .engine import STUDIES, Dataset, Mandate, replay, stats
from .example import lesson_data
from .inputs import ISSUERS, OUT, ROOT, load

PERIODS = [
    ("Development", "2016-01", "2021-12"),
    ("Validation", "2022-01", "2023-12"),
    ("Final test", "2024-01", "2025-12"),
]


def records(frame):
    return json.loads(frame.to_json(orient="records", double_precision=10))


def audit(ds, schedule, c):
    frames = []
    for i, interval, x in schedule:
        block = x.copy().reset_index()
        block["target"] = block.raw.clip(upper=c.cap)
        block.insert(0, "signal", str(ds.dates[i].date()))
        block.insert(0, "month", str(ds.months[i + 1]))
        frames.append(block)
    return pd.concat(frames, ignore_index=True)


def comparison(scenarios):
    return pd.DataFrame([dict(portfolio=key, **stats(res)) for key, res in scenarios.items()])


def calculate(k, config=Mandate(), folder=OUT):
    if config.fee_bps > 50:
        raise ValueError("Base fee exceeds 50 bp for a double-cost comparison")
    names, start, end = STUDIES[k]
    ds = Dataset(*load(folder), names)
    schedule = ds.schedule(start, end)
    cases = {}
    for label, style, c in [
        ("Fund", "model", config),
        ("Equal weight", "equal", config),
        ("Double cost", "model", replace(config, fee_bps=2 * config.fee_bps)),
        ("Equal double", "equal", replace(config, fee_bps=2 * config.fee_bps)),
        ("20% limit", "model", replace(config, cap=0.2)),
        ("Before cap", "uncapped", config),
    ]:
        cases[label] = replay(ds, schedule, c, style)
    table = comparison(cases)
    base, equal = cases["Fund"], cases["Equal weight"]
    ranks = audit(ds, schedule, config)
    splits = []
    if k == "decade":
        for title, a, b in PERIODS:
            for name in ["Fund", "Equal weight"]:
                splits.append(dict(phase=title, portfolio=name, **stats(cases[name], a, b)))
    subset = base[1].groupby("symbol", sort=False)
    contrib = subset[["price_pnl", "dividend", "fee", "pnl"]].sum().round(2)
    contrib["selected"] = subset["weight"].apply(lambda x: int((x > 0).sum()))
    mt = base[0].copy()
    mt["equal_equity"] = equal[0].equity
    mt["equal_ret"] = equal[0].ret
    mt["equal_fees"] = equal[0].fees
    daily = base[2][["date", "month", "equity", "cash"]].copy()
    daily["equal"] = equal[2].equity
    for series in ["equity", "equal"]:
        daily[series + "_dd"] = (
            daily[series] / daily[series].cummax().clip(lower=config.capital) - 1
        )
    roll = base[1].merge(ranks, on=["month", "symbol", "signal"], validate="one_to_one")
    details = dict(
        name=k,
        symbols=names,
        summary=records(table),
        phases=splits,
        months=records(mt),
        attribution=records(contrib.reset_index()),
        stocks=records(roll),
        daily=records(daily[["date", "equity", "equal", "equity_dd", "equal_dd"]]),
    )
    frames = dict(
        signals=ranks,
        fund_monthly=mt,
        fund_orders=base[1],
        benchmark_orders=equal[1],
        benchmark_monthly=equal[0],
        daily=daily,
        performance=table,
        attribution=contrib.reset_index(),
    )
    if splits:
        frames["periods"] = pd.DataFrame(splits)
    # First-of-December paper preview is deliberately separate from complete-month statistics.
    if k == "smurfit":
        future = ds.schedule("2026-12", "2026-12")
        # Add one interval to carry the actual simulated holdings and cash into the opening fill.
        # Limit the preview to the opening session so later marks cannot influence it.
        first, days, signal = future[0]
        extended = replay(ds, schedule + [(first, days[:1], signal)], config)
        plan = extended[1].tail(6)[
            [
                "symbol",
                "signal",
                "fill",
                "start_qty",
                "start_value",
                "weight",
                "requested",
                "order",
                "open",
                "notional",
                "fee",
                "post_weight",
            ]
        ]
        plan = plan.merge(audit(ds, future, config), on=["symbol", "signal"])
        details["preview"] = records(plan)
        details["preview_cash"] = float(extended[0].iloc[-1].opening_cash)
        frames["december_preview"] = plan
    return details, frames


def build(dest=ROOT / "output", config=Mandate()):
    dest = Path(dest)
    payload = dict(names={k: v[1] for k, v in ISSUERS.items()})
    for k in STUDIES:
        d, frames = calculate(k, config)
        print(
            k,
            frames["performance"][
                ["portfolio", "equity", "total", "dd", "fees", "turnover"]
            ].to_string(index=False),
            flush=True,
        )
        payload[k] = d
        (dest / k).mkdir(exist_ok=True, parents=True)
        for name, f in frames.items():
            f.to_csv(dest / k / (name + ".csv"), index=False, float_format="%.12g")
    payload.update(lesson_data())
    pd.DataFrame(payload["lesson"]).to_csv(dest / "slide_example.csv", index=False)
    pd.DataFrame(payload["cashLesson"]).to_csv(dest / "cash_example.csv", index=False)
    print("Retail account totals", payload["answer"], payload["cashAnswer"])
    (dest / "research.json").write_text(
        json.dumps(payload, allow_nan=False, separators=(",", ":"), default=float)
    )
    return payload


if __name__ == "__main__":
    build()
