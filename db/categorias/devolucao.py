import pandas as pd
from db.db_principal import conectar_mysql, conectar_m_postgres


# ==================================================
# CONSULTA 1 — BANCO MYSQL (ITEM_PEDIDO / CLIENTE)
# ==================================================
def consulta_banco_a(lista_rastreios):
    conn = conectar_mysql()
    cursor = conn.cursor(dictionary=True)

    placeholders = ",".join(["%s"] * len(lista_rastreios))  

    query = f"""
    select 
      ip.NR_RASTREAMENTO,
      ip.ID_MIDIA,
      c2.NM_CLIENTE as NM_EMPRESA,
      c2.NR_DOCUMENTO as DOC_EMPRESA,
      c2.NR_TELEFONE as TEL_EMPRESA,
      c.NR_TELEFONE as TEL_FUNC, 
      c2.TX_EMAIL as EMAIL_EMPRESA,
      c.NM_CLIENTE as NM_FUNC,
      c.NR_DOCUMENTO as DOC_FUNC
    from ITEM_PEDIDO ip 
    left join TIPO_ITEM_PEDIDO tip on ip.ID_PRODUTO = tip.CD_TIPO_ITEM_PEDIDO
    left join CLIENTE c on ip.CD_CLIENTE = c.CD_CLIENTE
    left join PEDIDO p on ip.NR_PEDIDO = p.NR_PEDIDO
    left join CLIENTE c2 on p.CD_CLIENTE = c2.CD_CLIENTE
    where ip.NR_RASTREAMENTO in ({placeholders})
    """

    cursor.execute(query, lista_rastreios)
    dados = cursor.fetchall()

    cursor.close()
    conn.close()

    return pd.DataFrame(dados)


# ==================================================
# CONSULTA 2 — BANCO POSTGRESQL (MIDIA)
# ==================================================
def consulta_banco_b(lista_rastreios):
    conn = conectar_m_postgres()
    cursor = conn.cursor()

    placeholders = ",".join(["%s"] * len(lista_rastreios))

    query = f"""
        select m.id, sm.descricao
        from midia m
        left join midia_cliente mc on m.id = mc.id_midia
        left join status_midia sm on sm.id = m.id_status_midia
        where m.id in ({placeholders})
    """

    cursor.execute(query, lista_rastreios)
    colunas = [desc[0] for desc in cursor.description]
    dados = cursor.fetchall()

    cursor.close()
    conn.close()

    return pd.DataFrame(dados, columns=colunas)


# ==================================================
# PROC FINAL — CONSOLIDAR POR ID_MIDIA
# ==================================================
def proc_consolidacao(df_midia):
    if df_midia.empty:
        return df_midia

    # Ordenar pelo id ou data se houver
    df_midia = df_midia.sort_values(by=["id"]) 

    # Remover duplicados do ID
    df_midia = df_midia.drop_duplicates(subset=["id"], keep="first")

    return df_midia


# ==================================================
# EXECUÇÃO FINAL DA DEVOLUÇÃO
# ==================================================
def executar_devolucao(lista_dados):
    if not lista_dados:
        raise ValueError("Lista vazia para devolução")

    # 1. Consulta MySQL usando os rastreios da planilha (Ex: '210469...VT')
    df_a = consulta_banco_a(lista_dados)

    if df_a.empty:
        return df_a

    # 2. EXTRAÇÃO DOS IDs: Pegamos os IDs que o MySQL nos deu
    # O MySQL retornou a coluna ID_MIDIA. Vamos usá-la para consultar o Postgres.
    lista_ids_para_postgres = df_a['ID_MIDIA'].dropna().unique().tolist()

    if not lista_ids_para_postgres:
        # Se não achou nenhum ID_MIDIA, retorna só o que veio do MySQL
        return df_a

    # 3. Consulta PostgreSQL usando os IDs (que são os UUIDs que o banco espera)
    df_b = consulta_banco_b(lista_ids_para_postgres)

    # 4. PROC FINAL (Deduplicação)
    df_b_proc = proc_consolidacao(df_b)

    # 5. Consolidação final (Merge pelo ID)
    df_final = df_a.merge(
        df_b_proc,
        left_on="ID_MIDIA", # Chave no MySQL
        right_on="id",       # Chave no Postgres (o UUID)
        how="left"
    )
    df_final = df_final.drop(columns=['id'])
    return df_final

