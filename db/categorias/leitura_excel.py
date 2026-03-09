import pandas as pd

def carregar_rastreios(caminho):
    df = pd.read_excel(caminho)
    return (
        df.iloc[:, 0]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

def carregar_documentos(caminho):
    df = pd.read_excel(
        caminho,
        dtype={0: str}  # força a primeira coluna como string
    )
    return (
        df.iloc[:, 0]
        .dropna()
        .str.strip()
        .str.zfill(11)
        .unique()
        .tolist()
    )