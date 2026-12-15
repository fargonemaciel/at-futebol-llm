import streamlit as st

from utils.dados import carregar_competicoes, carregar_partidas

competicoes = carregar_competicoes()

st.sidebar.header("Filtros")

# Competições
catalogo_competicoes = competicoes[
    ["competition_id", "country_name", "competition_name"]
].drop_duplicates()
catalogo_competicoes["Competicao"] = (
    catalogo_competicoes["country_name"]
    + " - "
    + catalogo_competicoes["competition_name"]
)
catalogo_competicoes = catalogo_competicoes.sort_values("Competicao")

competicao_selecionada = st.sidebar.selectbox(
    "Competicao:", catalogo_competicoes["Competicao"]
)
linha_competicao = catalogo_competicoes[
    catalogo_competicoes["Competicao"] == competicao_selecionada
].iloc[0]

competition_id = linha_competicao["competition_id"]

# Temporadas
temporadas = competicoes[competicoes["competition_id"] == competition_id][
    ["season_id", "season_name"]
].drop_duplicates()
temporada_selecionada = st.sidebar.selectbox("Temporada:", temporadas["season_name"])
linha_temporada = temporadas[temporadas["season_name"] == temporada_selecionada].iloc[0]

season_id = linha_temporada["season_id"]

# Partidas
partidas = carregar_partidas(competition_id, season_id)
partidas_opcoes = partidas.copy()

if partidas_opcoes.empty:
    st.sidebar.warning("Nenhuma partida disponível nesses filtros.")
    st.stop()

partidas_opcoes["Partida"] = (
    partidas_opcoes["match_date"].astype(str)
    + " - "
    + partidas_opcoes["home_team"]
    + " x "
    + partidas_opcoes["away_team"]
)

descricoes = partidas_opcoes.set_index("match_id")["Partida"].to_dict()

ids_disponiveis = [
    int(partida_id) for partida_id in partidas_opcoes["match_id"].tolist()
]

match_id = st.sidebar.selectbox(
    "Partida por ID:",
    options=ids_disponiveis,
    format_func=lambda partida_id: f"ID {partida_id} | {descricoes[partida_id]}",
)

linha_partida = partidas_opcoes.loc[partidas_opcoes["match_id"].eq(match_id)].iloc[0]

partida_selecionada = linha_partida["Partida"]

st.sidebar.caption("IDs disponíveis para a competição e temporada selecionadas.")

# Session State

st.session_state["competition_id"] = competition_id
st.session_state["season_id"] = season_id
st.session_state["match_id"] = match_id
st.session_state["match_name"] = partida_selecionada
st.session_state["competition_name"] = competicao_selecionada
st.session_state["season_name"] = temporada_selecionada

st.session_state["home_team"] = linha_partida["home_team"]
st.session_state["away_team"] = linha_partida["away_team"]
st.session_state["home_score"] = linha_partida["home_score"]
st.session_state["away_score"] = linha_partida["away_score"]
st.session_state["match_date"] = linha_partida["match_date"]
st.session_state["competition_stage"] = linha_partida["competition_stage"]

inicio = st.Page("pages/inicio.py", title="Início", icon="⚽")

visao_geral = st.Page("pages/visao_geral.py", title="Visão Geral", icon="📊")

passes = st.Page("pages/passes.py", title="Passes", icon="🔃")

finalizacoes = st.Page("pages/finalizacoes.py", title="Finalizações", icon="🥅")

eventos = st.Page("pages/eventos.py", title="Eventos", icon="📅")

perfis_jogadores = st.Page(
    "pages/perfis_jogadores.py", title="Perfis dos Jogadores", icon="👤"
)

textos_partida = st.Page(
    "pages/textos_partida.py",
    title="Textos da Partida",
    icon="📝",
)

assistente = st.Page(
    "pages/assistente.py",
    title="Assistente da Partida",
    icon="💬",
)

pg = st.navigation(
    [
        inicio,
        visao_geral,
        passes,
        finalizacoes,
        eventos,
        perfis_jogadores,
        textos_partida,
        assistente,
    ]
)

pg.run()
