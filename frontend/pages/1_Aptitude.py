import streamlit as st

# --- Authentication Check ---
if not st.session_state.get("logged_in", False):
    st.error("Please log in to access this page.")
    st.stop()

if st.session_state.get("role") != "user":
    st.error("This page is for Job Seekers only.")
    st.stop()

st.title("Aptitude Test")

st.write("This is where the aptitude test will be.")
