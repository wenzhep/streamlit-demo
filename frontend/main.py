import streamlit as st

# 1. Define the pages pointing directly to the flat files in this folder
home_page = st.Page("home.py", title="Home Hub", icon="🚀", default=True)
manual_page = st.Page("1_manual_sse.py", title="Manual String SSE", icon="📜")
starlette_page = st.Page("2_starlette_sse.py", title="Event Object SSE", icon="🎯")

# 2. Initialize navigation (this automatically builds the internal routing)
pg = st.navigation([home_page, manual_page, starlette_page], position="sidebar")
pg.run()