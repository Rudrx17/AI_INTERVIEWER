import streamlit as st
import plotly.express as px
import pandas as pd

# --- Authentication Check ---
if not st.session_state.get("logged_in", False):
    st.error("Please log in to access this page.")
    st.stop()

if st.session_state.get("role") != "recruiter":
    st.error("This page is for Recruiters only.")
    st.stop()

st.title("Recruiter Dashboard")

st.write("This is where the recruiter dashboard will be.")

# Example plotly chart
df = pd.DataFrame({
    "Candidate": ["A", "B", "C", "D"],
    "Score": [85, 92, 78, 88]
})
fig = px.bar(df, x="Candidate", y="Score", title="Candidate Scores")
st.plotly_chart(fig)
