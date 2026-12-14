from statsbombpy import sb


def consultar_eventos_partida(partida_id: int):
    return sb.events(match_id=partida_id)
