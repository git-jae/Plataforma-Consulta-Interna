import pandas as pd
import os
import sys
from datetime import datetime


def _base_dir():
    # Compatível com Streamlit e executável (.exe)
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.getcwd()


BASE_DIR = _base_dir()
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

ARQUIVO = os.path.join(LOG_DIR, "uso_categorias.csv")


def registrar_execucao(categoria: str) -> None:
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")

    # ===============================
    # HISTÓRICO
    # ===============================
    if os.path.exists(ARQUIVO):
        df_hist = pd.read_csv(
            ARQUIVO,
            sep=";",
            usecols=["data_hora", "categoria"]
        )
    else:
        df_hist = pd.DataFrame(columns=["data_hora", "categoria"])

    nova_linha = pd.DataFrame(
        [{"data_hora": agora, "categoria": categoria}]
    )

    df_hist = pd.concat([df_hist, nova_linha], ignore_index=True)

    # ===============================
    # RESUMO (COUNT COMO INT)
    # ===============================
    resumo = (
        df_hist["categoria"]
        .value_counts()
        .sort_index()
        .astype(int)
        .reset_index()
        .rename(columns={
            "index": "categoria",
            "categoria": "quantidade"
        })
    )

    # ===============================
    # ESCREVE CSV FINAL (LADO A LADO)
    # ===============================
    max_linhas = max(len(df_hist), len(resumo))

    df_hist = df_hist.reindex(range(max_linhas))
    resumo = resumo.reindex(range(max_linhas))

    separador = pd.DataFrame({"": [""] * max_linhas})

    df_final = pd.concat(
        [df_hist, separador, resumo],
        axis=1
    )

    df_final.to_csv(
        ARQUIVO,
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )
