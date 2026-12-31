import json

import numpy as np
import pandas as pd
import pytest

from src.engine import FACTORS, Dataset, delta_orders, ranks, reconcile, trade_plan
from src.example import tutorial
from src.inputs import MAIN, OUT, ROOT, load
from src.reports import calculate

needs_inputs = pytest.mark.skipif(
    not (OUT / "sources.json").exists(), reason="Optional market snapshot is absent"
)
needs_report = pytest.mark.skipif(
    not (ROOT / "output/research.json").exists(), reason="Build historical reports first"
)


@pytest.fixture(scope="module")
def main():
    return calculate("smurfit")


@pytest.fixture(scope="module")
def long_run():
    return calculate("decade")


def test_eight_steps():
    x, y = tutorial()
    assert [set(x[x[key + "_rank"] <= 2].index) for key in FACTORS] == [
        set("AD"),
        set("BD"),
        set("CD"),
    ]
    assert x.votes.tolist() == [1, 1, 1, 3, 0, 0]
    assert x.target.tolist() == [0.15, 0.15, 0.15, 0.30, 0, 0]
    assert x.order.tolist() == [-50, 100, 50, -50, 0, 0]
    assert x.pnl.tolist() == [600, -300, 150, -2400, 0, 0]
    assert y == dict(fees=25, cash=24975, final=98025, next_D=9)
    assert x.loc["D", "raw"] * 100000 * 0.2 == pytest.approx(9000)
    assert x.loc["D", "target"] * 100000 * 0.2 == 6000


def test_alternate_inputs_and_tie_break():
    x, _ = tutorial(0.2)
    assert 1 - x.target.sum() == pytest.approx(0.35)
    x.loc["B", "eps"] = 2
    assert ranks(x).nsmallest(2, "value_rank").index.tolist() == ["D", "E"]
    x["eps"] = x.close.copy()
    assert ranks(x.iloc[::-1]).nsmallest(2, "value_rank").index.tolist() == ["A", "B"]
    x.loc["A", "assets"] = 0
    with pytest.raises(ValueError):
        ranks(x)


def test_open_orders_and_mismatch():
    x, _ = tutorial()
    args = (100000, x.target, x.close, x.held)
    _, delta = delta_orders(*args, [0, 0, 0, -50, 0, 0])
    assert delta[3] == 0
    assert delta_orders(*args, [0, 0, 0, -30, 0, 0])[1][3] == -20
    for qty in (-51, 5, 1.3):
        with pytest.raises(ValueError):
            delta_orders(*args, [0, 0, 0, qty, 0, 0])
    expected = {"cash": 24975, **x.shares.to_dict()}
    assert reconcile(expected, dict(expected))
    assert not reconcile(expected, {**expected, "D": 149})
    assert not reconcile(expected, {**expected, "cash": 24975.01})
    assert not reconcile(expected, {"cash": 24975})


def test_price_gaps():
    # Initial plan spends exactly 90%. Opening prices jump 30%.
    plan = trade_plan(10000000, [0.15] * 6, [100] * 6, [0] * 6, [13000] * 6, 10000000, 10, 0.3)
    assert (plan["target"] <= plan["requested"]).all()
    assert plan["target"].sum() < 900
    assert 10 * plan["cash"] >= plan["open_nav"]
    assert (plan["target"] >= 0).all()


@needs_inputs
def test_source_dates_and_anti_lookahead():
    p, q = load()
    assert str(p.loc[p.symbol == "SW", "date"].min().date()) == "2024-07-08"
    ds = Dataset(p, q)
    i = ds.dates.get_loc("2025-11-28")
    baseline = ds.signals(i)
    p.loc[p.date > ds.dates[i], ["open", "close", "adj_close"]] = 9999.0
    q.loc[q.filed > ds.dates[i], ["gp", "eps"]] = 999999
    # A same-day filing does not pass the conservative date cutoff.
    for s in MAIN:
        q.loc[q[(q.filed > ds.dates[i]) & (q.symbol == s)].index[0], "filed"] = ds.dates[i]
    pd.testing.assert_frame_equal(baseline, Dataset(p, q).signals(i))
    assert baseline.loc["SW", "filed"] == "2025-11-07"
    assert baseline.loc["SW", "date1"] == "2025-10-31"
    assert baseline.loc["SW", "date12"] == "2024-11-29"
    with pytest.raises(ValueError, match="complete post-combination"):
        ds.schedule("2025-11", "2025-11")


@needs_inputs
def test_snapshot_integrity(tmp_path):
    (tmp_path / "sources.json").write_bytes((OUT / "sources.json").read_bytes())
    (tmp_path / "prices.csv").write_bytes(b"edited")
    (tmp_path / "quarters.csv").write_bytes((OUT / "quarters.csv").read_bytes())
    with pytest.raises(ValueError, match="checksum"):
        load(tmp_path)


@pytest.mark.parametrize("cohort", ["main", "long_run"])
@needs_inputs
def test_accounting(cohort, request):
    report, tables = request.getfixturevalue(cohort)
    start = "2016-01" if cohort == "long_run" else "2025-12"
    dates = pd.period_range(start, periods=120 if cohort == "long_run" else 12, freq="M").astype(
        str
    )
    assert tables["fund_monthly"].month.tolist() == list(dates)
    for book in ("fund", "benchmark"):
        m, j = tables[book + "_monthly"], tables[book + "_orders"]
        assert (j.fill > j.signal).all() and (j.end_qty >= 0).all()
        assert (j.pre_cost_weight <= 0.30000001).all()
        assert (m.post_cash >= 0.10 - 1e-10).all()
        assert (m.weight_cash >= 0.10 - 1e-10).all()
        assert np.allclose(m.start.iloc[1:].values, m.equity.iloc[:-1].values, rtol=0, atol=0.001)
        assert np.allclose(m.start + m.market + m.dividends - m.fees, m.equity, rtol=0, atol=0.001)
        assert np.allclose(
            m.start_cash - m.buys + m.sales + m.dividends - m.fees, m.cash, rtol=0, atol=0.001
        )
        assert np.allclose(j.groupby("month").pnl.sum().values, m.pnl, rtol=0, atol=0.001)
        assert np.allclose(
            j.groupby("month").end_value.sum().values + m.cash, m.equity, rtol=0, atol=0.001
        )
    a = tables["signals"]
    assert (a.filed < a.signal).all()
    assert a.groupby("month").votes.sum().eq(6).all()
    assert (a.groupby("month").target.sum() <= 0.9000001).all()
    stats = tables["performance"].set_index("portfolio")
    assert stats.loc["Double cost", "fees"] > stats.loc["Fund", "fees"]
    assert stats.loc["Equal double", "fees"] > stats.loc["Equal weight", "fees"]
    assert report["months"][-1]["equity"] == stats.loc["Fund", "equity"]


@needs_inputs
def test_smurfit_and_preview(main):
    d, t = main
    assert t["performance"].equity.iloc[:2].tolist() == [128105.97, 120737.99]
    assert t["fund_monthly"].fees.sum() == pytest.approx(497.38)
    assert not t["signals"].query("symbol=='SW'").votes.any()
    assert t["daily"].date.max() == "2026-11-30"
    assert t["december_preview"].fill.unique().tolist() == ["2026-12-01"]
    assert t["december_preview"].order.tolist() == [0, 0, 3, 0, 2, -5]
    assert "SW" in d["symbols"] and "PKG" not in d["symbols"]


@needs_inputs
def test_decade_phases_and_split(long_run):
    d, t = long_run
    assert "PKG" in d["symbols"] and "SW" not in d["symbols"]
    assert t["periods"].months.tolist() == [72, 72, 24, 24, 24, 24]
    assert t["performance"].equity.iloc[:2].tolist() == [417543.07, 452362.59]
    aug = t["fund_orders"].query("symbol=='AAPL' and month=='2020-08'").iloc[0]
    assert aug.end_qty == 4 * (aug.start_qty + aug.order)
    _, q = load()
    eps = q.query("symbol=='AAPL' and filed < '2020-08-31'").tail(4).eps.sum() / 4
    sept = t["signals"].query("symbol=='AAPL' and month=='2020-09'").iloc[0]
    assert eps == pytest.approx(sept.eps)


def test_notebook_standalone(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cells = json.loads((ROOT / "Hedge-Fund-Simulation.ipynb").read_text(encoding="utf-8"))["cells"]
    code = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code")
    ns = {}
    exec(code, ns)
    assert ns["final"] == 98025
    assert ns["comparison"][1]["Fees"] == 50
    exec(
        code.replace("stock_limit = 0.30", "stock_limit = 0.20").replace(
            "save_csv = False", "save_csv = True"
        ),
        ns,
    )
    assert ns["cash_weight"] == pytest.approx(0.35)
    assert len(list(tmp_path.glob("runs/*/*.csv"))) == 3


@needs_inputs
@needs_report
def test_bundled_results(main, long_run):
    data = json.loads((ROOT / "output/research.json").read_text())
    for name, pair in [("smurfit", main), ("decade", long_run)]:
        assert data[name]["stocks"] == pair[0]["stocks"]
        assert data[name]["months"] == pair[0]["months"]
    assert data["answer"] == tutorial()[1]
    from src.export import render_dashboard

    html = render_dashboard()
    assert "/*DATA*/" not in html and "FONTDATA" not in html and "<script src=" not in html
