
import streamlit as st
import requests
import re

# --- CONFIG ---
st.set_page_config(page_title="AI Interviewer", page_icon="🤖", layout="wide")
BACKEND_URL = "http://127.0.0.1:8000"

# --- HELPERS ---
def is_valid_email(email):
    """Simple regex for email validation."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}

    return re.match(pattern, email)

# --- API CALLS & AUTH LOGIC ---
def signup(email, password, role):
    try:
        response = requests.post(f"{BACKEND_URL}/auth/signup", json={"email": email, "password": password, "role": role})
        if response.status_code == 200:
            st.success("Signup successful! Please login.")
            return True
        else:
            st.error(f"Signup failed: {response.json().get('detail')}")
            return False
    except requests.exceptions.ConnectionError as e:
        st.error(f"Connection to backend failed: {e}. Please ensure the backend is running.")
        return False

def login(email, password):
    try:
        response = requests.post(f"{BACKEND_URL}/auth/login", data={"username": email, "password": password})
        if response.status_code == 200:
            data = response.json()
            st.session_state.logged_in = True
            st.session_state.token = data['access_token']
            st.session_state.role = data['role'] # Directly get role from response
            st.rerun()
        else:
            st.error(f"Login failed: {response.json().get('detail')}")
    except requests.exceptions.ConnectionError as e:
        st.error(f"Connection to backend failed: {e}. Please ensure the backend is running.")

def logout():
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.token = ""
    st.rerun()

# --- UI RENDERING ---
st.title("Welcome to the AI Interviewer Platform")

# If logged in, show welcome and logout button
if st.session_state.get("logged_in", False):
    st.sidebar.success(f"Logged in as: {st.session_state.get('role')}")
    if st.sidebar.button("Logout"):
        logout()
    
    st.write("Select a page from the sidebar to get started.")

# If not logged in, show landing page with login/signup forms
else:
    st.write("Your one-stop solution for automated technical screening and interviews.")
    st.info("Please log in or sign up to access the platform features.")

    login_tab, signup_tab = st.tabs(["Login", "Sign Up"])

    with login_tab:
        with st.form("login_form"):
            login_email = st.text_input("Email", key="login_email")
            login_password = st.text_input("Password", type="password", key="login_password")
            login_submitted = st.form_submit_button("Login")
            if login_submitted:
                if is_valid_email(login_email):
                    login(login_email, login_password)
                else:
                    st.error("Please enter a valid email address.")

    with signup_tab:
        with st.form("signup_form"):
            signup_email = st.text_input("Email", key="signup_email")
            signup_password = st.text_input("Password", type="password", key="signup_password")
            signup_role = st.selectbox("I am a:", ["Job Seeker", "Recruiter"], key="signup_role")
            signup_submitted = st.form_submit_button("Sign Up")
            if signup_submitted:
                if is_valid_email(signup_email):
                    role = "user" if signup_role == "Job Seeker" else "recruiter"
                    signup(signup_email, signup_password, role)
                else:
                    st.error("Please enter a valid email address.")
