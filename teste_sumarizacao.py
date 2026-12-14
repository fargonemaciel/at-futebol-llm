from utils.consulta_statsbomb import consultar_eventos_partida
from utils.contexto import preparar_contexto_partida
from utils.textos import gerar_sumarizacao


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))

    eventos = consultar_eventos_partida(partida_id)
    contexto = preparar_contexto_partida(partida_id, eventos)
    resumo = gerar_sumarizacao(contexto)

    print("\nSUMARIZAÇÃO DA PARTIDA")
    print(resumo)
