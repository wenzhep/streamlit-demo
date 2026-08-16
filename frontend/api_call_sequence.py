from pathlib import Path
import streamlit as st

st.set_page_config(
    layout="wide",  # This extends the area to the full screen width
)

@st.cache_data
def read_markdown_file(markdown_file):
    """Reads a local markdown file and returns its text content."""
    return Path(markdown_file).read_text(encoding="utf-8")


# 1. Read the markdown file
# Ensure 'document.md' is in the same directory or provide an absolute path
markdown_content = read_markdown_file("doc/streamlit-UI-Api-sequence-diagram.md")

# 2. Display the markdown in your Streamlit app
st.markdown(markdown_content, unsafe_allow_html=True)
