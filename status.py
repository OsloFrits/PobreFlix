"""Minha lista: os títulos que a pessoa marcou, salvos no arquivo minha_lista.csv.

O arquivo guarda os dados entre um clique e outro (e depois de fechar o app).
Na memória, a lista é um dicionário com o título como chave:

    {
        "3%":  {"tipo": "Série", "ano": 2020, "status": "Assistindo", "comentario": ""},
        "122": {"tipo": "Filme", "ano": 2019, "status": "Assistido",  "comentario": "Medo!"},
    }
"""

import csv
from pathlib import Path

PASTA = Path(__file__).parent
CAMINHO_LISTA = PASTA / "minha_lista.csv"
CAMPOS_LISTA = ["titulo", "tipo", "ano", "status", "comentario"]

PLANEJO = "Planejo assistir"
ASSISTINDO = "Assistindo"
ASSISTIDO = "Assistido"
OPCOES_STATUS = (PLANEJO, ASSISTINDO, ASSISTIDO)

# CRUD no arquivo

def carregar_lista():
    """READ: lê o arquivo e devolve o dicionário {titulo: dados do item}.

    Se o arquivo ainda não existe (ninguém salvou nada), devolve {}.
    """
    minha_lista = {}
    try:
        with open(CAMINHO_LISTA, "r", encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            for linha in leitor:
                minha_lista[linha["titulo"]] = {
                    "tipo": linha["tipo"],
                    "ano": int(linha["ano"]),
                    "status": linha["status"],
                    "comentario": linha["comentario"],
                }
    except FileNotFoundError:
        pass   # Ainda não há lista salva: não é um erro
    return minha_lista

def adicionar_na_lista(titulo, status_escolhido):
    """CREATE: acrescenta um título no fim do arquivo (modo "a").

    O cabeçalho só é escrito quando o arquivo ainda não existe.
    """
    if status_escolhido not in OPCOES_STATUS:
        raise ValueError(f"Status inválido: {status_escolhido}")

    arquivo_ja_existia = CAMINHO_LISTA.exists()
    with open(CAMINHO_LISTA, "a", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS_LISTA)
        if not arquivo_ja_existia:
            escritor.writeheader()
        escritor.writerow({
            "titulo": titulo["titulo"],
            "tipo": titulo["tipo"],
            "ano": titulo["ano"],
            "status": status_escolhido,
            "comentario": "",
        })

def gravar_lista(minha_lista):
    """Reescreve o arquivo inteiro com o dicionário (modo "w").

    Usado depois de alterar (.update) ou remover (del) na memória.
    """
    with open(CAMINHO_LISTA, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS_LISTA)
        escritor.writeheader()
        for titulo, item in minha_lista.items():
            escritor.writerow({
                "titulo": titulo,
                "tipo": item["tipo"],
                "ano": item["ano"],
                "status": item["status"],
                "comentario": item["comentario"],
            })

def atualizar_item(minha_lista, titulo, status_escolhido, comentario):
    """UPDATE: troca o status e o comentário de um título e grava o arquivo."""
    minha_lista[titulo].update({"status": status_escolhido, "comentario": comentario})
    gravar_lista(minha_lista)

def remover_da_lista(minha_lista, titulo):
    """DELETE: apaga o título do dicionário e grava o arquivo."""
    del minha_lista[titulo]
    gravar_lista(minha_lista)

# Consultas

def buscar_status(minha_lista, titulo):
    """Retorna o status do título, ou "" (vazio) se ele não estiver na lista."""
    if titulo in minha_lista:
        return minha_lista[titulo]["status"]
    return ""

def contar_por_status(minha_lista, status_escolhido):
    """Conta quantos títulos estão no status informado (só precisa dos valores)."""
    contador = 0
    for item in minha_lista.values():
        if item["status"] == status_escolhido:
            contador += 1
    return contador

def montar_tabela_lista(minha_lista):
    """Converte a lista em linhas para o st.dataframe (precisa da chave e do valor)."""
    tabela = []
    for titulo, item in minha_lista.items():
        tabela.append({
            "Título": titulo,
            "Tipo": item["tipo"],
            "Status": item["status"],
            "Comentário": item["comentario"],
        })
    return tabela
