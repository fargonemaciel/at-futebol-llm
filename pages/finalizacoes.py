import streamlit as st
import matplotlib.pyplot as plt

from mplsoccer import Pitch
from utils.dados import carregar_eventos

match_id = st.session_state["match_id"]
eventos = carregar_eventos(match_id)
chutes = eventos[eventos["type"] == "Shot"].copy()

st.title("🥅 Análise de Finalizações")
st.write(f"Partida: **{st.session_state['match_name']}**")

equipes = chutes["team"].dropna().unique().tolist()
equipe_selecionada = st.selectbox("Equipe:", equipes)

chutes_equipe = chutes[chutes["team"] == equipe_selecionada].copy()

jogadores = chutes_equipe["player"].dropna().unique().tolist()

opcoes_jogadores = ["Todos"] + jogadores
jogador_selecionado = st.selectbox("Jogador:", opcoes_jogadores)

chutes_filtrados = chutes_equipe.copy()
if jogador_selecionado != "Todos":
    chutes_filtrados = chutes_filtrados[
        chutes_filtrados["player"] == jogador_selecionado
    ]

total_chutes = len(chutes_filtrados)
gols = len(chutes_filtrados[chutes_filtrados["shot_outcome"] == "Goal"])
xg_total = chutes_filtrados["shot_statsbomb_xg"].sum()

taxa_conversao = (gols / total_chutes) * 100 if total_chutes > 0 else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Chutes", total_chutes)
c2.metric("Gols", gols)
c3.metric("xG total", f"{xg_total:.2f}")
c4.metric("Taxa de conversão", f"{taxa_conversao:.1f}%")

pitch = Pitch(pitch_type="statsbomb", pitch_color="#000000", line_color="white")
fig, ax = pitch.draw(figsize=(10, 7))

for _, chute in chutes_filtrados.iterrows():
    localizacao = chute["location"]
    if isinstance(localizacao, list):
        x = localizacao[0]
        y = localizacao[1]
        xg = chute["shot_statsbomb_xg"]
        resultado = chute["shot_outcome"]
        tamanho = 100 + (xg * 700)

        if resultado == "Goal":
            pitch.scatter(x, y, ax=ax, s=tamanho, color="green", edgecolor="black")
        else:
            pitch.scatter(
                x, y, ax=ax, s=tamanho, color="red", edgecolor="black", alpha=0.6
            )

ax.set_title(f"Mapa de finalizações - {equipe_selecionada}")
st.pyplot(fig)

st.caption("""O tamanho dos pontos representa o xG da finalização.
Pontos maiores indicam chances com maior probabilidade estimada de resultar em gol.""")
