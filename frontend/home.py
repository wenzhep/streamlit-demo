import streamlit as st

st.set_page_config(page_title="SSE Hub", page_icon="🚀", layout="centered")
st.title("🚀 SSE Architecture Hub")
st.markdown("---")
st.write("Select a technical design implementation approach below to begin testing:")

col1, col2 = st.columns(2)

with col1:
    st.subheader("📜 Manual String")
    st.write("Builds raw text streams by hand on the server without package helpers.")
    # Notice we pass the Page object directly to st.switch_page
    if st.button("Open Manual SSE Component", type="primary", use_container_width=True, key="btn_manual"):
        st.switch_page("1_manual_sse.py")

with col2:
    st.subheader("🎯 Event Objects")
    st.write("Leverages sse-starlette to manage structured event routing protocols.")
    if st.button("Open Event Object Component", type="primary", use_container_width=True, key="btn_starlette"):
        st.switch_page("2_starlette_sse.py")
