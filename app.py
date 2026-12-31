"""Public controls run directly in Streamlit, independently of the offline report."""

from functools import partial
from importlib import reload
from inspect import signature

import streamlit as st

from src.inputs import ROOT


def load_retail():
    # A running Cloud worker can retain modules across a Git update. Refresh
    # incompatible interfaces in dependency order before rendering the form.
    from src import engine

    if not hasattr(engine, "RETAIL_CAPITAL") or not hasattr(engine, "reserve_batch"):
        reload(engine)
    from src import example

    if not hasattr(example, "balance_cents") or not hasattr(example, "simulate_month"):
        reload(example)
    from src import cards, export

    if not hasattr(cards, "label_usd"):
        reload(cards)
    if (
        not hasattr(export, "read_studies")
        or "capital" not in signature(export.render_dashboard).parameters
    ):
        reload(export)
    from src import dashboard

    if not hasattr(dashboard, "balance_control"):
        reload(dashboard)
    return dashboard.walkthrough, export


st.set_page_config(
    page_title="Hedge Fund Simulation · Retail investor",
    layout="wide",
    initial_sidebar_state="collapsed",
)

walkthrough, report = load_retail()
st.html(ROOT / "report" / "streamlit.css")
if report.read_studies() and st.toggle("Explore historical studies"):
    st.caption(
        "Historical studies use their own saved balances. Switch this off to edit the retail account."
    )
    st.iframe(report.render_dashboard(historical=True), height="content", alt="Historical studies")
    download = report.render_dashboard
else:
    capital = walkthrough()
    download = partial(report.render_dashboard, capital=capital) if capital else None
if download:
    st.download_button(
        "Download the offline example",
        data=download,
        mime="text/html",
        file_name="Hedge-Fund-Simulation.html",
        help="Uses your starting balance with sample holdings and scores. Export your edited results from Orders or Review.",
        on_click="ignore",
    )
st.caption(
    "Research by Steven Amet · Personal paper account · No orders sent · No investment advice"
)
