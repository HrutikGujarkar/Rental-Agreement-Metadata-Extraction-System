"""Streamlit interface for document metadata extraction..Hrutik."""

import json

import pandas as pd
import streamlit as st

from src.pipeline import DocumentPipeline

st.set_page_config(page_title="Agreement Metadata", page_icon="📄", layout="centered")
st.title("Rental Agreement Metadata")
st.write("Upload a DOCX agreement or a scanned PNG to extract six metadata fields.")
st.caption("Documents remain local unless you explicitly configure a semantic provider in the environment.")
uploaded = st.file_uploader("Choose a DOCX or PNG", type=["docx", "png"])
if uploaded and st.button("Extract metadata", type="primary"):
    with st.spinner("Reading document and extracting fields…"):
        try:
            outcome = DocumentPipeline().extract(uploaded.name, uploaded.getvalue())
            data = outcome.metadata.model_dump()
            st.subheader("Extracted metadata")
            rows = [{"Field": key.replace("_", " ").title(), "Value": value} for key, value in data.items()]
            st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
            for warning in outcome.warnings:
                st.warning(warning)
            if outcome.evidence or outcome.confidence:
                with st.expander("Evidence and confidence"):
                    st.json(outcome.diagnostics())
            serialized = json.dumps(data, ensure_ascii=False, indent=2)
            st.code(serialized, language="json")
            st.download_button("Download JSON", serialized, file_name="metadata.json", mime="application/json")
            st.download_button("Download CSV", pd.DataFrame([data]).to_csv(index=False), file_name="metadata.csv", mime="text/csv")
            if uploaded.type == "image/png":
                st.image(uploaded, caption=uploaded.name, use_container_width=True)
        except Exception as exc:
            st.error(str(exc))
