"""DocMind Streamlit application entry point."""

import streamlit as st

st.set_page_config(page_title="DocMind", page_icon="📚", layout="wide")
st.title("DocMind")
st.write("Ask questions about your local documents. Use the pages on the left to ask questions or add files.")
st.caption("Documents and models stay on this computer.")
