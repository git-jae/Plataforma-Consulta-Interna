from .leitura_excel import carregar_rastreios
from .leitura_excel import carregar_documentos
from .telemarketing import executar_telemarketing
from .devolucao import executar_devolucao
from .comercial import executar_comercial
from db.utils.auditoria_execucao import registrar_execucao


def executar_pipeline(categoria, arquivo_upload):
    
    registrar_execucao(categoria)
    print(f"Consulta executada, categoria: {categoria}")

    lista_rastreio = carregar_rastreios(arquivo_upload)
    lista_documentos = carregar_documentos(arquivo_upload)

    if not lista_rastreio and not lista_documentos:
        raise ValueError("Arquivo Excel sem dados válidos")

    if categoria == "telemarketing":
        df = executar_telemarketing(lista_rastreio)

    elif categoria == "devolucao":
        df = executar_devolucao(lista_rastreio)

    elif categoria == "comercial":
        df = executar_comercial(lista_documentos)

    else:
        raise ValueError("Categoria inválida")

    return df