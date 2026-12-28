"""
pages/1_Data.py - View, search and sort the selected dataset.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    count_records,
    get_all_records,
    get_columns,
    search_records
)
from app_model.session import require_login
from app_model.style import apply_custom_css
from app_model.dataset_config import (
    get_selected_stream,
    get_selected_table,
    render_dataset_selector
)       

st.set_page_config(page_title="Data", layout="wide")
apply_custom_css()
require_login()

render_dataset_selector()

stream = get_selected_stream()

table = get_selected_table()

st.title(f"{stream} - Data")
st.caption(f"Currently viewing: {stream}")

conn = connect_database()

try:

    df = get_all_records(conn, table)

    if df.empty:
        st.info(
            f"No data is available for {stream}. "
            "Please run `python load_data.py`."
        )
        st.stop()

    st.subheader("Search the dataset")

    left, right = st.columns([1, 2])

    columns = get_columns(conn, table)

    search_column = left.selectbox(
        "Search in column",
        columns,
        key=f"search_column_{table}"
    )

    search_text = right.text_input(
        "Enter search text",
        key=f"search_text_{table}"
    )

    if search_text:
        df = search_records(
            conn,
            search_column,
            search_text,
            table
        )

    st.divider()

    st.subheader("Filter the dataset")

    numeric_columns = [
        column
        for column in df.select_dtypes(include="number").columns
        if column != "row_id"
    ]

    if numeric_columns and not df.empty:

        filter_column = st.selectbox(
            "Choose a numerical column to filter",
            ["None"] + numeric_columns,
            key=f"filter_column_{table}"
        )

        if filter_column != "None":

            low = float(df[filter_column].min())
            high = float(df[filter_column].max())

            if low < high:

                chosen = st.slider(
                    f"Select {filter_column} range",
                    min_value=low,
                    max_value=high,
                    value=(low, high),
                    key=f"range_{table}"
                )

                df = df[
                    df[filter_column].between(*chosen)
                ]

    st.divider()

    st.subheader("Sort the dataset")

    if not df.empty:

        sort_column = st.selectbox(
            "Sort by",
            df.columns,
            key=f"sort_column_{table}"
        )

        largest_first = st.checkbox(
            "Descending order",
            value=True,
            key=f"sort_order_{table}"
        )

        df = df.sort_values(
            sort_column,
            ascending=not largest_first
        )

    total = count_records(conn, table)

    st.caption(
        f"Showing {len(df)} of {total} rows"
    )

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )

finally:
    conn.close()

