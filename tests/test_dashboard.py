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
