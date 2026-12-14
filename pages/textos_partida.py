import streamlit as st
from openai import APIError, APITimeoutError, RateLimitError
from requests.exceptions import RequestException

from utils.contexto import preparar_contexto_partida
from utils.dados import carregar_eventos
from utils.textos import gerar_narracao, gerar_sumarizacao


st.title("Textos da partida")

if "match_id" not in st.session_state:
    st.info("Selecione uma partida para gerar os textos.")
    st.stop()

partida_id = st.session_state["match_id"]

st.caption(f"ID da partida: {partida_id}")

try:
    eventos = carregar_eventos(partida_id)
    contexto = preparar_contexto_partida(partida_id, eventos)

except (RequestException, ValueError):
    st.error("Não foi possível preparar os dados dessa partida.")
    st.stop()

if "textos_partidas" not in st.session_state:
    st.session_state["textos_partidas"] = {}

textos = st.session_state["textos_partidas"].setdefault(
    partida_id,
    {"resumo": None, "narracoes": {}},
)


def executar_geracao(funcao, *argumentos):
    try:
        with st.spinner("Gerando texto..."):
            return funcao(*argumentos)

    except RateLimitError:
        st.error("Limite de uso do modelo atingido. Tente novamente depois.")

    except APITimeoutError:
        st.error("O serviço do modelo excedeu o tempo de espera.")

    except APIError:
        st.error("Não foi possível comunicar com o serviço do modelo.")

    except ValueError:
        st.error("Confira a configuração da chave e o retorno do modelo.")

    return None


st.subheader("Sumarização")

if st.button("Gerar sumarização"):
    resultado = executar_geracao(gerar_sumarizacao, contexto)

    if resultado is not None:
        textos["resumo"] = resultado

if textos["resumo"] is not None:
    st.write(textos["resumo"])

st.divider()
st.subheader("Narração personalizada")

estilos = {
    "Formal": "formal",
    "Humorístico": "humoristico",
    "Técnico": "tecnico",
}

rotulo = st.selectbox(
    "Estilo de narração",
    options=list(estilos),
)

estilo = estilos[rotulo]

if st.button("Gerar narração"):
    resultado = executar_geracao(
        gerar_narracao,
        contexto,
        estilo,
    )

    if resultado is not None:
        textos["narracoes"][estilo] = resultado

if estilo in textos["narracoes"]:
    st.write(textos["narracoes"][estilo])
