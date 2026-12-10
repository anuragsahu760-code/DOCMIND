"""Chat with indexed documents and inspect their source files."""

import json

import requests
import streamlit as st

from utils.config import get_settings

st.set_page_config(page_title="Ask Documents", page_icon="💬")
st.title("Ask your documents")
question = st.chat_input("What would you like to know?")

if question:
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        answer_box = st.empty()
        try:
            settings = get_settings()
            response = requests.post(
                f"{settings.api_url}/ask",
                json={"question": question, "stream": True},
                stream=True,
                timeout=120,
            )
            response.raise_for_status()
            answer_parts = []
            sources = []
            for line in response.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data: "):
                    continue
                payload = line[6:]
                if payload == "[DONE]":
                    break
                event = json.loads(payload)
                if "sources" in event:
                    sources = event["sources"]
                if "token" in event:
                    answer_parts.append(event["token"])
                    answer_box.markdown("".join(answer_parts))
            if not answer_parts:
                answer_box.markdown("I don't know based on the documents")
            if sources:
                st.caption("Sources")
                for source in sources:
                    st.write(f"- {source['filename']} (score: {source['score']:.4f})")
        except (requests.RequestException, ValueError) as error:
            st.error(f"Could not reach DocMind API: {error}")
