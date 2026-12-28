import streamlit as st

DATASET_TABLES = {
    "AI and Data Science": "records",
    "Cybersecurity": "cybersecurity_records",
    "IT": "it_records",
}


def initialise_dataset():
    if "selected_stream" not in st.session_state:
        st.session_state.selected_stream = "AI and Data Science"


def get_selected_stream():
    initialise_dataset()
    return st.session_state.selected_stream


def get_selected_table():
    stream = get_selected_stream()
    return DATASET_TABLES[stream]



def render_dataset_selector():
    initialise_dataset()

    if "dataset_selector" not in st.session_state:
        st.session_state["dataset_selector"] = (
            st.session_state["selected_stream"]
        )

    def update_stream():
        st.session_state["selected_stream"] = (
            st.session_state["dataset_selector"]
        )

    st.selectbox(
        "Choose Your Technology Stream",
        options=list(DATASET_TABLES.keys()),
        key="dataset_selector",
        on_change=update_stream
    )

    return get_selected_stream()
