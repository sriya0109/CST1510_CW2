"""
Home.py - Home page, login, registration and dataset selection.
"""

from pathlib import Path

import streamlit as st

from app_model.dataset_config import initialise_dataset, render_dataset_selector
from app_model.db import connect_database
from app_model.records import load_csv
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.style import apply_custom_css
from app_model.user_manager import UserManager

APP_NAME = "CST1510 Data App"
DATA_FOLDER = Path(__file__).parent / "DATA"
DATASETS = {
    "raw.csv": "records",
    "cybersecurity.csv": "cybersecurity_records",
    "employee_data.csv": "it_records",
}

# Page configuration MUST come first
st.set_page_config(page_title=APP_NAME, page_icon="🏠", layout="wide")

apply_custom_css()
init_session()
initialise_dataset()

conn = connect_database()
create_user_table(conn)
manager = UserManager(conn)

# Load any missing table (needed on a fresh deployment)
existing = {row[0] for row in conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
)}

for filename, table in DATASETS.items():
    if table not in existing and (DATA_FOLDER / filename).exists():
        load_csv(conn, DATA_FOLDER / filename, table)

st.title(APP_NAME)

if st.session_state["logged_in"]:

    st.success(f"You are logged in as {st.session_state['username']}.")

    st.subheader("Choose Your Technology Stream")
    selected_stream = render_dataset_selector()
    st.caption(f"Currently selected dataset: {selected_stream}")
    st.write(
        "Your selected dataset will be used across the "
        "Data, Dashboard, Manage and Ask AI pages."
    )

    st.divider()
    st.subheader("Explore Your Application")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Data")
        st.write("Explore, search and view your dataset.")
        st.markdown("### 📈 Dashboard")
        st.write("Discover patterns and visualise your data.")

    with col2:
        st.markdown("### 🛠️ Manage")
        st.write("Add, edit and delete dataset records.")
        st.markdown("### 🤖 Ask AI")
        st.write("Ask questions and gain insights using AI.")

    st.divider()

    if st.button("🚪 Log out"):
        log_out()
        st.rerun()

else:


    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")

        if submitted:
            user = manager.login(username, password)

            if user is not None:
                log_in(user[1], user[3])
                st.rerun()
            else:
                st.error("Wrong username or password.")

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input(
                "Choose a password (8+ characters)",
                type="password"
            )
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")

        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = manager.register(new_name, new_password)

                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()