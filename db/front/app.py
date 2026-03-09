# app.py
"""
Plataforma de Consultas Internas - Streamlit app
"""

# ================= AJUSTE DE PATH (OBRIGATÓRIO) =================
import sys
import os

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.append(ROOT_DIR)
# ================================================================

from datetime import datetime
import io

import streamlit as st
import pandas as pd

# 🔗 IMPORT DO BACKEND REAL
from db.categorias.pipeline import executar_pipeline


# ---------------- CONFIGURAÇÃO DA PÁGINA ----------------
st.set_page_config(
    page_title="Plataforma de Consultas Internas",
    page_icon="📋",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Estilo simples e corporativo
st.markdown(
    """
    <style>
    .stApp { font-family: "Inter", "Segoe UI", Roboto, Arial, sans-serif; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- INTERFACE ----------------
st.title("Plataforma de Consultas Internas")
st.markdown("Interface para execução de consultas automatizadas a partir de planilhas.")

with st.form(key="consulta_form"):
    categoria_map = {
        "Telemarketing": "telemarketing",
        "Devolução": "devolucao",
        "Comercial": "comercial",
    }

    categoria_label = st.selectbox(
        "Selecione a categoria da consulta",
        list(categoria_map.keys()),
        index=0,
    )

    categoria = categoria_map[categoria_label]

    arquivo_upload = st.file_uploader(
        "Upload de arquivo Excel (.xlsx)",
        type=["xlsx"],
        help="Envie um arquivo .xlsx contendo os dados de entrada."
    )

    executar_btn = st.form_submit_button("Executar Consulta")


# ---------------- EXECUÇÃO ----------------
if executar_btn:
    if not arquivo_upload:
        st.warning("Por favor, faça o upload de um arquivo Excel antes de executar.")
    else:
        with st.spinner("Executando consulta..."):
            try:
                df_result = executar_pipeline(categoria, arquivo_upload)

                if not isinstance(df_result, pd.DataFrame):
                    raise ValueError("O pipeline não retornou um DataFrame.")

                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                    df_result.to_excel(writer, index=False, sheet_name="resultado")

                excel_bytes = buffer.getvalue()

            except Exception as e:
                st.error("Erro ao executar a consulta.")
                st.exception(e)
                excel_bytes = None

        if excel_bytes:
            st.success("Consulta concluída com sucesso!")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"resultado_{categoria}_{timestamp}.xlsx"

            st.download_button(
                label="📥 Baixar resultado",
                data=excel_bytes,
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

            st.markdown("### Pré-visualização dos dados")
            st.dataframe(df_result.head(100), use_container_width=True)

