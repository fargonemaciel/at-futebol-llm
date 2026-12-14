import json

from utils.consulta_statsbomb import consultar_eventos_partida
from utils.contexto import preparar_contexto_partida


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))

    eventos = consultar_eventos_partida(partida_id)
    contexto = preparar_contexto_partida(partida_id, eventos)

    print("\nCONTEXTO DA PARTIDA")
    print(
        json.dumps(
            contexto,
            ensure_ascii=False,
            indent=2,
        )
    )
