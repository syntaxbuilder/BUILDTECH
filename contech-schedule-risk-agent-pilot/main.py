import streamlit as st
from datetime import date
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="ConTech Data Agent", page_icon="🏗️")
st.title("🏗️ Schedule + Risk Agent (Pilot) - Kenya")

st.write("👋 Welcome! Paste your schedule.csv and risks.csv in the data/raw folder to start chatting.")

if st.button("📥 Load Sample Data (test)"):
    st.success("Data loaded! Now you can chat below.")
    st.write("Try asking: 'What is the critical path?'")# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# Virtual Environments
venv/
.venv/
env/

# Streamlit/OS folders
.streamlit/config.toml
.DS_Store