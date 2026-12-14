from statsbombpy import sb


def consultar_eventos_partida(partida_id: int):
    """Consulta os eventos brutos de uma partida na StatsBomb."""
    return sb.events(match_id=partida_id)
