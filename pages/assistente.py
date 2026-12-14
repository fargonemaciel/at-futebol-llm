import streamlit as st
from langgraph.errors import GraphRecursionError
from openai import APIError, APITimeoutError, RateLimitError
from requests.exceptions import RequestException

from agente.principal import criar_agente
from utils.dados import carregar_eventos


st.title("Assistente da partida")

if "match_id" not in st.session_state:
    st.info("Selecione uma partida para conversar com o assistente.")
    st.stop()

partida_id = int(st.session_state["match_id"])

st.caption(f"ID da partida: {partida_id}")

st.write(
    "Pergunte sobre os eventos, consulte líderes nas estatísticas "
    "ou compare dois jogadores."
)

if "conversas_partidas" not in st.session_state:
    st.session_state["conversas_partidas"] = {}

conversas = st.session_state["conversas_partidas"]

if partida_id not in conversas:
    try:
        eventos = carregar_eventos(partida_id)

        conversas[partida_id] = {
            "agente": criar_agente(eventos),
            "mensagens": [],
            "exibicao": [],
            "ultimas_acoes": [],
        }

    except (RequestException, ValueError):
        st.error(
            "Não foi possível preparar o assistente. "
            "Confira o acesso aos dados e a configuração da chave Groq."
        )
        st.stop()

conversa = conversas[partida_id]

for mensagem in conversa["exibicao"]:
    with st.chat_message(mensagem["role"]):
        st.markdown(mensagem["content"])

pergunta = st.chat_input(
    "Ex.: Quem teve mais finalizações no primeiro tempo?",
    key=f"pergunta_agente_{partida_id}",
)

if pergunta and pergunta.strip():
    with st.chat_message("user"):
        st.markdown(pergunta)

    historico = conversa["mensagens"]

    entrada = historico + [{"role": "user", "content": pergunta.strip()}]

    try:
        with st.spinner("Consultando os dados da partida..."):
            resultado = conversa["agente"].invoke(
                {"messages": entrada},
                config={"recursion_limit": 12},
            )

        resposta = resultado["messages"][-1]

        if (
            resposta.type != "ai"
            or not isinstance(resposta.content, str)
            or not resposta.content.strip()
        ):
            raise ValueError("Resposta textual final indisponível.")

    except RateLimitError:
        st.error("Limite de uso do modelo atingido. Tente novamente depois.")

    except APITimeoutError:
        st.error("O serviço do modelo excedeu o tempo de espera.")

    except APIError:
        st.error("Não foi possível comunicar com o serviço do modelo.")

    except GraphRecursionError:
        st.error(
            "O agente atingiu o limite de etapas. Tente uma pergunta mais específica."
        )

    except ValueError:
        st.error("O agente não conseguiu concluir uma resposta válida.")

    else:
        conversa["ultimas_acoes"] = resultado["messages"][len(historico) :]
        conversa["mensagens"] = resultado["messages"]

        conversa["exibicao"].extend(
            [
                {"role": "user", "content": pergunta.strip()},
                {"role": "assistant", "content": resposta.content},
            ]
        )

        with st.chat_message("assistant"):
            st.markdown(resposta.content)

if conversa["ultimas_acoes"]:
    with st.expander("Consultas realizadas na última resposta"):
        for mensagem in conversa["ultimas_acoes"]:
            for chamada in getattr(mensagem, "tool_calls", []):
                st.write(f"Ferramenta: {chamada['name']}")
                st.json(chamada["args"])

            if mensagem.type == "tool":
                st.write("Retorno observado:")
                st.code(mensagem.content, language="json")
