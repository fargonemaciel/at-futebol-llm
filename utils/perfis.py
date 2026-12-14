import pandas as pd

from utils.estatisticas import calcular_estatisticas_jogadores
from utils.minutos import calcular_minutos_jogados


def criar_perfis_jogadores(eventos: pd.DataFrame) -> pd.DataFrame:
    estatisticas = calcular_estatisticas_jogadores(eventos)
    minutos = calcular_minutos_jogados(eventos)

    perfis = minutos.merge(
        estatisticas,
        on=["jogador", "equipe"],
        how="left",
        validate="one_to_one",
    )

    contagens = ["passes", "finalizacoes", "desarmes"]

    perfis[contagens] = perfis[contagens].fillna(0).astype(int)

    return (
        perfis[
            [
                "jogador",
                "equipe",
                "passes",
                "finalizacoes",
                "desarmes",
                "minutos_jogados",
            ]
        ]
        .sort_values(["equipe", "jogador"])
        .reset_index(drop=True)
    )
