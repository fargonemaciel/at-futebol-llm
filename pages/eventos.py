import streamlit as st

from utils.dados import carregar_eventos
from utils.eventos import selecionar_eventos_principais

match_id = st.session_state["match_id"]

st.title("📅 Eventos da Partida")
st.write(f"Partida: **{st.session_state['match_name']}**")

barra = st.progress(0, "Carregando eventos...")

with st.spinner("Carregando os eventos da partida...", show_time=True):
    eventos = carregar_eventos(match_id)

barra.progress(50, "Preparando os filtros...")

tipos_evento = eventos["type"].dropna().unique().tolist()
tipos_evento = sorted(tipos_evento)
opcoes_evento = ["Todos"] + tipos_evento

jogadores = eventos["player"].dropna().unique().tolist()
jogadores = sorted(jogadores)
opcoes_jogadores = ["Todos"] + jogadores

minuto_maximo = int(eventos["minute"].max())

# Criação do Formulário

with st.form("formulario_eventos"):
    st.subheader("filtros dos eventos")

    c1, c2 = st.columns(2)
    with c1:
        tipo_selecionado = st.selectbox("Tipo de evento:", opcoes_evento)

    with c2:
        jogador_selecionado = st.selectbox("Jogador:", opcoes_jogadores)

    intervalo_minutos = st.slider(
        "Intervalo da partida:",
        min_value=0,
        max_value=minuto_maximo,
        value=(0, minuto_maximo),
    )

    quantidade_eventos = st.number_input(
        "Quantidade máxima de eventos para visualizar:",
        min_value=1,
        max_value=len(eventos),
        value=min(100, len(eventos)),
        step=10,
    )

    aplicar_filtros = st.form_submit_button("Aplicar filtros")

eventos_filtrados = eventos.copy()

if tipo_selecionado != "Todos":
    eventos_filtrados = eventos_filtrados[eventos_filtrados["type"] == tipo_selecionado]

if jogador_selecionado != "Todos":
    eventos_filtrados = eventos_filtrados[
        eventos_filtrados["player"] == jogador_selecionado
    ]

eventos_filtrados = eventos_filtrados[
    eventos_filtrados["minute"].between(intervalo_minutos[0], intervalo_minutos[1])
]

barra.progress(100, "Eventos processados!")

st.metric("Eventos encontrados", len(eventos_filtrados))
eventos_exibicao = eventos_filtrados.head(int(quantidade_eventos))

colunas_tabela = [
    "minute",
    "second",
    "team",
    "player",
    "type",
    "possession",
    "play_pattern",
    "location",
]

colunas_tabela = [
    coluna for coluna in colunas_tabela if coluna in eventos_exibicao.columns
]

st.subheader("Eventos filtrados")
st.dataframe(eventos_exibicao[colunas_tabela], hide_index=True)

arquivo_csv = eventos_filtrados.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "Baixar eventos filtrados em CSV",
    data=arquivo_csv,
    file_name="eventos_partida_filtrados.csv",
    mime="text/csv",
)

st.divider()
st.subheader("Gols, assistências e cartões")

eventos_principais = selecionar_eventos_principais(
    carregar_eventos(st.session_state["match_id"])
)

categorias = {
    "Todos": None,
    "Gols, incluindo gols contra": ["Gol", "Gol contra"],
    "Assistências para gol": ["Assistência para gol"],
    "Cartões": ["Cartão"],
}

filtro = st.selectbox(
    "Mostrar acontecimentos",
    options=list(categorias),
    key="filtro_eventos_principais",
)

categorias_selecionadas = categorias[filtro]

if categorias_selecionadas is not None:
    eventos_principais = eventos_principais.loc[
        eventos_principais["categoria"].isin(categorias_selecionadas)
    ]

if eventos_principais.empty:
    st.info("Nenhum acontecimento encontrado para esse filtro.")
else:
    tabela = eventos_principais.copy()

    nomes_periodos = {
        1: "Primeiro tempo",
        2: "Segundo tempo",
        3: "Primeiro tempo da prorrogação",
        4: "Segundo tempo da prorrogação",
    }

    nomes_cartoes = {
        "Yellow Card": "Amarelo",
        "Second Yellow": "Segundo amarelo — expulsão",
        "Red Card": "Vermelho direto",
        "": "",
    }

    tabela["periodo"] = tabela["periodo"].map(nomes_periodos)
    tabela["cartao"] = tabela["cartao"].replace(nomes_cartoes)

    st.dataframe(
        tabela.rename(
            columns={
                "periodo": "Etapa",
                "minuto": "Minuto",
                "segundo": "Segundo",
                "equipe": "Equipe",
                "jogador": "Jogador",
                "categoria": "Acontecimento",
                "cartao": "Cartão",
            }
        ),
        hide_index=True,
        use_container_width=True,
    )

st.caption(
    "Esta seção usa os eventos da partida inteira, incluindo a "
    "prorrogação e excluindo a disputa de pênaltis. "
    "Seus filtros são independentes da tabela de eventos brutos acima. "
    "Em gols contra, a equipe exibida é a que sofreu o gol."
)
