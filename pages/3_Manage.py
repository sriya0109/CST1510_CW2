
"""
pages/3_Manage.py - Manage records in the selected dataset.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    add_record,
    delete_record,
    get_all_records,
    get_columns,
    update_record
)
from app_model.session import require_login
from app_model.style import apply_custom_css
from app_model.dataset_config import (
    get_selected_stream,
    get_selected_table,
    render_dataset_selector
)
st.set_page_config(page_title="Manage", layout="wide")

apply_custom_css()
require_login()

render_dataset_selector()

stream = get_selected_stream()
table = get_selected_table()

st.title(f"Manage {stream} Data")
st.caption("Add, edit or delete records in the selected dataset.")

conn = connect_database()

try:

    df = get_all_records(conn, table)

    if df.empty:
        st.info("This dataset is empty. Run `python load_data.py` first.")
        st.stop()

    columns = get_columns(conn, table)

    is_number = {
        c: pd.api.types.is_numeric_dtype(df[c])
        for c in columns
    }

    add_tab, edit_tab, delete_tab = st.tabs(
        ["Add a row", "Edit a value", "Delete a row"]
    )

    # ADD RECORD
    with add_tab:

        with st.form(f"add_form_{table}"):

            values = {}

            for column in columns:

                if is_number[column]:

                    values[column] = st.number_input(
                        column,
                        value=0.0,
                        key=f"add_{table}_{column}"
                    )

                else:

                    values[column] = st.text_input(
                        column,
                        key=f"add_{table}_{column}"
                    )

            if st.form_submit_button("Add row"):

                try:
                    add_record(conn, values, table)
                    st.success("Row added successfully.")
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not add row: {error}")

    # EDIT RECORD
    with edit_tab:

        row_id = st.number_input(
            "row_id (shown on the Data page)",
            min_value=1,
            step=1,
            key=f"edit_id_{table}"
        )

        column = st.selectbox(
            "Column to change",
            columns,
            key=f"edit_col_{table}"
        )

        if is_number[column]:

            new_value = st.number_input(
                "New value",
                value=0.0,
                key=f"edit_number_{table}"
            )

        else:

            new_value = st.text_input(
                "New value",
                key=f"edit_text_{table}"
            )

        if st.button("Save change", key=f"save_{table}"):

            if update_record(
                conn,
                int(row_id),
                column,
                new_value,
                table
            ):

                st.success("Record updated successfully.")
                st.rerun()

            else:
                st.error("No row has that ID.")

    # DELETE RECORD
    with delete_tab:

        delete_id = st.number_input(
            "row_id of the row to delete",
            min_value=1,
            step=1,
            key=f"delete_id_{table}"
        )

        sure = st.checkbox(
            "Yes, delete this row permanently",
            key=f"sure_{table}"
        )

        if st.button(
            "Delete row",
            disabled=not sure,
            key=f"delete_{table}"
        ):

            if delete_record(
                conn,
                int(delete_id),
                table
            ):

                st.success("Record deleted successfully.")
                st.rerun()

            else:
                st.error("No row has that ID.")

finally:
    conn.close()
