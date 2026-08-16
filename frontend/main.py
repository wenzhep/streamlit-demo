import streamlit as st

home_page = st.Page("home.py", title="Home Hub", icon="🚀", default=True)
manual_page = st.Page("manual_sse.py", title="Manual String SSE", icon="📜")
starlette_page = st.Page("starlette_sse.py", title="Event Object SSE", icon="🎯")
call_sequence_page = st.Page("api_call_sequence.py", title="API Call Sequence", icon="🎯")
sse_component_v2_page = st.Page("sse_component_v2.py", title="SSE from browser to Ollama", icon="🎯")

pg = st.navigation([home_page, manual_page, starlette_page, call_sequence_page, sse_component_v2_page], position="sidebar")
pg.run()