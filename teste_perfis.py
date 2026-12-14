from utils.consulta_statsbomb import consultar_eventos_partida
from utils.perfis import criar_perfis_jogadores


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))

    eventos = consultar_eventos_partida(partida_id)
    perfis = criar_perfis_jogadores(eventos)

    print("\nPERFIS DOS JOGADORES")
    print(perfis.to_string(index=False))

    print("\nEXEMPLO DE PERFIL EM JSON")

    selecionado = perfis.loc[
        perfis["jogador"].eq("Mohamed Hamdy Sharaf") & perfis["equipe"].eq("Egypt")
    ]

    print(
        selecionado.to_json(
            orient="records",
            force_ascii=False,
            indent=2,
        )
    )
