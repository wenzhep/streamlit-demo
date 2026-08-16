import sys
import os
import streamlit as st
import requests
import json

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from config import API_URL_MANUAL, APP_TITLE

st.title(f"📜 {APP_TITLE} (Manual SSE)")

BACKEND_URL = API_URL_MANUAL

if "manual_msgs" not in st.session_state:
    st.session_state.manual_msgs = []

for m in st.session_state.manual_msgs:
    with st.chat_message(m["role"]):
        st.write(m["content"])

if prompt := st.chat_input("Ask via Manual SSE...", key="chat_input_manual"):
    st.session_state.manual_msgs.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        ph = st.empty()
        full_text = ""
        current_event = ""
        
        try:
            with requests.post(BACKEND_URL, json={"prompt": prompt}, stream=True) as res:
                for line in res.iter_lines():
                    if line:
                        dec = line.decode('utf-8')
                        if dec.startswith("event: "):
                            current_event = dec.replace("event: ", "").strip()
                        elif dec.startswith("data: "):
                            raw_data = dec.replace("data: ", "").strip()
                            parsed = json.loads(raw_data)
                            
                            if current_event == "token":
                                full_text += parsed.get("token", "")
                                ph.markdown(full_text + "▌")
                            elif current_event == "close":
                                break
            ph.markdown(full_text)
        except Exception as e:
            st.error(f"Error: {e}")
            full_text = "Stream broken."
            
    st.session_state.manual_msgs.append({"role": "assistant", "content": full_text})
