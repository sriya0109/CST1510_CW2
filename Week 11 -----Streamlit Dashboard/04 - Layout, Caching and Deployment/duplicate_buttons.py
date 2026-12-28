
import streamlit as st

st.title("Duplicate Button Example")

button1 = st.button("Click me", key="button_one")

button2 = st.button("Click me", key="button_two")

if button1:
    st.success("You clicked the first button!")

if button2:
    st.success("You clicked the second button!")

