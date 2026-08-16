import sys
import os
import streamlit as st

from propmt_processor import run_event_stream_httpx_bytes

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from config import STARLETTE_SSE_URL, APP_TITLE

st.title(f"🤖 {APP_TITLE} (Starlette SSE)")
BACKEND_URL = STARLETTE_SSE_URL

if "event_msgs" not in st.session_state:
    st.session_state.event_msgs = []

for m in st.session_state.event_msgs:
    with st.chat_message(m["role"]):
        st.write(m["content"])

if prompt := st.chat_input("Question...", key="chat_input_httpx_bytes_final"):
    st.session_state.event_msgs.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        full_text = st.write_stream(run_event_stream_httpx_bytes(prompt, BACKEND_URL, st))
        
    st.session_state.event_msgs.append({"role": "assistant", "content": full_text})
