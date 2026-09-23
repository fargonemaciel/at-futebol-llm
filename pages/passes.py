import streamlit as st
import matplotlib.pyplot as plt

from mplsoccer import Pitch
from utils.dados import carregar_eventos

match_id = st.session_state["match_id"]
eventos = carregar_eventos(match_id)
passes = eventos[eventos["type"] == "Pass"].copy()

st.title("🔃 Análise de Passes")
st.write(f"Partida: **{st.session_state['match_name']}**")

equipes = passes["team"].dropna().unique().tolist()
equipe_selecionada = st.selectbox("Equipe:", equipes)

passes_equipe = passes[passes["team"] == equipe_selecionada].copy()

jogadores = passes_equipe["player"].dropna().unique().tolist()

opcoes_jogadores = ["Todos"] + jogadores
jogador_selecionado = st.selectbox("Jogador:", opcoes_jogadores)

passes_filtrados = passes_equipe.copy()
if jogador_selecionado != "Todos":
    passes_filtrados = passes_filtrados[
        passes_filtrados["player"] == jogador_selecionado
    ]

somente_completos = st.checkbox("Somente completos")
if somente_completos:
    passes_filtrados = passes_filtrados[passes_filtrados["pass_outcome"].isna()]

total_passes = len(passes_filtrados)
passes_completos = len(passes_filtrados[passes_filtrados["pass_outcome"].isna()])
precisao = passes_completos / total_passes * 100 if total_passes > 0 else 0

c1, c2, c3 = st.columns(3)
c1.metric("Passes", total_passes)
c2.metric("Passes completos", passes_completos)
c3.metric("Precisão", f"{precisao:.1f}%")

pitch = Pitch(pitch_type="statsbomb", pitch_color="#5BB338", line_color="white")
fig, ax = pitch.draw(figsize=(10, 7))

for _, passe in passes_filtrados.iterrows():
    inicio = passe["location"]
    fim = passe["pass_end_location"]
    if isinstance(inicio, list) and isinstance(fim, list):
        pitch.arrows(
            inicio[0],
            inicio[1],
            fim[0],
            fim[1],
            ax=ax,
            width=1,
            headwidth=3,
            headlength=3,
        )
st.pyplot(fig)

st.subheader("Concentração dos passes")

passes_localizados = passes_filtrados[
    passes_filtrados["location"].apply(lambda local: isinstance(local, list))
].copy()

passes_localizados["x"] = passes_localizados["location"].apply(lambda local: local[0])
passes_localizados["y"] = passes_localizados["location"].apply(lambda local: local[1])

estatistica_posicional = pitch.bin_statistic(
    passes_localizados["x"], passes_localizados["y"], statistic="count", bins=(6, 4)
)

fig_heatmap, ax_heatmap = pitch.draw(figsize=(10, 7))

mapa_calor = pitch.heatmap(
    estatistica_posicional, ax=ax_heatmap, cmap="Reds", edgecolors="white"
)

fig_heatmap.colorbar(mapa_calor, ax=ax_heatmap, shrink=0.6)

ax_heatmap.set_title(f"Origem dos passes - {equipe_selecionada}")
st.pyplot(fig_heatmap)

st.caption("""As regiões mais intensas representam áreas com maior concetração
de origem dos passes considerando os filtros selecionados.""")
