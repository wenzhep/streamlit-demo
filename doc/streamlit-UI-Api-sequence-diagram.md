It highlights the unique aspect of Streamlit: the browser never calls the REST API directly. Instead, the browser talks to the Streamlit Server via WebSockets, which then triggers the Python ScriptRunner to execute your code and make the synchronous or asynchronous HTTP call to your API. 
## 🔄 Streamlit REST API Call Sequence Diagram
````
+-----------------------+              +------------------------+              +-------------------------+              +---------------------+
|        BROWSER        |              |    STREAMLIT SERVER    |              |     SCRIPTRUNNER        |              |   FASTAPI/OLLAMA    |
|   (React Frontend)    |              |     (Tornado Engine)   |              |  (Your Script execution)|              |   (REST/SSE API)    |
+-----------+-----------+              +-----------+------------+              +-----------+-------------+              +----------+----------+
            |                                      |                                       |                                    |
            | 1. User inputs text & hits Enter     |                                       |                                    |
            |------------------------------------->|                                       |                                    |
            |                                      |                                       |                                    |
            |                                      | 2. Starts new thread /                |                                    |
            |                                      |    re-runs script from top            |                                    |
            |                                      |-------------------------------------->|                                    |
            |                                      |                                       |                                    |
            |                                      |                                       | 3. Code reaches network line:      |
            |                                      |                                       |    requests.post(url, stream=True) |
            |                                      |                                       |----------------------------------->|
            |                                      |                                       |                                    |
            |                                      |                                       |<-----------------------------------|
            |                                      |                                       |4. HTTP 200 OK Connection established
            |                                      |                                       |                                    |
            |                                      |                                       |================= LOOP =============|
            |                                      |                                       |                                    |
            |                                      |                                       | 5. Streamed Line / Bytes packet    |
            |                                      |                                       | <----------------------------------|
            |                                      |                                       |                                    |
            |                                      |                                       | 6. Extracts & yields token         |
            |                                      |                                       |    to st.write_stream()            |
            |                                      |                                       |----+                               |
            |                                      |                                       |    |                               |
            |                                      |                                       |<---+                               |
            |                                      |                                       |                                    |
            |                                      | 7. Push UI Schema update              |                                    |
            |                                      |    (Protobuf Delta chunk)             |                                    |
            |                                      |<--------------------------------------|                                    |
            |                                      |                                       |                                    |
            | 8. Forward Protobuf payload          |                                       |                                    |
            |    over active socket                |                                       |                                    |
            | <------------------------------------|                                       |                                    |
            |                                      |                                       |                                    |
            | 9. React UI appends token            |                                       |                                    |
            |    & redraws cursor (▌)              |                                       |                                    |
            |----+                                 |                                       |                                    |
            |    |                                 |                                       |                                    |
            |<---+                                 |                                       |                                    |
            |                                      |                                       |====================================|
            |                                      |                                       |                                    |
            |                                      |                                       | 10. End of API stream (EOF / Close)|
            |                                      |                                       | <----------------------------------|
            |                                      |                                       |                                    |
            |                                      | 11. Script finish execution           |                                    |
            |                                      |     & saves full_text to state        |                                    |
            |                                      |<--------------------------------------|                                    |
            |                                      |                                       |                                    |
            v                                      v                                       v                                    v
````
------------------------------
## 📋 Detailed Step-by-Step Breakdown

   1. User Action: The user types a prompt into st.chat_input and presses Enter. The browser sends a metadata packet representing this widget state change over the pre-existing WebSocket connection (ws://localhost:8501).
   2. Triggering Re-run: The Tornado web server receives the WebSocket message, updates its internal representation of the widget state, and assigns a ScriptRunner thread to re-run your entire script file from top to bottom.
   3. The Outbound HTTP Call: As the script executes line-by-line, it hits your python method (requests.post or httpx.stream). The ScriptRunner execution engine initiates a standard, outbound synchronous HTTP/REST connection over TCP to your FastAPI backend port (http://127.0.0.1:8000).
   4. Handshake: The FastAPI backend authenticates the parameters, fires up your safe_stream_wrapper, activates Ollama, and responds with an HTTP 200 OK header containing Content-Type: text/event-stream.
   5. The Stream Loop: The FastAPI/Ollama backend begins emitting text frames line-by-line.
   6. Token Yielding: Your for line in response.iter_lines() loop intercepts a raw byte row, decodes it, unpackages the custom JSON text payload, and yields the token directly into Streamlit's native st.write_stream() component runner.
   7. UI Component Update: The moment st.write_stream catches a token, it immediately transforms that text block into a Protobuf delta layout update format. It sends this UI layout delta chunk to the local Tornado web server wrapper layer.
   8. WebSocket Push: The Tornado server instantly flushes the binary Protobuf frame down the WebSocket pipeline directly to the browser. It does this in real time, without waiting for the rest of your script to finish executing.
   9. UI Painting: The browser receives the Protobuf token element change, converts it instantly into React layout modifications, and appends the character directly next to your flashing typing cursor (▌).
   10. Stream Lifecycle Closure: Once the underlying LLM is done, the FastAPI backend sends your "event": "close" frame and tears down the REST connection.
   11. Final State Save: Your generator loop exits. st.write_stream compiles all the tokens it collected into a single string (full_text), which your code appends to st.session_state.event_msgs. The ScriptRunner finishes executing completely, and the execution thread goes to sleep, waiting for the next user event.
