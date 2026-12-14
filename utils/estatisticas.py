import pandas as pd


def calcular_estatisticas_jogadores(
    eventos: pd.DataFrame,
) -> pd.DataFrame:
    """Conta ações por jogador durante a partida, incluindo a prorrogação."""
    colunas = [
        "player_id",
        "player",
        "team",
        "period",
        "type",
        "duel_type",
    ]

    dados = eventos.reindex(columns=colunas).copy()

    durante_partida = dados["period"].between(1, 4)
    jogador_identificado = dados["player_id"].notna()

    dados = dados.loc[durante_partida & jogador_identificado].copy()

    dados["passes"] = dados["type"].eq("Pass").astype(int)
    dados["finalizacoes"] = dados["type"].eq("Shot").astype(int)

    dados["desarmes"] = (
        dados["type"].eq("Duel") & dados["duel_type"].eq("Tackle")
    ).astype(int)

    estatisticas = dados.groupby(
        ["player_id", "player", "team"],
        as_index=False,
    )[["passes", "finalizacoes", "desarmes"]].sum()

    estatisticas = estatisticas.rename(
        columns={
            "player_id": "jogador_id",
            "player": "jogador",
            "team": "equipe",
        }
    )

    estatisticas["jogador_id"] = estatisticas["jogador_id"].astype(int)

    return estatisticas.sort_values(["equipe", "jogador"]).reset_index(drop=True)
