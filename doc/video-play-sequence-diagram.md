
## Sequence Diagram ： Play video in the external media streaming server
````
[ User Browser (Client) ]       [ Streamlit Server ]       [ External Media Server ]
           │                              │                            │
           │ ─── 1. Requests Page ──────> │                            │
           │                              │ ── Execute Python Script   │
           │ <── 2. Sends Text URL ────── │    (st.video("https://"))  │
           │                                                           │
           │ ─── 3. Requests Video Chunks (HTTP GET Range) ──────────> │
           │ <── 4. Streams Raw Bytes Natively ─────────────────────── │
           ▼                                                           ▼
 (Plays instantly in browser)                             (Bypasses Streamlit)

````
## Sequence Diagram ： Play video of the local media file
````
[ User Browser (Client) ]       [ Streamlit Server ]       [ Server Local Storage ]
           │                              │                           │
           │ ─── 1. Requests Page ──────> │                           │
           │                              │ ── 2. Finds Local File ─> │
           │ <── 3. Sends Internal URL ── │ <─── (e.g., my_video.mp4) │
           │      (e.g., localhost:8501)  │                           │
           │                              │                           │
           │ ─── 4. Requests Video Chunks (HTTP GET Range) ─────────> │
           │                              │ ── 5. Reads Bytes ──────> │
           │ <── 6. Streams Video Bytes ─ │ <── Raw binary packets ── │
           ▼                              ▼                           ▼
 (Plays in browser)             (Acts as Media Server)        (Disk/RAM Bound)

````