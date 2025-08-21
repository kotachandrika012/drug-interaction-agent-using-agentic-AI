# app.py

import streamlit as st
from agent import get_latest_prescription, analyze_drug_interaction
from embedding_utils import build_faiss_from_pdfs, load_faiss_db
import os
import shutil
from PIL import Image
from streamlit.components.v1 import html

# -- 1. Set Page Settings FIRST
st.set_page_config(page_title="Walgreens Drug Interaction Checker", layout="wide")

# -- 4. THEN Set Title
st.title("🧪 Walgreens Drug Interaction Checker (RAG Powered)")

# --- Sidebar PDF Upload Section ---
st.sidebar.header("📄 Upload New Drug Documents")
uploaded_files = st.sidebar.file_uploader("Upload PDF files", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    pdf_folder = "./drug_pdfs"
    if not os.path.exists(pdf_folder):
        os.makedirs(pdf_folder)
    for uploaded_file in uploaded_files:
        file_path = os.path.join(pdf_folder, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
    st.sidebar.success(f"✅ Uploaded {len(uploaded_files)} PDFs.")

    with st.spinner("🔄 Rebuilding FAISS database..."):
        build_faiss_from_pdfs(pdf_folder, db_path="./faiss_drug_db")
        st.sidebar.success("✅ Knowledge Base Updated!")

# --- Main Input Section ---
st.subheader("🔎 Drug Interaction Checker")
patient_id = st.text_input("Enter Patient ID:")
new_drug = st.text_input("Enter New Drug Name:")

if st.button("Check Interaction", key="check_interaction_button"):
    if not patient_id or not new_drug:
        st.warning("⚠️ Please fill both fields!")
    else:
        old_drug = get_latest_prescription(patient_id)
        if not old_drug:
            st.error("❌ No previous prescription found.")
        else:
            st.success(f"✅ Patient previously prescribed: {old_drug}")
            with st.spinner("🔍 Analyzing..."):
                interaction_info = analyze_drug_interaction(old_drug, new_drug)

            st.subheader("🧠 Clinical Interaction Analysis:")

            with st.expander("💊 Side Effects and Risks"):
                st.write(interaction_info)

            with st.expander("⚠️ Warnings & Precautions"):
                if "do not combine" in interaction_info.lower():
                    st.error("🚨 DANGER: Should NOT be combined!")
                elif "use with caution" in interaction_info.lower():
                    st.warning("⚠️ CAUTION: Monitor carefully!")
                elif "safe" in interaction_info.lower():
                    st.success("✅ SAFE: No major interactions.")
                else:
                    st.info("ℹ️ Review manually.")

            with st.expander("📝 Pharmacist Recommendation"):
                st.write(interaction_info)
