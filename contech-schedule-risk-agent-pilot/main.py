import streamlit as st
from datetime import date
import os
from dotenv import load_dotenv
from agent.schedule_risk_agent import ScheduleRiskAgent

load_dotenv()

st.set_page_config(page_title="ConTech Data Agent", page_icon="🏗️")

st.title("🏗️ Schedule + Risk Agent (Pilot) - Kenya")
st.write("👋 Welcome! Paste your schedule.csv and risks.csv in the data/raw folder to start chatting.")

# Initialize the agent
agent = ScheduleRiskAgent()

if st.button("📥 Load Sample Data (test)"):
    st.success("Data loaded! Now you can chat below.")
    st.write("Try asking: 'What is the critical path?'")

# ────────────────────────────────────────────────
#  ↓↓↓  Your chat / agent interface goes here  ↓↓↓
# ────────────────────────────────────────────────

st.subheader("Chat with the Agent")

# Example: simple text input + display (replace with LangGraph / LangChain agent)
user_query = st.text_input("Ask about schedule, risks, critical path, delays, etc.:")

if user_query:
    with st.spinner("Thinking..."):
        # Call the agent
        response = agent.answer_query(user_query)
        st.write(response)

# Optional: file uploaders if you want users to upload CSVs directly
st.subheader("Or upload files manually")
schedule_file = st.file_uploader("Upload schedule.csv", type=["csv"])
risks_file = st.file_uploader("Upload risks.csv", type=["csv"])

if schedule_file and risks_file:
    st.info("Files received — ready for analysis!")
    # Process with pandas, networkx for CPM, etc.