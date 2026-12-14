from utils.consulta_statsbomb import consultar_eventos_partida


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))

    eventos = consultar_eventos_partida(partida_id)

    print(f"\nID consultado: {partida_id}")
    print(f"Quantidade de eventos: {len(eventos)}")

    print("\nPrimeiros cinco eventos:")
    print(
        eventos[["id", "period", "minute", "type", "team"]]
        .head()
        .to_string(index=False)
    )
