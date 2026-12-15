import streamlit as st


st.title("⚽ Futebol em dados e conversa")

st.write(
    "Explore os acontecimentos de uma partida, conheça os números "
    "dos jogadores e converse com um assistente para consultar "
    "estatísticas e fazer comparações."
)

if "match_id" in st.session_state:
    mandante = st.session_state["home_team"]
    visitante = st.session_state["away_team"]

    st.info(
        f"Partida selecionada: {mandante} × {visitante} "
        f"• ID {st.session_state['match_id']}"
    )

st.caption(
    "Escolha a competição, a temporada e a partida nos filtros da barra lateral."
)

with st.container(border=True):
    st.subheader("💬 Pergunte sobre a partida")

    st.write(
        "Descubra quem liderou as estatísticas, consulte acontecimentos "
        "por período ou compare dois jogadores em uma conversa."
    )

    coluna1, coluna2 = st.columns(2)

    with coluna1:
        st.markdown(
            "**Experimente perguntar**\n\n"
            "- Quem deu mais passes na partida?\n"
            "- Quem finalizou mais no primeiro tempo?"
        )

    with coluna2:
        st.markdown(
            "**Continue explorando**\n\n"
            "- Compare esses dois jogadores.\n"
            "- Quais cartões ocorreram no segundo tempo?"
        )

    if st.button(
        "Abrir o assistente da partida",
        type="primary",
        use_container_width=True,
    ):
        st.switch_page("pages/assistente.py")

st.subheader("Explore também")

paginas = [
    {
        "titulo": "📊 Visão geral",
        "descricao": ("Confira o placar, os indicadores e a comparação das equipes."),
        "arquivo": "pages/visao_geral.py",
        "botao": "Ver panorama",
    },
    {
        "titulo": "👤 Perfis dos jogadores",
        "descricao": (
            "Consulte passes, finalizações, desarmes e minutos. "
            "Compare dois jogadores em tabela e gráfico."
        ),
        "arquivo": "pages/perfis_jogadores.py",
        "botao": "Explorar jogadores",
    },
    {
        "titulo": "📝 Textos da partida",
        "descricao": (
            "Gere um resumo ou uma narração em estilo formal, humorístico ou técnico."
        ),
        "arquivo": "pages/textos_partida.py",
        "botao": "Gerar textos",
    },
    {
        "titulo": "🔃 Passes",
        "descricao": ("Explore os passes dos jogadores e sua distribuição no campo."),
        "arquivo": "pages/passes.py",
        "botao": "Analisar passes",
    },
    {
        "titulo": "🥅 Finalizações",
        "descricao": ("Observe as tentativas de gol, suas posições e o xG."),
        "arquivo": "pages/finalizacoes.py",
        "botao": "Analisar finalizações",
    },
    {
        "titulo": "📅 Eventos",
        "descricao": (
            "Filtre os registros da partida e consulte gols, assistências e cartões."
        ),
        "arquivo": "pages/eventos.py",
        "botao": "Consultar eventos",
    },
]

for inicio in range(0, len(paginas), 3):
    colunas = st.columns(3)

    for coluna, pagina in zip(colunas, paginas[inicio : inicio + 3]):
        with coluna:
            with st.container(border=True):
                st.subheader(pagina["titulo"])
                st.write(pagina["descricao"])

                if st.button(
                    pagina["botao"],
                    key=f"atalho_{pagina['arquivo']}",
                    use_container_width=True,
                ):
                    st.switch_page(pagina["arquivo"])

st.divider()

st.caption(
    "Fonte dos dados: StatsBomb Open Data. "
    "Os textos gerados por inteligência artificial podem conter "
    "imprecisões; confira os acontecimentos e as estatísticas disponíveis."
)
