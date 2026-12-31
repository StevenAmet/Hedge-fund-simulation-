"""Bundle the saved experiment, chart code and font into one self-contained local HTML file."""

import json
from base64 import b64encode
from pathlib import Path

from .engine import RETAIL_CAPITAL
from .example import lesson_data
from .inputs import ROOT


def read_studies(dest: Path = ROOT / "output") -> dict:
    """Only offer the optional report when both saved studies have usable holding months."""
    try:
        payload = json.loads((dest / "research.json").read_text(encoding="utf-8"))
        for key in ("smurfit", "decade"):
            study = payload[key]
            months = study["months"]
            if not months or not all(row["month"] for row in months):
                return {}
            if (
                len(study["stocks"]) != 6 * len(months)
                or not study["daily"]
                or not study["summary"]
            ):
                return {}
        return payload
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def render_dashboard(
    dest: Path = ROOT / "output", *, historical=False, capital=RETAIL_CAPITAL
) -> str:
    """Always provide the six-stock exercise, even in a fresh clone."""
    payload = read_studies(dest) or {"names": {}}
    payload["initialStudy"] = "smurfit" if historical and "smurfit" in payload else "demo"
    payload.update(lesson_data(capital))
    data = json.dumps(payload, allow_nan=False, separators=(",", ":"), default=float)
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
        + '\nrender(); $("report").hidden = false; $("startup").hidden = true;'
        + ' if ($("chart")) draw(); markTables();'
    )
    html = page.replace("/*STYLE*/", css).replace("/*JS*/", js).replace("/*DATA*/", data)
    html += (
        "\n<!-- Inter font licence\n" + read("assets/Inter-OFL.txt").replace("--", "- -") + "\n-->"
    )
    return html


def export(dest: Path = ROOT / "output", *, capital=RETAIL_CAPITAL):
    dest.mkdir(parents=True, exist_ok=True)
    html = render_dashboard(dest, capital=capital)
    path = dest / "Hedge-Fund-Simulation.html"
    path.write_text(html, encoding="utf-8")
    return path


if __name__ == "__main__":
    print(export())
