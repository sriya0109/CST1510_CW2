from pathlib import Path
import streamlit as st


def apply_custom_css():
    project_folder = Path(__file__).resolve().parent.parent

    css_file = project_folder / "styles" / "style.css"

    with open(css_file, "r", encoding="utf-8") as file:
        css = file.read()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )



'''from pathlib import Path
import streamlit as st


def apply_custom_css():
    """Load the project's custom pastel CSS theme."""

    project_folder = Path(__file__).resolve().parent.parent
    css_file = project_folder / "styles" / "style.css"

    with open(css_file, "r", encoding="utf-8") as file:
        css = file.read()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )
'''