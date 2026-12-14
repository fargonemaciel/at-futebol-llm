from utils.consulta_statsbomb import consultar_eventos_partida
from utils.estatisticas import calcular_estatisticas_jogadores


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))

    eventos = consultar_eventos_partida(partida_id)
    estatisticas = calcular_estatisticas_jogadores(eventos)

    print("\nESTATÍSTICAS POR JOGADOR")
    print(estatisticas.to_string(index=False))

    print("\nTOTAIS POR EQUIPE")
    totais = estatisticas.groupby("equipe")[
        ["passes", "finalizacoes", "desarmes"]
    ].sum()

    print(totais.to_string())
