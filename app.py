"""PobreFlix: dashboard de filmes e séries da Netflix (app Streamlit)."""

import random

import streamlit as st

import dados
import modelos
import status

# Classificação em faixas

def classificar_duracao(titulo):
    """Classifica um título em uma faixa de duração.

    Filmes usam os minutos e séries usam a quantidade de temporadas.
    """
    if titulo["tipo"] == "Filme":
        if titulo["minutos"] < 90:
            return "Filme curto"
        elif titulo["minutos"] <= 120:
            return "Filme médio"
        else:
            return "Filme longo"
    else:
        if titulo["temporadas"] == 1:
            return "Minissérie"
        elif titulo["temporadas"] <= 3:
            return "Série média"
        else:
            return "Série longa"

# Tabela

def montar_tabela(titulos, minha_lista):
    """Prepara as linhas que aparecem na tabela, com nomes de coluna amigáveis.

    A coluna "Minha lista" mostra o status que a pessoa deu para o título.
    """
    tabela = []
    for titulo in titulos:
        if titulo["tipo"] == "Filme":
            duracao = f"{titulo['minutos']} min"
        elif titulo["temporadas"] == 1:
            duracao = "1 temporada"
        else:
            duracao = f"{titulo['temporadas']} temporadas"

        linha = {
            "Título": titulo["titulo"],
            "Minha lista": status.buscar_status(minha_lista, titulo["titulo"]),
            "Tipo": titulo["tipo"],
            "Ano": titulo["ano"],
            "Duração": duracao,
            "Faixa": classificar_duracao(titulo),
            "Classificação": titulo["classificacao"],
            "País": titulo["pais"],
            "Gêneros": ", ".join(titulo["generos"]),
            "Adicionado em": titulo["data_adicao"],
        }
        tabela.append(linha)
    return tabela

# Busca e filtros

ORDENS = ["Título (A-Z)", "Mais recentes", "Mais antigos", "Filmes mais longos", "Séries com mais temporadas"]


def buscar_por_titulo(titulos, busca):
    """Devolve só os títulos que contêm o texto buscado (sem diferenciar maiúsculas)."""
    busca = busca.lower().strip()
    return [titulo for titulo in titulos if busca in titulo["titulo"].lower()]


def listar_generos(titulos):
    """Devolve os gêneros que aparecem nos dados, sem repetição e em ordem alfabética.

    O set não guarda repetidos, então não precisa testar "if genero not in ...".
    """
    generos = set()
    for titulo in titulos:
        for genero in titulo["generos"]:
            generos.add(genero)
    return sorted(generos)


def filtrar_por_genero(titulos, genero):
    """Devolve só os títulos do gênero escolhido. Com "Todos", devolve todos."""
    if genero == "Todos":
        return titulos
    return [titulo for titulo in titulos if genero in titulo["generos"]]


def listar_tipos(titulos):
    """Devolve os tipos que aparecem nos dados ("Filme", "Série"), sem repetição."""
    tipos = set()
    for titulo in titulos:
        tipos.add(titulo["tipo"])
    return sorted(tipos)


def filtrar_por_tipo(titulos, tipo):
    """Devolve só os títulos do tipo escolhido. Com "Todos", devolve todos."""
    if tipo == "Todos":
        return titulos
    return [titulo for titulo in titulos if titulo["tipo"] == tipo]


def calcular_faixa_duracao(titulos):
    """Devolve a menor e a maior duração dos filmes, em uma tupla: (menor, maior)."""
    minutos = [titulo["minutos"] for titulo in titulos if titulo["tipo"] == "Filme" and titulo["minutos"] > 0]
    menor = minutos[0]
    maior = minutos[0]
    for valor in minutos:
        if valor < menor:
            menor = valor
        if valor > maior:
            maior = valor
    return menor, maior


def filtrar_por_duracao(titulos, minimo, maximo):
    """Mantém os filmes com duração entre mínimo e máximo. Séries não são afetadas."""
    return [titulo for titulo in titulos
            if titulo["tipo"] == "Série" or minimo <= titulo["minutos"] <= maximo]


def ordenar_titulos(titulos, ordem):
    """Devolve uma NOVA lista com os títulos na ordem escolhida (sorted + lambda)."""
    if ordem == "Mais recentes":
        return sorted(titulos, key=lambda titulo: titulo["ano"], reverse=True)
    elif ordem == "Mais antigos":
        return sorted(titulos, key=lambda titulo: titulo["ano"])
    elif ordem == "Filmes mais longos":
        return sorted(titulos, key=lambda titulo: titulo["minutos"], reverse=True)
    elif ordem == "Séries com mais temporadas":
        return sorted(titulos, key=lambda titulo: titulo["temporadas"], reverse=True)
    else:
        return sorted(titulos, key=lambda titulo: titulo["titulo"].lower())

# Funcionalidade extra: sortear o que assistir

def sortear_titulo(titulos):
    """Escolhe um título aleatório da lista (ou None se a lista estiver vazia)."""
    if len(titulos) == 0:
        return None
    return random.choice(titulos)

def aplicar_velocidade(titulo, velocidade):
    """Devolve uma CÓPIA do título com a duração em outra velocidade (ex.: 1.5x).

    Sem o .copy(), a mudança iria para o título original, e a tabela e as
    métricas passariam a mostrar a duração errada.
    """
    acelerado = titulo.copy()
    acelerado["minutos"] = round(titulo["minutos"] / velocidade)
    return acelerado

def mostrar_sorteio(encontrados):
    """Mostra o botão de sorteio e o título sorteado entre os resultados atuais."""
    st.subheader("🎲 Não sabe o que assistir?")
    st.caption("Sorteia um título entre os resultados da busca e dos filtros acima.")

    if st.button("Sortear um título"):
        sorteado = sortear_titulo(encontrados)
        if sorteado is None:
            st.warning("Não há títulos para sortear com esses filtros.")
            return

        objeto = modelos.criar_titulo(sorteado)      # Bônus POO
        st.success(f"**{objeto}**")
        st.write(f"**Faixa:** {objeto.faixa()}  ·  "
                 f"**Classificação:** {objeto.classificacao}  ·  "
                 f"**País:** {objeto.pais}")
        st.write(f"**Gêneros:** {objeto.generos_texto()}")

        if sorteado["tipo"] == "Filme":
            acelerado = aplicar_velocidade(sorteado, 1.5)
            col1, col2 = st.columns(2)
            col1.metric("Duração normal", f"{sorteado['minutos']} min")
            col2.metric("Assistindo em 1.5x", f"{acelerado['minutos']} min")

# Gêneros que faltam na Minha lista (sets)

def generos_da_lista(minha_lista, titulos):
    """Devolve o conjunto dos gêneros dos títulos que estão na Minha lista."""
    generos = set()
    for titulo in titulos:
        if titulo["titulo"] in minha_lista:
            for genero in titulo["generos"]:
                generos.add(genero)
    return generos

def mostrar_generos_faltando(titulos, minha_lista):
    """Mostra quantos gêneros a Minha lista cobre e quais ainda faltam explorar."""
    st.subheader("🧭 Gêneros para explorar")
    todos = set(listar_generos(titulos))
    na_lista = generos_da_lista(minha_lista, titulos)
    faltam = todos - na_lista        # diferença: está no catálogo, mas não na lista

    st.caption(f"Sua lista cobre {len(na_lista)} dos {len(todos)} gêneros do catálogo.")
    with st.expander(f"{len(faltam)} gêneros ainda fora da sua lista"):
        st.write(sorted(faltam))

# Funcionalidade extra: Minha lista (Planejo assistir / Assistindo / Assistido)

def encontrar_titulo(titulos, nome):
    """Devolve o primeiro título com esse nome (ou None)."""
    for titulo in titulos:
        if titulo["titulo"] == nome:
            return titulo
    return None

def mostrar_minha_lista(encontrados, minha_lista):
    """Desenha a "Minha lista" na barra lateral: adicionar, editar e remover.

    Tudo é salvo no arquivo minha_lista.csv (CRUD), então a lista continua
    lá depois de atualizar a página.
    """
    barra = st.sidebar
    barra.header("📋 Minha lista")

    # CREATE: adicionar um título (só os que passaram pela busca e filtros)
    barra.subheader("Adicionar título")
    if len(encontrados) == 0:
        barra.info("Nenhum título nos resultados para adicionar.")
    else:
        nomes = []
        for titulo in encontrados:
            nomes.append(titulo["titulo"])

        escolhido = barra.selectbox("Título", nomes, key="adicionar_titulo")
        status_escolhido = barra.radio("Status", status.OPCOES_STATUS, key="adicionar_status")
        if barra.button("➕ Adicionar na lista"):
            if escolhido in minha_lista:
                barra.warning("Esse título já está na lista. Edite o status abaixo.")
            else:
                status.adicionar_na_lista(encontrar_titulo(encontrados, escolhido), status_escolhido)
                st.rerun()   # lê o arquivo de novo para mostrar o título novo

    # READ: contadores e tabela
    barra.divider()
    col1, col2, col3 = barra.columns(3)
    col1.metric("📌 Planejo", status.contar_por_status(minha_lista, status.PLANEJO))
    col2.metric("▶️ Vendo", status.contar_por_status(minha_lista, status.ASSISTINDO))
    col3.metric("✅ Visto", status.contar_por_status(minha_lista, status.ASSISTIDO))

    if len(minha_lista) == 0:
        barra.caption("Sua lista está vazia.")
        return

    barra.subheader("Na sua lista")
    barra.dataframe(status.montar_tabela_lista(minha_lista), hide_index=True)

    # UPDATE e DELETE: as opções vêm das próprias chaves do dicionário
    barra.subheader("Editar / remover")
    titulo_editar = barra.selectbox("Escolha um título da lista",
                                    list(minha_lista.keys()), key="editar_titulo")
    item = minha_lista[titulo_editar]

    novo_status = barra.selectbox("Novo status", status.OPCOES_STATUS,
                                  index=status.OPCOES_STATUS.index(item["status"]),
                                  key=f"status_{titulo_editar}")
    comentario = barra.text_input("Comentário", item["comentario"], key=f"comentario_{titulo_editar}")

    col_salvar, col_remover = barra.columns(2)
    if col_salvar.button("💾 Salvar"):
        status.atualizar_item(minha_lista, titulo_editar, novo_status, comentario)
        st.rerun()
    if col_remover.button("🗑️ Remover"):
        status.remover_da_lista(minha_lista, titulo_editar)
        st.rerun()

# Página

def main():
    st.set_page_config(page_title="PobreFlix", page_icon="🎬", layout="wide")
    st.title("🎬 PobreFlix")
    st.caption("Filmes e séries da Netflix")

    titulos = dados.carregar_titulos()
    if len(titulos) == 0:
        st.error("Não foi possível carregar os títulos.")
        return

    # Métricas
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total de títulos", len(titulos))
    col2.metric("Filmes / Séries",
                f"{dados.contar_por_tipo(titulos, 'Filme')} / {dados.contar_por_tipo(titulos, 'Série')}")

    media = dados.calcular_duracao_media_filmes(titulos)
    col3.metric("Duração média dos filmes", f"{media:.0f} min")

    mais_longo = dados.encontrar_filme_mais_longo(titulos)
    col4.metric("Filme mais longo", f"{mais_longo['minutos']} min")
    col4.caption(mais_longo["titulo"])

    # Busca e filtros (funcionam juntos)
    col_busca, col_tipo, col_genero, col_ordem = st.columns([2, 1, 1, 1])
    busca = col_busca.text_input("🔎 Buscar pelo título")
    tipo = col_tipo.selectbox("Tipo", ["Todos"] + listar_tipos(titulos))
    genero = col_genero.selectbox("Gênero", ["Todos"] + listar_generos(titulos))
    ordem = col_ordem.selectbox("Ordenar por", ORDENS)

    menor, maior = calcular_faixa_duracao(titulos)
    minimo, maximo = st.slider("⏱️ Duração dos filmes (min)", menor, maior, (menor, maior))

    encontrados = filtrar_por_tipo(titulos, tipo)
    encontrados = filtrar_por_genero(encontrados, genero)
    encontrados = buscar_por_titulo(encontrados, busca)
    encontrados = filtrar_por_duracao(encontrados, minimo, maximo)
    encontrados = ordenar_titulos(encontrados, ordem)

    # A barra lateral vem antes da tabela para a tabela já mostrar o status novo
    minha_lista = status.carregar_lista()
    mostrar_minha_lista(encontrados, minha_lista)

    if len(encontrados) == 0:
        st.warning("Nenhum título encontrado.")
    else:
        st.write(f"Títulos encontrados: {len(encontrados)}")
        st.dataframe(montar_tabela(encontrados, minha_lista))

    mostrar_sorteio(encontrados)

    st.divider()
    mostrar_generos_faltando(titulos, minha_lista)


if __name__ == "__main__":
    main()