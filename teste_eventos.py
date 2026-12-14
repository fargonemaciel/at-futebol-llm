from utils.consulta_statsbomb import consultar_eventos_partida
from utils.eventos import selecionar_eventos_principais


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))

    eventos = consultar_eventos_partida(partida_id)
    principais = selecionar_eventos_principais(eventos)

    print(f"\nEventos principais da partida {partida_id}:")

    if principais.empty:
        print("Nenhum gol, assistência ou cartão encontrado.")
    else:
        print(principais.to_string(index=False))

        print("\nQuantidade por categoria:")
        print(principais["categoria"].value_counts().to_string())
