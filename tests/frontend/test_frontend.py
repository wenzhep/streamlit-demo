import sys
import os
from streamlit.testing.v1 import AppTest

root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if root_dir not in sys.path:
    sys.path.append(root_dir)

FRONTEND_PATH = os.path.join(root_dir, "frontend")
MAIN_FILE = os.path.join(FRONTEND_PATH, "main.py")
HOME_FILE = os.path.join(FRONTEND_PATH, "home.py")
MANUAL_FILE = os.path.join(FRONTEND_PATH, "1_manual_sse.py")

def test_home_dashboard_layout():
    """Verify that the home.py landing page compiles its structural layout accurately."""
    at = AppTest.from_file(HOME_FILE).run()
    
    assert at.title[0].value == "🚀 SSE Architecture Hub"
    assert len(at.button) == 2
    assert at.button(key="btn_manual") is not None
    assert at.button(key="btn_starlette") is not None

def test_dashboard_button_navigation():
    """Verify that user button interaction changes pages smoothly inside st.navigation."""
    at = AppTest.from_file(MAIN_FILE).run()
    
    # Simulate a user click gesture on the manual engine selector button component
    at.button(key="btn_manual").click().run()

    all_text = " ".join([txt.value for txt in at.title])
    # Assert that the manual page's title is now rendered on the active window floor
    assert "(Manual SSE)" in all_text

def test_manual_sse_sub_page_ui():
    """Verify that the manual subpage displays its clean interface setup."""
    at = AppTest.from_file(MANUAL_FILE).run()
    
    assert at.chat_input(key="chat_input_manual") is not None
    