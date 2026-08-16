## 📐 Streamlit Architecture Component Diagram
````
  +-----------------------------------------------------------------------+
  |                        CLIENT SIDE (BROWSER)                          |
  |                                                                       |
  |  +--------------------+   State Delta   +--------------------------+  |
  |  |   React / HTML5    | <============== |    Streamlit Frontend    |  |
  |  |   User Interface   |  Re-render UI   |   App State Manager      |  |
  |  +--------------------+                 +--------------------------+  |
  +-----------|------------------------------------------▲----------------+

              |                                          |
              | User Input Event                         | UI Elements Map
              | (e.g., Widget Interaction)               | (Protobuf Payload)
              |                                          |
              v                                          |
  +-----------|------------------------------------------|----------------+

  |           |          NETWORK LAYER (WebSockets)      |                |
  |           |                                          |                |
  |           v  [WebSocket Request]                     | [WS Response]  |
  |      ======================================================           |
  |                             ws://localhost:8501                       |
  +------------------------------------|----------------------------------+
                                       |
                                       v
  +-----------------------------------------------------------------------+

  |                        SERVER SIDE (PYTHON RUNTIME)                   |
  |                                                                       |
  |      +---------------------------------------------------------+      |
  |      |                   Streamlit Web Server                  |      |
  |      |               (Tornado Asynchronous Engine)             |      |
  |      +---------------------------|-----------------------------+      |
  |                                  |                                    |
  |                                  | Triggers Script Re-run             |
  |                                  v                                    |
  |      +---------------------------------------------------------+      |
  |      |                     ScriptRunner                        |      |
  |      |  (Executes your code sequentially from top to bottom)   |      |
  |      +---------------------------|-----------------------------+      |
  |                                  |                                    |
  |               +------------------+------------------+                 |
  |               |                                     |                 |
  |               v                                     v                 |
  |  +--------------------------+          +---------------------------+  |
  |  |    st.session_state      |          |    Component Registry     |  |
  |  |  (Persistent Key-Value)  |          | (st.write, st.chat_input) |  |
  |  +--------------------------+          +---------------------------+  |
  |               |                                     |                 |
  |               +------------------+------------------+                 |
  |                                  |                                    |
  |                                  v                                    |
  |      +---------------------------------------------------------+      |
  |      |                Render Pipeline / Forwarder              |      |
  |      |   (Serializes UI schema changes into Protobuf packets)  |      |
  |      +---------------------------------------------------------+      |
  +-----------------------------------------------------------------------+
````
------------------------------
## 🧩 Detailed Breakdowns of Core Architecture Components## 1. Client Side (The Browser Layout Container)

* React/HTML5 User Interface: Streamlit’s client application layout is built natively with React and styled via Base Web elements. It operates completely statelessly; it has no business logic regarding data calculations or AI prompt modifications. [4, 5] 
* Streamlit Frontend State Manager: Listens directly to incoming data streams from the server over WebSockets. It interprets specialized schema representations and repaints specific individual blocks on your active display page dynamically.

## 2. Network Transmission Channel

* Persistent WebSockets Connection: Unlike standard REST APIs that send isolated HTTP requests and close, Streamlit maintains a single, open WebSocket pipe (ws://...). This continuous connection allows for instantaneous, non-blocking bidirectional tracking of layout state mutations and event notifications.

## 3. Server Side (The Python State Machine Host)

* Tornado Web Server Engine: Streamlit runs on Tornado, an asynchronous web framework capable of handling thousands of open WebSocket tracking streams concurrently with minimal resource overhead. [7] 
* ScriptRunner: This is the heart of Streamlit’s unique execution loop. Every single time a user clicks a button, alters a slider, or submits an AI question chat text box, the ScriptRunner completely re-executes your Python script file sequentially from the very first line down to the last line.
* st.session_state Cache Memory: Because your code runs from scratch on every user action, standard Python variables get reset. st.session_state acts as a server-side storage unit linked to that specific user session tab, keeping conversation logs safe while the layout code loops repeatedly.
* Component Registry: Converts standard structural functions (like st.write_stream()) into abstract UI schemas.
* Render Pipeline (Protobuf Protocol Serialization): To maximize network throughput and keep typing effects lightning-fast, layout updates are compressed using Google Protocol Buffers (Protobuf) into tiny data packets before being pushed over the WebSocket to the browser.

------------------------------
## 🔄 The Runtime Interactivity Lifecycle Execution Flow
To see how these modular components connect in practice, look at what happens when your user types "HI" into your application:

   1. Trigger Phase: The user presses Enter on the browser text box. The browser captures the event and flashes a JSON payload payload along the open WebSocket channel.
   2. Acceptance Phase: The server-side Tornado Server catches the incoming socket signal and routes the updated text payload to your specific thread.
   3. Execution Phase: The ScriptRunner boots up. It resets the app workspace layout and runs your entire file from top-to-bottom.
   4. State Lookup: When execution hits prompt := st.chat_input(), Streamlit pulls your variable data directly out of the incoming network request buffer so your script knows the user input is "HI".
   5. Downstream Call & Stream Generation: Your script calls your underlying synchronous text iterator method (run_event_stream_httpx_bytes). It loops, extracting chunks from your FastAPI back-end layer.
   6. Token Pipelining & UI Rendering: For every single word chunk yielded into st.write_stream():
   * The Component Registry constructs a small text delta layout modification.
      * The Render Pipeline wraps that element schema update into a dense binary Protobuf packet.
      * Tornado instantly flushes that packet out to the browser over the WebSocket.
      * The Streamlit Frontend State Manager unpackages the payload and live-appends the newest letters right next to your flashing typewriter cursor ▌ immediately, without waiting for your underlying script file execution to complete.
   