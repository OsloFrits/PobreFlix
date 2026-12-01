# 🎬 PobreFlix

**Membros:** Ana Clara Duarte, Eduardo H. Cardoso, Paulo Rafael

**Dataset:** filmes-series-netflix.csv — [Netflix Movies and TV Shows (Kaggle)](https://www.kaggle.com/datasets/shivamb/netflix-shows)

**App publicado:** https://...streamlit.app

Dashboard em Python e Streamlit para explorar filmes e séries da Netflix.

## Funcionalidades

- [x] Leitura do CSV
- [x] Conversão das colunas (tipo, duração, ano, data e gêneros)
- [x] Métricas: total de títulos, filmes/séries, duração média e filme mais longo
- [x] Classificação em faixas de duração
- [x] Tabela com nomes de coluna legíveis
- [x] Busca por título (sem diferenciar maiúsculas)
- [x] Filtro por gênero e tipo, com opção "Todos"
- [x] Busca e filtros funcionando juntos
- [x] Mensagem quando nenhum título é encontrado
- [x] Código organizado em funções e módulos
- [x] App publicado no Streamlit Community Cloud
- https://trabalhom2.streamlit.app/
## Funcionalidade extra

**Minha lista:** na barra lateral, marque um título como *Planejo assistir*, *Assistindo* ou *Assistido*. O status aparece na tabela e a barra lateral conta quantos títulos há em cada um. Feita no módulo `status.py`, com a lista guardada no `st.session_state`.

**Sortear:** sorteia um título entre os resultados da busca e dos filtros.

## Como rodar

```
pip install -r requirements.txt
streamlit run app.py
```


## Trabalho M3

**Membros no M3:** Ana Clara Duarte, Eduardo H. Cardoso, Paulo Rafael

### O que mudou no app

- **Minha lista salva em arquivo (CRUD):** a lista da barra lateral agora fica no `minha_lista.csv`. Dá para **adicionar** um título (modo `"a"`), **ver** a lista e os contadores (leitura, tratando o arquivo que ainda não existe), **editar** o status e escrever um comentário (`.update()` + regravação com `"w"`) e **remover** (`del`). A lista continua lá depois de atualizar a página.
- **Ordenar por:** título, mais recentes, mais antigos, filmes mais longos ou séries com mais temporadas (`sorted` com `lambda`).
- **Filtro de duração dos filmes:** um slider com a menor e a maior duração do catálogo (`calcular_faixa_duracao` devolve uma tupla `menor, maior`).
- **Gêneros para explorar:** mostra quantos gêneros a sua lista cobre e quais ainda faltam (`set()`, `.add()` e a diferença `todos - na_lista`).
- **Sorteio em 1.5x:** o título sorteado mostra quanto tempo leva em velocidade 1.5x, usando `.copy()` para não alterar o original.
- Filtros reescritos com **list comprehension** e listas de gêneros/tipos montadas com **set**.

### Onde está cada conceito

| Conceito | Onde | Por quê |
|---|---|---|
| `.items()`, `.keys()`, `.values()` | `status.py`: `gravar_lista`, `montar_tabela_lista`, `contar_por_status`; `app.py`: selectbox de edição | Percorrer a lista precisando da chave e do valor, só do valor (contar) ou só das chaves (opções do selectbox) |
| `.update()` e `del` | `status.atualizar_item` e `status.remover_da_lista` | Editar status/comentário e remover um título da lista |
| `.copy()` | `app.aplicar_velocidade` | Calcular a duração em 1.5x sem mudar o título original usado na tabela e nas métricas |
| CRUD em arquivo | `status.py` | A lista precisa sobreviver às re-execuções do Streamlit |
| List comprehension | `buscar_por_titulo`, `filtrar_por_genero`, `filtrar_por_tipo`, `filtrar_por_duracao`, `calcular_faixa_duracao` | Filtros são o padrão "lista vazia + for + if + append" |
| Tupla | `calcular_faixa_duracao` → `menor, maior = ...` | Devolver dois valores que andam juntos para o slider |
| Set | `listar_generos`, `listar_tipos`, `generos_da_lista`, `todos - na_lista` | Valores sem repetição e descobrir o que falta na lista |
| `sorted` + `lambda` | `ordenar_titulos` | Ordenar os dicionários por um campo escolhido |

### Bônus POO

Classe `Titulo` em `modelos.py`, com `__init__` (guarda os dados do título como atributos), os métodos `faixa()` e `generos_texto()` e o `__str__`. É usada no sorteio (`mostrar_sorteio`): em vez de montar o texto juntando várias chaves do dicionário, o objeto sabe se descrever (`str(objeto)`), se classificar (`objeto.faixa()`) e listar os gêneros (`objeto.generos_texto()`), deixando dados e comportamento no mesmo lugar.
