"""Save local documents and ask the API to index them."""

from pathlib import Path

import requests
import streamlit as st

from utils.config import get_settings
from ingest.extract import SUPPORTED_EXTENSIONS

st.set_page_config(page_title="Upload Documents", page_icon="📄")
st.title("Add documents")
st.write("Choose PDF, DOCX, TXT, or Markdown files. They are saved in the local documents folder.")
uploads = st.file_uploader(
    "Documents", type=[extension[1:] for extension in sorted(SUPPORTED_EXTENSIONS)],
    accept_multiple_files=True,
)

if st.button("Save and index", disabled=not uploads):
    settings = get_settings()
    settings.docs_dir.mkdir(parents=True, exist_ok=True)
    for upload in uploads or []:
        safe_name = Path(upload.name).name
        destination = settings.docs_dir / safe_name
        destination.write_bytes(upload.getvalue())
    try:
        with st.spinner("Indexing documents locally..."):
            response = requests.post(f"{settings.api_url}/ingest", timeout=600)
            response.raise_for_status()
        st.success(f"Indexed {response.json()['chunks_ingested']} chunks.")
    except requests.RequestException as error:
        st.error(f"Could not reach DocMind API: {error}")
