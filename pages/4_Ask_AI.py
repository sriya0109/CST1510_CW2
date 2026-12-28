
"""
pages/4_Ask_AI.py - Ask questions about the selected dataset.
"""

import os
import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.style import apply_custom_css
from app_model.dataset_config import (
    get_selected_stream,
    get_selected_table,
    render_dataset_selector
)

st.set_page_config(page_title="Ask AI", layout="wide")

apply_custom_css()
require_login()

render_dataset_selector()

stream = get_selected_stream()

def find_api_key():
    """Find the API key in environment variables or Streamlit secrets."""

    key = os.environ.get("AI_API_KEY")

    if key:
        return key

    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None


table = get_selected_table()

st.title(f"Ask AI - {stream}")

st.caption(
    f"Ask questions about your {stream} dataset."
)

st.caption(f"Provider: {AI_PROVIDER}")

api_key = find_api_key()

if not api_key:

    st.info(
        "This page needs an API key.\n\n"
        "1. Get a key from console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` "
        "to `.streamlit/secrets.toml`.\n"
        "3. Paste your key into it, then restart the app."
    )

    st.stop()


# Retrieve selected dataset
conn = connect_database()

try:
    df = get_all_records(conn, table)
finally:
    conn.close()

if df.empty:

    st.info(
        f"No data is available for {stream}. "
        "Run `python load_data.py` first."
    )

    st.stop()


# Separate chat history for each dataset
chat_key = f"chat_{table}"

if chat_key not in st.session_state:
    st.session_state[chat_key] = []


# Display previous messages
for message in st.session_state[chat_key]:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# Ask a question
question = st.chat_input(
    f"Ask something about {stream}...",
    key=f"question_{table}"
)

if question:

    with st.chat_message("user"):
        st.write(question)

    with st.spinner("Thinking..."):

        answer = ask_ai(
            question,
            df,
            api_key,
            st.session_state[chat_key]
        )

    with st.chat_message("assistant"):
        st.write(answer)

    st.session_state[chat_key] += [
        {
            "role": "user",
            "content": question
        },
        {
            "role": "assistant",
            "content": answer
        }
    ]


# Clear chat
if st.session_state[chat_key]:

    if st.button(
        "Clear chat",
        key=f"clear_chat_{table}"
    ):

        st.session_state[chat_key] = []
        st.rerun()
