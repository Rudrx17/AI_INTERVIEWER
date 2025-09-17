
import sys
import os
import streamlit as st
import time
import json
import pandas as pd
from sqlalchemy.orm import Session
from jose import jwt
import requests
import sys
import os

# Add the project root to the Python path to resolve imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from database.db import SessionLocal, User, AptitudeResults
from backend.config import settings

# --- Page Configuration ---
st.set_page_config(page_title="Aptitude Test", layout="wide")

# --- Authentication Check ---
if not st.session_state.get("logged_in", False) or st.session_state.get("role") != "user":
    st.warning("Please log in as a Job Seeker to access this page.")
    st.stop()

# --- API Functions ---
@st.cache_data(ttl=60)
def check_submission_status(auth_token: str):
    headers = {"Authorization": f"Bearer {auth_token}"}
    try:
        response = requests.get("http://127.0.0.1:8000/api/results/aptitude/status", headers=headers)
        response.raise_for_status()
        return response.json().get("has_submitted", False)
    except requests.RequestException as e:
        st.error(f"Could not verify submission status: {e}")
        return True # Fail safe: prevent test if status check fails

# --- Check for Previous Submission ---
auth_token = st.session_state.get("token")
if check_submission_status(auth_token):
    st.info("You have already submitted the aptitude test.")
    st.write("Your results are being reviewed. If you need to retake the test, please contact the recruiter.")
    st.stop()

# --- Test Data and Configuration ---
TEST_DURATION_MINUTES = 10
QUESTIONS = [
    {
        "question": "What is the next number in the series: 2, 5, 11, 23, ...?",
        "options": ["47", "46", "45", "44"],
        "answer": "47"
    },
    {
        "question": "A car travels at a speed of 80 km/hr. How far will it travel in 30 minutes?",
        "options": ["30 km", "40 km", "50 km", "60 km"],
        "answer": "40 km"
    },
    {
        "question": "If 'CAT' is coded as '3120', what is the code for 'DOG'?",
        "options": ["4157", "4158", "4156", "4155"],
        "answer": "4157"
    },
    {
        "question": "Which of the following is a prime number?",
        "options": ["9", "15", "21", "13"],
        "answer": "13"
    },
    {
        "question": "A man buys an article for $27.50 and sells it for $28.60. Find his gain percent.",
        "options": ["3%", "4%", "5%", "6%"],
        "answer": "4%"
    }
]

# --- Database Functions ---
def get_user_id_from_token(token: str, db: Session):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            return None
        user = db.query(User).filter(User.email == email).first()
        return user.id if user else None
    except JWTError:
        return None

def save_results_to_db(user_id: int, score: int, total: int, responses: dict):
    db = SessionLocal()
    try:
        result = AptitudeResults(
            user_id=user_id,
            score=score,
            total_questions=total,
            responses=json.dumps(responses) # Serialize dict to JSON string
        )
        db.add(result)
        db.commit()
        st.toast("Results saved successfully!")
    except Exception as e:
        st.error(f"Failed to save results: {e}")
    finally:
        db.close()

# --- State Initialization ---
def initialize_state():
    if "current_question" not in st.session_state:
        st.session_state.current_question = 0
    if "user_answers" not in st.session_state:
        st.session_state.user_answers = [None] * len(QUESTIONS)
    if "test_start_time" not in st.session_state:
        st.session_state.test_start_time = time.time()
    if "test_submitted" not in st.session_state:
        st.session_state.test_submitted = False
    if "show_confirm" not in st.session_state:
        st.session_state.show_confirm = False

initialize_state()

# --- UI Sections ---

def show_results():
    st.header("Test Results")
    with st.spinner("Evaluating your answers..."):
        time.sleep(1) # Simulate evaluation time
        score = 0
        results_data = []
        for i, q in enumerate(QUESTIONS):
            user_answer = st.session_state.user_answers[i]
            is_correct = user_answer == q["answer"]
            if is_correct:
                score += 1
            results_data.append({
                "Question": q["question"],
                "Your Answer": user_answer if user_answer else "Not Answered",
                "Correct Answer": q["answer"],
                "Result": "✔️" if is_correct else "❌"
            })

    st.write(f"You scored {score} out of {len(QUESTIONS)}.")
    if score >= 3:
        st.success("Congratulations! You passed the Aptitude Round.")
    else:
        st.error("Sorry, you did not pass this time. We encourage you to try again.")

    st.subheader("Detailed Results")
    st.dataframe(pd.DataFrame(results_data), use_container_width=True)

    # Save results to DB
    db = SessionLocal()
    try:
        user_id = get_user_id_from_token(st.session_state.token, db)
        if user_id:
            save_results_to_db(user_id, score, len(QUESTIONS), {i: st.session_state.user_answers[i] for i in range(len(QUESTIONS))})
        else:
            st.error("Could not identify user to save results.")
    finally:
        db.close()


def show_test():
    st.title("Aptitude Test")
    candidate_name = st.session_state.get("user_email", "Candidate") # Assuming email is stored in session
    st.info(f"**Candidate:** {candidate_name} | **Total Questions:** {len(QUESTIONS)} | **Time Limit:** {TEST_DURATION_MINUTES} minutes")

    # Timer display
    elapsed_time = time.time() - st.session_state.test_start_time
    remaining_time = (TEST_DURATION_MINUTES * 60) - elapsed_time

    if remaining_time <= 0:
        st.warning("Time is up! Submitting your answers.")
        st.session_state.test_submitted = True
        st.rerun()

    minutes, seconds = divmod(int(remaining_time), 60)
    st.sidebar.metric("Time Remaining", f"{minutes:02d}:{seconds:02d}")

    # Progress Bar
    progress = (st.session_state.current_question + 1) / len(QUESTIONS)
    st.progress(progress, text=f"Question {st.session_state.current_question + 1} of {len(QUESTIONS)}")

    # Display current question
    q_index = st.session_state.current_question
    q_data = QUESTIONS[q_index]

    with st.container(border=True):
        st.subheader(f"Question {q_index + 1}: {q_data['question']}")
        user_choice = st.radio(
            "Options",
            q_data["options"],
            key=f"q_{q_index}",
            index=q_data["options"].index(st.session_state.user_answers[q_index]) if st.session_state.user_answers[q_index] else None,
            label_visibility="collapsed"
        )
        if user_choice:
            st.session_state.user_answers[q_index] = user_choice

    # Navigation and Submit Buttons
    col1, col2, col3, col4 = st.columns([1, 1, 5, 1])
    if col1.button("Previous", disabled=q_index == 0):
        st.session_state.current_question -= 1
        st.rerun()
    
    if col2.button("Next", disabled=q_index == len(QUESTIONS) - 1):
        st.session_state.current_question += 1
        st.rerun()

    if col4.button("Submit", type="primary"):
        unanswered = [i+1 for i, ans in enumerate(st.session_state.user_answers) if ans is None]
        if unanswered:
            st.warning(f"Please answer all questions. You have not answered: {', '.join(map(str, unanswered))}")
        else:
            st.session_state.show_confirm = True
            st.rerun()

# --- Main Logic ---
if st.session_state.test_submitted:
    show_results()
elif st.session_state.show_confirm:
    st.warning("Are you sure you want to submit?")
    col1, col2 = st.columns(2)
    if col1.button("Yes, Submit Now", type="primary"):
        st.session_state.test_submitted = True
        st.session_state.show_confirm = False
        st.rerun()
    if col2.button("No, Go Back"):
        st.session_state.show_confirm = False
        st.rerun()
else:
    show_test()
