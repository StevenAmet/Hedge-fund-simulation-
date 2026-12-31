"""Public controls run directly in Streamlit, independently of the offline report."""

from importlib import reload

import streamlit as st

from src.inputs import ROOT


def load_retail():
    # A running Cloud worker can retain pre-retail modules across a Git update.
    # Refresh only incompatible modules, in dependency order, before loading the UI.
    from src import engine

    if not hasattr(engine, "RETAIL_CAPITAL"):
        reload(engine)
    from src import example

    if not hasattr(example, "simulate_month"):
        reload(example)
    from src import export

    if not hasattr(export, "read_studies"):
        reload(export)
    from src.dashboard import walkthrough

    return walkthrough, export


st.set_page_config(
    page_title="Hedge Fund Simulation · Retail investor",
    layout="wide",
    initial_sidebar_state="collapsed",
)

walkthrough, report = load_retail()
st.html(ROOT / "report" / "streamlit.css")
if report.read_studies() and st.toggle("Explore historical studies"):
    st.iframe(report.render_dashboard(historical=True), height="content", alt="Historical studies")
else:
    walkthrough()
st.download_button(
    "Download the offline example",
    data=report.render_dashboard,
    mime="text/html",
    file_name="Hedge-Fund-Simulation.html",
    help="Opens the original interactive exercise with its default inputs. Export your edited results from Orders or Review.",
    on_click="ignore",
)
st.caption(
    "Research by Steven Amet · Personal paper account · No orders sent · No investment advice"
)
