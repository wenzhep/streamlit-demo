import sys
import os
import asyncio  
import httpx
from httpx_sse import aconnect_sse
import streamlit as st
import requests
import json

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from config import STARLETTE_SSE_URL, APP_TITLE

st.title(f"📜 {APP_TITLE} (Starlette SSE)")

# Reuses the shared configuration variable
BACKEND_URL = STARLETTE_SSE_URL

if "event_msgs" not in st.session_state:
    st.session_state.event_msgs = []

for m in st.session_state.event_msgs:
    with st.chat_message(m["role"]):
        st.write(m["content"])

async def run_event_stream(prompt, ph):
    full_text = ""
    async with httpx.AsyncClient() as client:
        async with aconnect_sse(client, "POST", BACKEND_URL, json={"prompt": prompt}) as es:
            async for event in es.aiter_sse():
                if event.event == "token":
                    data = json.loads(event.data)
                    full_text += data.get("token", "")
                    ph.markdown(full_text + "▌")
                elif event.event == "close":
                    break
    ph.markdown(full_text)
    return full_text

if prompt := st.chat_input("Ask via Event Objects...", key="chat_input_starlette"):
    st.session_state.event_msgs.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        ph = st.empty()
        full_text = asyncio.run(run_event_stream(prompt, ph))
        
    st.session_state.event_msgs.append({"role": "assistant", "content": full_text})
