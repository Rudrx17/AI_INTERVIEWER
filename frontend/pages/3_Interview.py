import streamlit as st
from streamlit_webrtc import webrtc_streamer

# --- Authentication Check ---
if not st.session_state.get("logged_in", False):
    st.error("Please log in to access this page.")
    st.stop()

if st.session_state.get("role") != "user":
    st.error("This page is for Job Seekers only.")
    st.stop()

st.title("AI Interview")

st.write("This is where the AI interview will be conducted.")

webrtc_streamer(key="example")
