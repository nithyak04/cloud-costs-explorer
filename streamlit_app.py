"""Cloud Cost Explorer — main entry point."""

import streamlit as st

st.set_page_config(page_title="Cloud Cost Explorer", page_icon="☁️", layout="wide")

pages = {
    "Overview": [
        st.Page("pages/1_overview.py", title="Spend Overview", icon=":material/bar_chart:"),
    ],
    "By Resource": [
        st.Page("pages/2_compute.py", title="Compute", icon=":material/memory:"),
        st.Page("pages/3_storage.py", title="Storage", icon=":material/database:"),
        st.Page("pages/4_network.py", title="Network", icon=":material/lan:"),
    ],
    "Planning": [
        st.Page("pages/5_forecast.py", title="Forecast & Opportunities", icon=":material/trending_up:"),
    ],
}

nav = st.navigation(pages)
nav.run()
