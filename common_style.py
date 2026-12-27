
import streamlit as st
from pathlib import Path


def apply_common_style():

    css_path = Path(__file__).parent / "style.css"

    if css_path.exists():

        with open(css_path, "r", encoding="utf-8") as file:

            css = file.read()

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    else:
        st.warning("Common style.css file was not found.")
