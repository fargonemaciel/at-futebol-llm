import streamlit as st
from requests.exceptions import RequestException

from utils.dados import carregar_eventos
from utils.perfis import criar_perfis_jogadores


st.title("Perfil dos jogadores")

if "match_id" not in st.session_state:
    st.info("Selecione uma partida para consultar os jogadores.")
    st.stop()

partida_id = st.session_state["match_id"]

st.caption(f"ID da partida: {partida_id}")

try:
    eventos = carregar_eventos(partida_id)
    perfis = criar_perfis_jogadores(eventos)

except (RequestException, ValueError):
    st.error("Não foi possível carregar os perfis dessa partida.")
    st.stop()

if perfis.empty:
    st.warning("Nenhum perfil disponível para essa partida.")
    st.stop()

equipe = st.selectbox(
    "Equipe",
    options=sorted(perfis["equipe"].unique().tolist()),
)

perfis_equipe = perfis.loc[perfis["equipe"].eq(equipe)]

jogador = st.selectbox(
    "Jogador",
    options=sorted(perfis_equipe["jogador"].tolist()),
)

perfil = perfis_equipe.loc[perfis_equipe["jogador"].eq(jogador)].iloc[0]

st.subheader(jogador)
st.write(f"Equipe: {equipe}")

coluna1, coluna2, coluna3, coluna4 = st.columns(4)

coluna1.metric("Passes tentados", int(perfil["passes"]))
coluna2.metric("Finalizações", int(perfil["finalizacoes"]))
coluna3.metric("Desarmes", int(perfil["desarmes"]))
coluna4.metric(
    "Minutos jogados",
    f"{perfil['minutos_jogados']:.2f}",
)

st.caption(
    "Minutos decimais, incluindo acréscimos e excluindo os intervalos. "
    "Saídas temporárias continuam contando como participação. "
    "Desarmes correspondem aos eventos Duel do subtipo Tackle."
)

st.subheader("Jogadores da equipe")

st.dataframe(
    perfis_equipe[["jogador", "passes", "finalizacoes", "desarmes", "minutos_jogados"]],
    hide_index=True,
    use_container_width=True,
)

st.divider()
st.subheader("Comparação entre dois jogadores")

opcoes = list(
    perfis[["equipe", "jogador"]].itertuples(
        index=False,
        name=None,
    )
)

if len(opcoes) < 2:
    st.info("São necessários dois jogadores para realizar a comparação.")

else:

    def apresentar_jogador(opcao):
        equipe, jogador = opcao
        return f"{jogador} — {equipe}"

    coluna_a, coluna_b = st.columns(2)

    with coluna_a:
        escolha_a = st.selectbox(
            "Primeiro jogador",
            options=opcoes,
            format_func=apresentar_jogador,
            key="comparacao_jogador_a",
        )

    opcoes_b = [opcao for opcao in opcoes if opcao != escolha_a]

    with coluna_b:
        escolha_b = st.selectbox(
            "Segundo jogador",
            options=opcoes_b,
            format_func=apresentar_jogador,
            key="comparacao_jogador_b",
        )

    equipe_a, jogador_a = escolha_a
    equipe_b, jogador_b = escolha_b

    selecionados = perfis.loc[
        (perfis["equipe"].eq(equipe_a) & perfis["jogador"].eq(jogador_a))
        | (perfis["equipe"].eq(equipe_b) & perfis["jogador"].eq(jogador_b))
    ].copy()

    selecionados["identificacao"] = (
        selecionados["jogador"] + " — " + selecionados["equipe"]
    )

    tabela_comparacao = selecionados.set_index("identificacao")[
        ["passes", "finalizacoes", "desarmes", "minutos_jogados"]
    ].rename(
        columns={
            "passes": "Passes tentados",
            "finalizacoes": "Finalizações",
            "desarmes": "Desarmes",
            "minutos_jogados": "Minutos jogados",
        }
    )

    st.dataframe(
        tabela_comparacao,
        use_container_width=True,
    )

    indicador = st.selectbox(
        "Estatística do gráfico",
        options=tabela_comparacao.columns.tolist(),
        key="indicador_comparacao",
    )

    st.bar_chart(
        tabela_comparacao[[indicador]],
        use_container_width=True,
    )

    st.caption(
        "Valores totais da partida, incluindo a prorrogação. "
        "Os jogadores podem ter atuado por tempos diferentes. "
        "Uma contagem maior, isoladamente, não determina "
        "quem teve melhor desempenho."
    )
