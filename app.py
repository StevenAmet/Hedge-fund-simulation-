"""Streamlit entry point. The eight-step demonstration has no external data dependencies."""

import streamlit as st

from src.export import render_dashboard

st.set_page_config(
    page_title="Hedge Fund Simulation · Retail investor", layout="wide", initial_sidebar_state="collapsed"
)

# Only the versioned local template and our own generated data are embedded.
html = render_dashboard()
st.iframe(html, height="content", alt="A $10,000 retail investor simulation in eight steps")
st.download_button(
    "Download the offline dashboard",
    data=html.encode("utf-8"),
    file_name="Hedge-Fund-Simulation.html",
    mime="text/html",
    on_click="ignore",
)
