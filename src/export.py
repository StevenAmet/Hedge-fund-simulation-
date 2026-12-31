"""Bundle the saved experiment, chart code and font into one self-contained local HTML file."""

import json
from base64 import b64encode
from pathlib import Path

from .example import tutorial
from .inputs import ROOT


def render_dashboard(dest: Path = ROOT / "output") -> str:
    """Always provide the six-stock exercise, even in a fresh clone."""
    results = dest / "research.json"
    if results.exists():
        data = results.read_text(encoding="utf-8")
    else:
        ledger, totals = tutorial()
        rows = ledger.rename_axis("symbol").reset_index().to_json(orient="records")
        data = json.dumps(
            {"names": {}, "lesson": json.loads(rows), "answer": totals},
            allow_nan=False,
            default=float,
        )
    data = data.replace("</", "<\\/")

    repo = ROOT / "report"

    def read(name):
        return (repo / name).read_text(encoding="utf-8")

    page = read("template.html")
    font = b64encode((repo / "assets/inter.woff2").read_bytes()).decode("ascii")
    css = read("style.css").replace("FONTDATA", font)
    js = (
        read("common.js")
        + "\n"
        + read("views.js")
        + "\n"
        + read("app.js")
        + "\n"
        + read("lesson.js")
        + "\n"
        + read("help.js")
        + "\nrender();"
    )
    html = page.replace("/*STYLE*/", css).replace("/*JS*/", js).replace("/*DATA*/", data)
    html += (
        "\n<!-- Inter font licence\n" + read("assets/Inter-OFL.txt").replace("--", "- -") + "\n-->"
    )
    return html


def export(dest: Path = ROOT / "output"):
    dest.mkdir(parents=True, exist_ok=True)
    html = render_dashboard(dest)
    path = dest / "Hedge-Fund-Simulation.html"
    path.write_text(html, encoding="utf-8")
    return path


if __name__ == "__main__":
    print(export())
