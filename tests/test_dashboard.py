"""Checks that never require credentials or network access."""

import json

from streamlit.testing.v1 import AppTest

from src.export import export, render_dashboard
from src.inputs import ROOT


def test_dashboard_from_fresh_checkout(tmp_path):
    html = render_dashboard(tmp_path)
    raw = html.split('<script id="data" type="application/json">')[1].split("</script>")[0]
    demo = json.loads(raw)
    assert len(demo["lesson"]) == 6 and "decade" not in demo
    assert demo["capital"] == 10000
    assert demo["cashAnswer"]["final"] == 9797.50
    assert demo["answer"]["final"] == 9802.50
    assert demo["answer"]["cash"] == 2497.50
    assert "FONTDATA" not in html and "/*DATA*/" not in html and "<script src=" not in html
    assert export(tmp_path / "local").read_text(encoding="utf-8") == html


def test_streamlit_entry_point(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=20)
    assert not app.exception
    assert not app.get("iframe")
    assert len(app.get("download_button")) == 1
    assert [s.label for s in app.selectbox] == ["Step"]
    assert len(app.selectbox[0].options) == 8
    assert len(app.number_input) == 6
    assert sorted(x.value for x in app.number_input) == [0, 0, 10, 20, 20, 20]
    assert all(x.proto.help for x in app.number_input)


def step(app, number):
    app.selectbox(key="step").select_index(number - 1).run()
    assert not app.exception


def test_native_entry_and_navigation():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=20)
    app.number_input[0].set_value(15).run()
    assert any("$2,500.00" in h.proto.body for h in app.get("html"))
    app.button_group[0].set_value("All cash").run()
    assert not app.number_input
    step(app, 8)
    assert app.metric[1].value == "$9,797.50"
    app.button_group[0].set_value("Existing shares").run()
    step(app, 7)
    assert app.metric[0].value == "$2,498.00"
    step(app, 1)
    assert app.number_input[0].value == 15
    app.number_input[0].set_value(50).run()
    assert "exceed" in app.error[0].value
    app.button[-1].click().run()
    assert not app.error and app.number_input[0].value == 20
    app.button[0].click().run()
    assert "Momentum" in app.selectbox[0].value
    step(app, 3)
    app.number_input[0].set_value(2.0).run()
    assert app.metric[0].value == "4.00%"
    step(app, 4)
    assert app.metric[0].value == "60.00%"
    step(app, 5)
    app.slider[0].set_value(20).run()
    assert app.metric[0].value == "$3,500.00"
    step(app, 3)
    assert app.metric[0].value == "4.00%"
    app.button[-1].click().run()
    step(app, 6)
    assert [m.value for m in app.metric] == ["$9,802.50", "$9,925.98", "-$123.48"]
    step(app, 7)
    assert app.metric[0].value == "$2,497.50"
    next(n for n in app.number_input if n.label == "Pending D").set_value(-5).run()
    assert "Covered" in app.success[0].value
    step(app, 8)
    app.number_input[-1].set_value(0.0).run()
    assert "Pause" in app.warning[0].value


def test_incomplete_report_keeps_the_retail_form(tmp_path):
    for content in ('{"smurfit":{"months":[]}}', '{"incomplete":', "null"):
        (tmp_path / "research.json").write_text(content)
        html = render_dashboard(tmp_path, historical=True)
        assert '"initialStudy":"demo"' in html
        assert 'id="monthwrap" hidden' in html
        assert 'id="month" disabled' in html


def test_worker_with_pre_retail_imports():
    """A running worker can have the earlier modules in memory at deploy time."""
    import subprocess
    import sys

    # Isolate the simulated older module cache from the other tests.
    subprocess.run(
        [
            sys.executable,
            "-c",
            """
from streamlit.testing.v1 import AppTest
from src import engine, example, export
del engine.RETAIL_CAPITAL, example.simulate_month, export.read_studies
app = AppTest.from_file("app.py").run(timeout=20)
assert not app.exception and len(app.number_input) == 6
assert engine.RETAIL_CAPITAL == 10000 and callable(export.read_studies)
assert example.tutorial()[1]["final"] == 9802.50
""",
        ],
        cwd=ROOT,
        check=True,
    )


def test_custom_balance_tracks_edits_and_recalculates_all_steps():
    app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=20)

    def set_amount(raw):
        app.text_input(key="starting_balance").set_value(raw).run()
        assert not app.exception

    set_amount("$12,345.67")
    assert app.number_input[0].value == 24
    assert any("$2,745.67" in e.proto.body for e in app.get("html"))
    app.number_input[0].set_value(15).run()
    step(app, 3)
    app.number_input[0].set_value(2.0).run()
    step(app, 5)
    app.slider[0].set_value(20).run()
    set_amount("5k")
    assert app.metric[0].value == "$1,750.00"
    step(app, 3)
    assert app.metric[0].value == "4.00%"
    step(app, 1)
    assert app.number_input[0].value == 10
    app.button[-1].click().run()
    assert app.text_input[0].value == "5k"
    for i in range(2, 9):
        step(app, i)
    assert [m.value for m in app.metric] == ["-$93.35", "$4,906.65", "$1,448.65"]
    set_amount("0")
    assert app.error and not app.metric
    set_amount("0.01")
    assert app.metric[1].value == "$0.01"
    assert app.success
    set_amount("25000")
    assert app.metric[1].value == "$24,511.65"
    app.button_group[0].set_value("All cash").run()
    step(app, 1)
    assert any(
        "$25,000.00" in h.proto.body and "Cash left" in h.proto.body for h in app.get("html")
    )


def test_download_includes_selected_balance(tmp_path):
    html = render_dashboard(tmp_path, capital=5000.50)
    raw = json.loads(
        html.split('<script id="data" type="application/json">')[1].split("</script>")[0]
    )
    assert raw["capital"] == 5000.50
    assert raw["answer"]["final"] == 4907.15
    assert raw["cashAnswer"]["final"] == 4904.95
