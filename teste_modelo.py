from utils.modelo import criar_modelo


if __name__ == "__main__":
    modelo = criar_modelo()

    resposta = modelo.invoke(
        [
            (
                "system",
                "Responda em português, de forma breve e objetiva.",
            ),
            (
                "human",
                "Explique em uma frase a diferença entre o placar "
                "da partida e o resultado da disputa de pênaltis.",
            ),
        ]
    )

    print("\nRESPOSTA DO MODELO")
    print(resposta.content)
