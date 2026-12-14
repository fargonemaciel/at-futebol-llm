from utils.consulta_statsbomb import consultar_eventos_partida
from utils.contexto import preparar_contexto_partida
from utils.textos import gerar_narracao


if __name__ == "__main__":
    partida_id = int(input("Informe o ID da partida: "))

    estilo = input("Escolha formal, humoristico ou tecnico: ").strip().lower()

    eventos = consultar_eventos_partida(partida_id)
    contexto = preparar_contexto_partida(partida_id, eventos)

    narracao = gerar_narracao(contexto, estilo)

    print(f"\nNARRAÇÃO — {estilo.upper()}")
    print(narracao)
