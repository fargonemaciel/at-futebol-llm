import json

from agente.ferramentas import criar_ferramentas
from utils.consulta_statsbomb import consultar_eventos_partida


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))
    eventos = consultar_eventos_partida(partida_id)

    ferramentas = criar_ferramentas(eventos)
    consultar_lideres = ferramentas[0]

    consultas = [
        {"indicador": "passes", "periodo": 0},
        {"indicador": "finalizacoes", "periodo": 1},
    ]

    for consulta in consultas:
        resultado = consultar_lideres.invoke(consulta)

        print("\nRESULTADO DA FERRAMENTA")
        print(
            json.dumps(
                resultado,
                ensure_ascii=False,
                indent=2,
            )
        )
        consultar_eventos = ferramentas[1]

    resultado = consultar_eventos.invoke(
        {
            "categoria": "cartoes",
            "periodo": 3,
        }
    )

    print("\nCARTÕES NO PRIMEIRO TEMPO DA PRORROGAÇÃO")
    print(
        json.dumps(
            resultado,
            ensure_ascii=False,
            indent=2,
        )
    )

    comparar_jogadores = ferramentas[2]

    resultado = comparar_jogadores.invoke(
        {
            "jogador_a": "Arthur Masuaku",
            "equipe_a": "Congo DR",
            "jogador_b": "Mohamed Abdelmonem",
            "equipe_b": "Egypt",
        }
    )

    print("\nCOMPARAÇÃO ENTRE JOGADORES")
    print(
        json.dumps(
            resultado,
            ensure_ascii=False,
            indent=2,
        )
    )
