import streamlit as st
from statsbombpy import sb
from utils.consulta_statsbomb import consultar_eventos_partida


@st.cache_data
def carregar_competicoes():
    return sb.competitions()


@st.cache_data
def carregar_partidas(competition_id, season_id):
    return sb.matches(
        competition_id=competition_id,
        season_id=season_id,
    )


@st.cache_data
def carregar_eventos(match_id):
    return consultar_eventos_partida(match_id)
