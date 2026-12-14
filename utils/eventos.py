import pandas as pd


def selecionar_eventos_principais(eventos: pd.DataFrame) -> pd.DataFrame:
    colunas = [
        "index",
        "period",
        "minute",
        "second",
        "type",
        "team",
        "player",
        "shot_outcome",
        "pass_goal_assist",
        "foul_committed_card",
        "bad_behaviour_card",
    ]

    dados = eventos.reindex(columns=colunas).copy()

    dados["cartao"] = dados["foul_committed_card"].combine_first(
        dados["bad_behaviour_card"]
    )

    gol = dados["type"].eq("Shot") & dados["shot_outcome"].eq("Goal")

    gol_contra = dados["type"].eq("Own Goal Against")

    assistencia = dados["type"].eq("Pass") & dados["pass_goal_assist"].eq(True)

    cartao = dados["cartao"].notna()

    dados["categoria"] = ""
    dados.loc[gol, "categoria"] = "Gol"
    dados.loc[gol_contra, "categoria"] = "Gol contra"
    dados.loc[assistencia, "categoria"] = "Assistência para gol"
    dados.loc[cartao, "categoria"] = "Cartão"

    durante_partida = dados["period"].between(1, 4)
    evento_principal = dados["categoria"].ne("")

    principais = dados.loc[durante_partida & evento_principal].copy()

    principais = principais.sort_values("index")

    principais["player"] = principais["player"].fillna("Não informado")
    principais["cartao"] = principais["cartao"].fillna("")

    return (
        principais[
            ["period", "minute", "second", "team", "player", "categoria", "cartao"]
        ]
        .rename(
            columns={
                "period": "periodo",
                "minute": "minuto",
                "second": "segundo",
                "team": "equipe",
                "player": "jogador",
            }
        )
        .reset_index(drop=True)
    )
