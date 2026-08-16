import sys
import os
import streamlit as st

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from config import STARLETTE_SSE_URL

st.set_page_config(layout="wide")
st.title("Streamlit V2 Component: Direct Browser SSE Stream")

# 1. Define the inline CSS layout rules
CSS_STYLES = """
#stream-output {
    font-family: ui-sans-serif, system-ui, sans-serif;
    white-space: pre-wrap;
    word-wrap: break-word;
    border-left: 3px solid #FF4B4B;
    padding-left: 12px;
    margin-top: 10px;
    color: var(--st-text-color); /* Automatically inherits Streamlit light/dark theme colors */
}
"""

# 2. Define the V2 JavaScript execution logic
# V2 uses an exported default function that receives the component argument context
JS_LOGIC = """
export default function(component) {
    const { data, parentElement } = component;
    if (!data) return;
    
    const { backend_url, prompt } = data;
    if (!backend_url || !prompt) return;

    let outputDiv = parentElement.querySelector('#stream-output');
    if (!outputDiv) {
        outputDiv = document.createElement('div');
        outputDiv.id = 'stream-output';
        parentElement.appendChild(outputDiv);
    }

    if (window.lastProcessedPrompt === prompt) return;
    window.lastProcessedPrompt = prompt;

    outputDiv.innerText = "Connecting via direct browser HTTP POST stream...";

    // Async wrapper loop to read chunks from the POST stream reader
    async function startPostStream() {
        try {
            const response = await fetch(backend_url, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    // You can add Authorization headers here if needed
                },
                body: JSON.stringify({ prompt: prompt })
            });

            if (!response.ok) {
                throw new Error(`HTTP network error! status: ${response.status}`);
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder("utf-8");
            
            if (outputDiv.innerText.startsWith("Connecting")) {
                outputDiv.innerText = "";
            }

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;
                
                // Decode binary chunk buffer stream into pure text
                const textChunk = decoder.decode(value, { stream: true });
                
                // Append text chunk directly to browser view
                outputDiv.innerText += textChunk;
            }
        } catch (err) {
            console.error("Direct browser POST stream error:", err);
            outputDiv.innerText = `\n[Stream Error: ${err.message}]`;
        }
    }

    startPostStream();
}
"""

# 3. Register the component globally using the modern V2 registration function
sse_browser_stream_v2 = st.components.v2.component(
    "sse_browser_stream_v2", css=CSS_STYLES, js=JS_LOGIC
)

# --- Interactive Streamlit Execution Block ---
BACKEND_URL = STARLETTE_SSE_URL  # Ensure this matches your backend route
prompt = st.text_input("Enter Prompt for LLM Backend:")

if prompt:
    st.subheader("Live Response Stream (Bypassing Python Server Entirely):")

    # 4. Mount the component instance to the UI layer
    sse_browser_stream_v2(data={"backend_url": BACKEND_URL, "prompt": prompt})
