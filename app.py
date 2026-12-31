"""Public controls run directly in Streamlit, independently of the offline report."""

import streamlit as st

from src.dashboard import walkthrough
from src.export import read_studies, render_dashboard
from src.inputs import ROOT

st.set_page_config(
    page_title="Hedge Fund Simulation · Retail investor",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.html(ROOT / "report" / "streamlit.css")
if read_studies() and st.toggle("Explore historical studies"):
    st.iframe(render_dashboard(historical=True), height="content", alt="Historical studies")
else:
    walkthrough()
st.download_button(
    "Download the offline example",
    data=render_dashboard,
    mime="text/html",
    file_name="Hedge-Fund-Simulation.html",
    help="Opens the original interactive exercise with its default inputs. Export your edited results from Orders or Review.",
    on_click="ignore",
)
st.caption(
    "Research by Steven Amet · Personal paper account · No orders sent · No investment advice"
)
