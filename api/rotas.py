from fastapi import APIRouter, HTTPException
from openai import APIError, APITimeoutError, RateLimitError
from requests.exceptions import HTTPError, RequestException

from api.modelos import (
    ConsultaPartida,
    ConsultaPerfil,
    PerfilJogador,
    RespostaSumarizacao,
    ConsultaNarracao,
    RespostaNarracao,
)
from utils.consulta_statsbomb import consultar_eventos_partida
from utils.contexto import preparar_contexto_partida
from utils.perfis import criar_perfis_jogadores
from utils.textos import gerar_narracao, gerar_sumarizacao


roteador = APIRouter()


def _consultar_eventos(partida_id: int):
    try:
        eventos = consultar_eventos_partida(partida_id)

    except HTTPError as erro:
        if erro.response is not None and erro.response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="Partida não encontrada na fonte de dados.",
            ) from erro

        raise HTTPException(
            status_code=502,
            detail="A fonte de dados retornou uma falha.",
        ) from erro

    except RequestException as erro:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível consultar a StatsBomb.",
        ) from erro

    if eventos.empty:
        raise HTTPException(
            status_code=404,
            detail="Não há eventos disponíveis para essa partida.",
        )

    return eventos


@roteador.post(
    "/player_profile",
    response_model=PerfilJogador,
    summary="Consultar o perfil de um jogador na partida",
)
def consultar_perfil(consulta: ConsultaPerfil):
    eventos = _consultar_eventos(consulta.partida_id)

    try:
        perfis = criar_perfis_jogadores(eventos)

    except ValueError as erro:
        raise HTTPException(
            status_code=502,
            detail="Os dados recebidos não permitiram construir os perfis.",
        ) from erro

    selecionado = perfis.loc[
        perfis["jogador"].eq(consulta.jogador) & perfis["equipe"].eq(consulta.equipe)
    ]

    if selecionado.empty:
        raise HTTPException(
            status_code=404,
            detail="Jogador não encontrado nessa equipe e partida.",
        )

    return selecionado.iloc[0].to_dict()


@roteador.post(
    "/match_summary",
    response_model=RespostaSumarizacao,
    summary="Gerar a sumarização de uma partida",
)
def consultar_sumarizacao(consulta: ConsultaPartida):
    eventos = _consultar_eventos(consulta.partida_id)

    try:
        contexto = preparar_contexto_partida(
            consulta.partida_id,
            eventos,
        )
        resumo = gerar_sumarizacao(contexto)

    except RateLimitError as erro:
        raise HTTPException(
            status_code=503,
            detail="Limite de uso do modelo atingido. Tente novamente depois.",
        ) from erro

    except APITimeoutError as erro:
        raise HTTPException(
            status_code=504,
            detail="O serviço do modelo excedeu o tempo de espera.",
        ) from erro

    except APIError as erro:
        raise HTTPException(
            status_code=502,
            detail="Falha na comunicação com o serviço do modelo.",
        ) from erro

    except ValueError as erro:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível preparar ou gerar a sumarização.",
        ) from erro

    return {
        "partida_id": consulta.partida_id,
        "resumo": resumo,
    }


@roteador.post(
    "/match_narration",
    response_model=RespostaNarracao,
    summary="Gerar uma narração no estilo escolhido",
)
def consultar_narracao(consulta: ConsultaNarracao):
    eventos = _consultar_eventos(consulta.partida_id)

    try:
        contexto = preparar_contexto_partida(
            consulta.partida_id,
            eventos,
        )
        narracao = gerar_narracao(contexto, consulta.estilo)

    except RateLimitError as erro:
        raise HTTPException(
            status_code=503,
            detail="Limite de uso do modelo atingido. Tente novamente depois.",
        ) from erro

    except APITimeoutError as erro:
        raise HTTPException(
            status_code=504,
            detail="O serviço do modelo excedeu o tempo de espera.",
        ) from erro

    except APIError as erro:
        raise HTTPException(
            status_code=502,
            detail="Falha na comunicação com o serviço do modelo.",
        ) from erro

    except ValueError as erro:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível preparar ou gerar a narração.",
        ) from erro

    return {
        "partida_id": consulta.partida_id,
        "estilo": consulta.estilo,
        "narracao": narracao,
    }
