from agente.principal import criar_agente
from utils.consulta_statsbomb import consultar_eventos_partida


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))
    eventos = consultar_eventos_partida(partida_id)
    agente = criar_agente(eventos)

    pergunta = (
        "Identifique quem deu mais passes na partida e depois "
        "compare esse jogador com Mohamed Abdelmonem, do Egypt."
    )

    resultado = agente.invoke(
        {"messages": [{"role": "user", "content": pergunta}]},
        config={"recursion_limit": 12},
    )

    print("\nAÇÕES EXECUTADAS")

    for mensagem in resultado["messages"]:
        for chamada in getattr(mensagem, "tool_calls", []):
            print("\nFerramenta:", chamada["name"])
            print("Argumentos:", chamada["args"])

        if mensagem.type == "tool":
            print("Retorno observado:", mensagem.content)

    resposta = resultado["messages"][-1]

    if (
        resposta.type != "ai"
        or not isinstance(resposta.content, str)
        or not resposta.content.strip()
    ):
        raise ValueError("O agente não retornou uma resposta textual final.")

    print("\nRESPOSTA FINAL")
    print(resposta.content)
