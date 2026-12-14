from utils.consulta_statsbomb import consultar_eventos_partida
from utils.minutos import calcular_minutos_jogados


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))

    eventos = consultar_eventos_partida(partida_id)
    minutos = calcular_minutos_jogados(eventos)

    print("\nMINUTOS JOGADOS — INCLUINDO ACRÉSCIMOS")
    print(minutos.to_string(index=False))
