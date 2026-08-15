import sys
import os
import streamlit as st
import httpx  
import json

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

def run_event_stream_httpx_bytes(prompt_text):
    try:
        with httpx.Client(timeout=httpx.Timeout(None)) as client:
            
            with client.stream("POST", BACKEND_URL, json={"prompt": prompt_text}) as response:
                
                buffer = ""
                for chunk in response.iter_bytes():
                    if not chunk:
                        continue
                    
                    buffer += chunk.decode('utf-8', errors='ignore')
                    
                    while "\n" in buffer:
                        line_str, buffer = buffer.split("\n", 1)
                        line_str = line_str.rstrip('\r\n')
                        
                        if line_str.startswith("event:"):
                            st.session_state["current_httpx_event"] = line_str.replace("event:", "").strip()
                            
                        elif line_str.startswith("data:"):
                            data_str = line_str[5:] 
                            
                            active_event = st.session_state.get("current_httpx_event", "token")
                            
                            if active_event == "close":
                                return 
                                
                            try:
                                data_json = json.loads(data_str)
                                if isinstance(data_json, dict):
                                    word = (
                                        data_json.get("token") or 
                                        data_json.get("data") or 
                                        data_json.get("text")
                                    )
                                    if word is not None:
                                        yield str(word)
                            except json.JSONDecodeError:
                                yield data_str
                                
    except Exception as e:
        yield f"\n❌ HTTPX Exception: {str(e)}"

if prompt := st.chat_input("Question...", key="chat_input_httpx_bytes_final"):
    st.session_state.event_msgs.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        full_text = st.write_stream(run_event_stream_httpx_bytes(prompt))
        
    st.session_state.event_msgs.append({"role": "assistant", "content": full_text})
