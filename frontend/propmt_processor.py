import httpx  
import json

def run_event_stream_httpx_bytes(prompt_text, url, st):
    try:
        with httpx.Client(timeout=httpx.Timeout(None)) as client:
            
            with client.stream("POST", url, json={"prompt": prompt_text}) as response:
                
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
