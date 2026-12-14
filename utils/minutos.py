import pandas as pd


def calcular_minutos_jogados(eventos: pd.DataFrame) -> pd.DataFrame:
    """Calcula participação com acréscimos, sem os intervalos."""
    dados = eventos.loc[eventos["period"].between(1, 4)].sort_values("index")

    inicios_relogio = {
        1: 0,
        2: 45 * 60,
        3: 90 * 60,
        4: 105 * 60,
    }

    finais = dados.loc[dados["type"].eq("Half End")].copy()
    finais["segundos_relogio"] = finais["minute"] * 60 + finais["second"]

    # Há um registro de encerramento para cada equipe.
    finais_por_periodo = finais.groupby("period")["segundos_relogio"].max()

    ultimo_periodo = int(dados["period"].max())
    deslocamentos = {}
    duracao_total = 0

    for periodo in range(1, ultimo_periodo + 1):
        if periodo not in finais_por_periodo.index:
            raise ValueError(f"Não foi encontrado o encerramento do período {periodo}.")

        deslocamentos[periodo] = duracao_total
        duracao_total += finais_por_periodo[periodo] - inicios_relogio[periodo]

    def instante_da_partida(evento):
        periodo = int(evento["period"])
        segundos_periodo = (
            evento["minute"] * 60 + evento["second"] - inicios_relogio[periodo]
        )
        return deslocamentos[periodo] + segundos_periodo

    participantes = {}

    titulares = dados.loc[dados["type"].eq("Starting XI") & dados["period"].eq(1)]

    for _, evento in titulares.iterrows():
        for integrante in evento["tactics"]["lineup"]:
            jogador = integrante["player"]
            chave = (evento["team"], jogador["name"])

            participantes[chave] = {
                "jogador_id": jogador["id"],
                "jogador": jogador["name"],
                "equipe": evento["team"],
                "entrada": 0,
                "saida": duracao_total,
            }

    if not participantes:
        raise ValueError("A escalação inicial não foi encontrada.")

    for _, evento in dados.iterrows():
        chave = (evento["team"], evento.get("player"))

        if evento["type"] == "Substitution":
            instante = instante_da_partida(evento)

            if chave not in participantes:
                raise ValueError(
                    f"Jogador substituído sem entrada registrada: {chave}."
                )

            participantes[chave]["saida"] = instante

            substituto = evento["substitution_replacement"]
            chave_substituto = (evento["team"], substituto)

            participantes[chave_substituto] = {
                "jogador_id": None,
                "jogador": substituto,
                "equipe": evento["team"],
                "entrada": instante,
                "saida": duracao_total,
            }

        cartoes = [
            evento.get("foul_committed_card"),
            evento.get("bad_behaviour_card"),
        ]

        expulso = any(
            isinstance(cartao, str) and cartao in ("Red Card", "Second Yellow")
            for cartao in cartoes
        )

        if expulso and chave in participantes:
            participantes[chave]["saida"] = min(
                participantes[chave]["saida"],
                instante_da_partida(evento),
            )

    resultado = []

    for participante in participantes.values():
        minutos = (participante["saida"] - participante["entrada"]) / 60

        resultado.append(
            {
                "jogador": participante["jogador"],
                "equipe": participante["equipe"],
                "minutos_jogados": round(minutos, 2),
            }
        )

    return (
        pd.DataFrame(resultado)
        .sort_values(["equipe", "jogador"])
        .reset_index(drop=True)
    )
