import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

from utils.dados import carregar_eventos

match_id = st.session_state["match_id"]
home_team = st.session_state["home_team"]
away_team = st.session_state["away_team"]
home_score = st.session_state["home_score"]
away_score = st.session_state["away_score"]

st.title("📊 Visão Geral da Partida")
st.caption(f"ID da partida: {st.session_state['match_id']}")
st.write(
    f"""
    **{st.session_state["competition_name"]}**
    Temporada: **{st.session_state["season_name"]}**
    Fase: **{st.session_state["competition_stage"]}**
    """
)
st.header(f"{home_team} {home_score} x {away_team} {away_score}")

with st.spinner("Carregando os eventos da partida...", show_time=True):
    eventos = carregar_eventos(match_id)

passes = eventos[eventos["type"] == "Pass"].copy()
chutes = eventos[eventos["type"] == "Shot"].copy()

passes_completos = passes[passes["pass_outcome"].isna()].copy()

# Estatísticas por equipe
chutes_home = len(chutes[chutes["team"] == home_team])
chutes_away = len(chutes[chutes["team"] == away_team])

passes_home = len(passes[passes["team"] == home_team])
passes_away = len(passes[passes["team"] == away_team])

passes_completos_home = len(passes_completos[passes_completos["team"] == home_team])
passes_completos_away = len(passes_completos[passes_completos["team"] == away_team])

precisao_home = passes_completos_home / passes_home * 100 if passes_home > 0 else 0
precisao_away = passes_completos_away / passes_away * 100 if passes_away > 0 else 0

xg_home = chutes[chutes["team"] == home_team]["shot_statsbomb_xg"].sum()
xg_away = chutes[chutes["team"] == away_team]["shot_statsbomb_xg"].sum()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Gols", home_score + away_score)

c2.metric("Chutes", chutes_home + chutes_away)

c3.metric("Passes", passes_home + passes_away)

c4.metric("xG total", f"{xg_home + xg_away:.2f}")

passes_jogador = passes.groupby(["player", "team"]).size().reset_index(name="Passes")
chutes_jogador = chutes.groupby(["player", "team"]).size().reset_index(name="Chutes")

estatisticas_jogadores = passes_jogador.merge(
    chutes_jogador, on=["player", "team"], how="outer"
)

estatisticas_jogadores[["Passes", "Chutes"]] = estatisticas_jogadores[
    ["Passes", "Chutes"]
].fillna(0)

tab1, tab2, tab3 = st.tabs(
    ["Comparação das equipes", "Resumo estatístico", "Jogadores"]
)

with tab1:
    st.subheader("Comparação das equipes")
    estatisticas = pd.DataFrame(
        {
            "Indicador": [
                "Gols",
                "Chutes",
                "Passes",
                "Passes completos",
                "Precisão de passe (%)",
                "xG",
            ],
            home_team: [
                home_score,
                chutes_home,
                passes_home,
                passes_completos_home,
                round(precisao_home, 1),
                round(xg_home, 2),
            ],
            away_team: [
                away_score,
                chutes_away,
                passes_away,
                passes_completos_away,
                round(precisao_away, 1),
                round(xg_away, 2),
            ],
        }
    )

    st.dataframe(estatisticas, hide_index=True)

with tab2:
    st.subheader(home_team)
    c1, c2, c3 = st.columns(3)
    c1.metric("Chutes", chutes_home)

    c2.metric("Precisão de passe", f"{precisao_home:.1f}%")

    c3.metric("xG", f"{xg_home:.2f}")

    st.subheader(away_team)
    c1, c2, c3 = st.columns(3)
    c1.metric("Chutes", chutes_away)

    c2.metric("Precisão de passe", f"{precisao_away:.1f}%")

    c3.metric("xG", f"{xg_away:.2f}")

with tab3:
    st.subheader("Relação entre passes e finalizações")

    fig, ax = plt.subplots(figsize=(10, 6))

    sns.scatterplot(
        data=estatisticas_jogadores, x="Passes", y="Chutes", hue="team", s=100, ax=ax
    )

    ax.set_xlabel("Quantidade de passes")
    ax.set_ylabel("Quantidade de chutes")
    ax.set_title("Paricipação dos jogadores na construção e finalização")

    st.pyplot(fig)

    st.subheader("Comparação do xG das equipes")

    fig_xg, ax_xg = plt.subplots(figsize=(8, 5))

    equipes_grafico = [home_team, away_team]
    valores_xg = [xg_home, xg_away]

    ax_xg.bar(equipes_grafico, valores_xg)
    ax_xg.set_ylabel("xG")
    ax_xg.set_title("Gols esperados por equipe")

    st.pyplot(fig_xg)
