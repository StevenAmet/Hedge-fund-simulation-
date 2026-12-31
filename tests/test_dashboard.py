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
    assert len(app.get("iframe")) == 1
    assert len(app.get("download_button")) == 1
