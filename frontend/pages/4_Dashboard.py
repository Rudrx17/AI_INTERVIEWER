
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import sys
import os

# --- Path Correction for Imports ---
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Now we can import from the backend config
from backend.config import settings

# --- Page Configuration ---
st.set_page_config(page_title="Recruiter Dashboard", layout="wide")

# --- Authentication Check ---
if not st.session_state.get("logged_in", False) or st.session_state.get("role") != "recruiter":
    st.warning("You do not have permission to access this page. Please log in as a Recruiter.")
    st.stop()

# --- API Functions ---
@st.cache_data(ttl=30)
def fetch_results(auth_token: str):
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"http://127.0.0.1:8000/api/results/aptitude", headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching data from backend: {e}")
        return None

def clear_result_api(auth_token: str, email: str):
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.delete(f"http://127.0.0.1:8000/api/results/aptitude/by-email/{email}", headers=headers)
        response.raise_for_status()
        st.success(response.json().get("message", "Result cleared successfully."))
        return True
    except requests.exceptions.RequestException as e:
        detail = e.response.json().get('detail') if e.response else str(e)
        st.error(f"Failed to clear result: {detail}")
        return False

# --- UI Rendering ---
st.title("Recruiter Dashboard: Aptitude Test Results")

auth_token = st.session_state.get("token")
if not auth_token:
    st.error("Authentication token not found. Please log in again.")
    st.stop()

if st.button("Refresh Data"):
    st.cache_data.clear()
    st.rerun()

results = fetch_results(auth_token)

if not results:
    st.info("No aptitude test results found yet.")
    st.stop()

df = pd.DataFrame(results)
df['submitted_at'] = pd.to_datetime(df['submitted_at']).dt.strftime('%Y-%m-%d %H:%M:%S')

# --- Summary Metrics ---
st.header("Overall Performance")
total_candidates = len(df)
num_passed = len(df[df['pass_status'] == 'Pass'])
num_failed = total_candidates - num_passed
average_score = df['score'].mean() if not df.empty else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Candidates", total_candidates)
col2.metric("Passed", num_passed)
col3.metric("Failed", num_failed)
col4.metric("Average Score", f"{average_score:.2f}")

st.markdown("---")

# --- Visualizations ---
st.header("Visualizations")
col1, col2 = st.columns(2)

with col1:
    st.subheader("Pass/Fail Distribution")
    if num_passed > 0 or num_failed > 0:
        fig_pie = px.pie(names=['Pass', 'Fail'], values=[num_passed, num_failed], title='Candidate Pass vs. Fail',
                         color=['Pass', 'Fail'], color_discrete_map={'Pass': '#2ca02c', 'Fail': '#d62728'})
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("No data for pie chart.")

with col2:
    st.subheader("Score Distribution")
    if not df.empty:
        score_counts = df['score'].value_counts().sort_index().reset_index()
        fig_bar = px.bar(score_counts, x='score', y='count', title='Distribution of Scores',
                         labels={'score': 'Score out of 5', 'count': 'Number of Candidates'})
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("No data for bar chart.")

st.markdown("---")

# --- Detailed Results Table ---
st.header("Candidate Submissions")
def style_rows(row):
    if row.pass_status == 'Pass':
        return ['background-color: #e6f5e6; color: black'] * len(row)
    elif row.pass_status == 'Fail':
        return ['background-color: #fdecea; color: black'] * len(row)
    return [''] * len(row)

styled_df = df.style.apply(style_rows, axis=1)
st.dataframe(styled_df, use_container_width=True, hide_index=True)

# --- Admin Actions ---
st.markdown("---")
st.header("Manage Submissions")

if not df.empty:
    emails = df['email'].tolist()
    selected_email = st.selectbox("Select a candidate to clear their result:", options=emails)
    
    if st.button("Clear Result for Selected Candidate", type="primary"):
        if selected_email:
            if clear_result_api(auth_token, selected_email):
                st.cache_data.clear()
                st.rerun()
else:
    st.write("No submissions to manage.")
