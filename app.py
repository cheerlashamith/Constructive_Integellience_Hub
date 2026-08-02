import streamlit as st
import sys
import os
import subprocess
import requests
import streamlit.components.v1 as components
import time

def ensure_backend_running():
    # Ensure Ollama
    try:
        requests.get("http://localhost:11434/v1/models", timeout=1)
    except:
        try:
            flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
            subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
        except Exception:
            pass

    # Ensure FastAPI is running on port 8000
    try:
        requests.get("http://localhost:8000/docs", timeout=1)
    except:
        api_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "api.py")
        if os.path.exists(api_path):
            flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
            subprocess.Popen([sys.executable, "api.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
            time.sleep(2) # Give it a moment to start

ensure_backend_running()

st.set_page_config(
    page_title="CIH Terminal",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Hide Streamlit completely to make way for the smooth React frontend
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="collapsedControl"] { display: none; }
    .stApp { margin: 0; padding: 0; }
    .block-container { padding: 0 !important; max-width: 100% !important; margin: 0 !important; }
    /* Hide the gap at the top */
    div.st-emotion-cache-18ni7ap { display: none; }
    </style>
""", unsafe_allow_html=True)

components.iframe(f"http://localhost:8000/index.html?t={int(time.time())}", height=1000, scrolling=True)
