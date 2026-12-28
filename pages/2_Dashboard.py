"""
pages/2_Dashboard.py - Dashboard for the selected technology stream.
"""

import streamlit as st
import plotly.express as px

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.style import apply_custom_css
from app_model.dataset_config import (
    get_selected_stream,
    get_selected_table,
    render_dataset_selector
)

st.set_page_config(page_title="Dashboard", layout="wide")

apply_custom_css()
require_login()

render_dataset_selector()

stream = get_selected_stream()

table = get_selected_table()

st.title(f"{stream} Dashboard")
st.caption(f"Explore statistics and visualisations for {stream}.")


# Retrieve selected dataset
conn = connect_database()

try:
    df = get_all_records(conn, table)
finally:
    conn.close()

if df.empty:
    st.info("No data found. Please run `python load_data.py`.")
    st.stop()

# Select numerical and text columns
number_columns = [
    c for c in df.select_dtypes(include="number").columns
    if c != "row_id"
]

text_columns = list(
    df.select_dtypes(exclude="number").columns
)

if not number_columns:
    st.warning("This dataset has no numerical columns for charts.")
    st.stop()

# Statistics
st.subheader("Key Statistics")

c1, c2, c3 = st.columns(3)

c1.metric("Total Records", len(df))
c2.metric(
    "Numerical Columns",
    len(number_columns)
)
c3.metric(
    "Text Columns",
    len(text_columns)
)

# Numerical measure
st.sidebar.header("Dashboard Filters")

value = st.sidebar.selectbox(
    "Choose a numerical measure",
    number_columns,
    key=f"measure_{table}"
)

# Choose a category column with a manageable number of values
category_options = [
    c for c in text_columns
    if df[c].nunique(dropna=True) <= 50
    and df[c].nunique(dropna=True) > 1
]

if category_options:

    category = st.sidebar.selectbox(
        "Group by category",
        category_options,
        key=f"category_{table}"
    )

    # Distinct colours
    chart_colours = [
        "#7B263A",
        "#168C8C",
        "#D6A323",
        "#8056A8",
        "#E4775E",
        "#43845A",
        "#345B8C",
        "#A66A3F"
    ]

    st.divider()
    st.subheader("Data Visualisations")

    left, right = st.columns(2)

    # Chart 1: Number of records
    with left:

        count_df = (
            df[category]
            .value_counts()
            .reset_index()
        )

        count_df.columns = [category, "Count"]

        fig1 = px.bar(
            count_df,
            x=category,
            y="Count",
            color=category,
            color_discrete_sequence=chart_colours,
            title=f"Records by {category}"
        )

        fig1.update_layout(
            plot_bgcolor="#F7EDF0",
            paper_bgcolor="#F7EDF0",
            font_color="#263B59",
            showlegend=False
        )

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

    # Chart 2: Average numerical value
    with right:

        average_df = (
            df.groupby(category, as_index=False)[value]
            .mean()
        )

        fig2 = px.bar(
            average_df,
            x=category,
            y=value,
            color=category,
            color_discrete_sequence=chart_colours,
            title=f"Average {value} by {category}"
        )

        fig2.update_layout(
            plot_bgcolor="#F7EDF0",
            paper_bgcolor="#F7EDF0",
            font_color="#263B59",
            showlegend=False
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

else:

    st.info(
        "There are no suitable categorical columns "
        "for grouped charts in this dataset."
    )

# Line chart
st.divider()
st.subheader(f"{value} Across Records")

fig3 = px.line(
    df.reset_index(drop=True),
    y=value,
    title=f"{value} across all records"
)

fig3.update_traces(
    line=dict(
        color="#168C8C",
        width=3
    )
)

fig3.update_layout(
    plot_bgcolor="#F7EDF0",
    paper_bgcolor="#F7EDF0",
    font_color="#263B59",
    xaxis_title="Record number",
    yaxis_title=value
)

st.plotly_chart(
    fig3,
    use_container_width=True
)

st.divider()

