import json

import pandas as pd

from utils.eventos import selecionar_eventos_principais


def preparar_contexto_partida(
    partida_id: int,
    eventos: pd.DataFrame,
) -> dict:
    if eventos.empty:
        raise ValueError("A partida não possui eventos disponíveis.")

    equipes = eventos["team"].dropna().unique().tolist()

    if len(equipes) != 2:
        raise ValueError("Não foi possível identificar as duas equipes.")

    dados = eventos.reindex(columns=["period", "type", "team", "shot_outcome"])

    placar = {equipe: 0 for equipe in equipes}

    durante_partida = dados["period"].between(1, 4)

    gols = dados.loc[
        durante_partida & dados["type"].eq("Shot") & dados["shot_outcome"].eq("Goal")
    ]

    for equipe, quantidade in gols.groupby("team").size().items():
        placar[equipe] += int(quantidade)

    gols_contra = dados.loc[durante_partida & dados["type"].eq("Own Goal Against")]

    for _, evento in gols_contra.iterrows():
        beneficiada = next(equipe for equipe in equipes if equipe != evento["team"])
        placar[beneficiada] += 1

    cobrancas = dados.loc[dados["period"].eq(5) & dados["type"].eq("Shot")]

    placar_penaltis = None

    if not cobrancas.empty:
        placar_penaltis = {}

        for equipe in equipes:
            convertidas = cobrancas["team"].eq(equipe) & cobrancas["shot_outcome"].eq(
                "Goal"
            )
            placar_penaltis[equipe] = int(convertidas.sum())

    principais = selecionar_eventos_principais(eventos)

    nomes_periodos = {
        1: "Primeiro tempo",
        2: "Segundo tempo",
        3: "Primeiro tempo da prorrogação",
        4: "Segundo tempo da prorrogação",
    }

    principais["etapa"] = principais["periodo"].map(nomes_periodos)

    return {
        "partida_id": int(partida_id),
        "placar_partida": placar,
        "teve_prorrogacao": bool(dados["period"].isin([3, 4]).any()),
        "placar_disputa_penaltis": placar_penaltis,
        "eventos_principais": json.loads(
            principais.to_json(
                orient="records",
                force_ascii=False,
            )
        ),
    }
