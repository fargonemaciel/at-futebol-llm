import json
from typing import Literal

import pandas as pd
from langchain.tools import tool

from utils.estatisticas import calcular_estatisticas_jogadores
from utils.eventos import selecionar_eventos_principais
from utils.perfis import criar_perfis_jogadores


def criar_ferramentas(eventos: pd.DataFrame):
    dados_partida = eventos.copy()

    @tool
    def consultar_lideres(
        indicador: Literal["passes", "finalizacoes", "desarmes"],
        periodo: Literal[0, 1, 2, 3, 4] = 0,
    ) -> dict:
        """Consulta jogadores com a maior contagem de uma ação na partida.

        Args:
            indicador: Ação que será contada. Passes são tentativas.
            periodo: 0 para toda a partida, incluindo prorrogação;
                1 para primeiro tempo; 2 para segundo tempo;
                3 ou 4 para os tempos da prorrogação.
                A disputa de pênaltis não é incluída.
        """
        selecionados = dados_partida

        if periodo != 0:
            selecionados = selecionados.loc[selecionados["period"].eq(periodo)]

        if selecionados.empty:
            return {
                "sucesso": False,
                "erro": "Não há eventos disponíveis no período solicitado.",
            }

        estatisticas = calcular_estatisticas_jogadores(selecionados)

        if estatisticas.empty:
            return {
                "sucesso": False,
                "erro": "Não há estatísticas de jogadores nesse recorte.",
            }

        maior_contagem = int(estatisticas[indicador].max())

        lideres = estatisticas.loc[
            estatisticas[indicador].eq(maior_contagem),
            ["jogador_id", "jogador", "equipe", indicador],
        ]

        return {
            "sucesso": True,
            "indicador": indicador,
            "periodo": periodo,
            "maior_contagem": maior_contagem,
            "houve_acoes": maior_contagem > 0,
            "lideres": json.loads(
                lideres.to_json(
                    orient="records",
                    force_ascii=False,
                )
            ),
        }

    @tool
    def consultar_eventos(
        categoria: Literal["todos", "gols", "assistencias", "cartoes"],
        periodo: Literal[0, 1, 2, 3, 4] = 0,
    ) -> dict:
        """Consulta gols, assistências para gol ou cartões da partida.

        Args:
            categoria: Tipo de acontecimento procurado.
                Gols inclui gols contra. Cartões inclui amarelos,
                segundos amarelos e vermelhos diretos.
            periodo: 0 para toda a partida; 1 para primeiro tempo;
                2 para segundo tempo; 3 ou 4 para prorrogação.
                A disputa de pênaltis não é incluída.
        """
        principais = selecionar_eventos_principais(dados_partida)

        categorias = {
            "gols": ["Gol", "Gol contra"],
            "assistencias": ["Assistência para gol"],
            "cartoes": ["Cartão"],
        }

        if categoria != "todos":
            principais = principais.loc[
                principais["categoria"].isin(categorias[categoria])
            ]

        if periodo != 0:
            principais = principais.loc[principais["periodo"].eq(periodo)]

        principais = principais.copy()

        nomes_periodos = {
            1: "Primeiro tempo",
            2: "Segundo tempo",
            3: "Primeiro tempo da prorrogação",
            4: "Segundo tempo da prorrogação",
        }

        principais["etapa"] = principais["periodo"].map(nomes_periodos)

        principais["cartao"] = principais["cartao"].replace(
            {
                "Yellow Card": "Cartão amarelo",
                "Second Yellow": "Expulsão por segundo amarelo",
                "Red Card": "Expulsão por vermelho direto",
            }
        )

        return {
            "sucesso": True,
            "categoria": categoria,
            "periodo": periodo,
            "quantidade": len(principais),
            "observacao": (
                "A consulta considera os registros disponíveis. "
                "Em gols contra, a equipe informada é a que sofreu o gol."
            ),
            "eventos": json.loads(
                principais.to_json(
                    orient="records",
                    force_ascii=False,
                )
            ),
        }

    @tool
    def comparar_jogadores(
        jogador_a: str,
        equipe_a: str,
        jogador_b: str,
        equipe_b: str,
    ) -> dict:
        """Compara dois jogadores da partida inteira, com prorrogação.

        Args:
            jogador_a: Nome completo do primeiro jogador na fonte.
            equipe_a: Equipe do primeiro jogador na fonte.
            jogador_b: Nome completo do segundo jogador na fonte.
            equipe_b: Equipe do segundo jogador na fonte.
        """
        perfis = criar_perfis_jogadores(dados_partida)
        selecionados = []

        for jogador, equipe in [
            (jogador_a, equipe_a),
            (jogador_b, equipe_b),
        ]:
            encontrado = perfis.loc[
                perfis["jogador"].eq(jogador.strip())
                & perfis["equipe"].eq(equipe.strip())
            ]

            if encontrado.empty:
                return {
                    "sucesso": False,
                    "erro": (f"Jogador não encontrado: {jogador}, da equipe {equipe}."),
                    "jogadores_disponiveis": json.loads(
                        perfis[["jogador", "equipe"]].to_json(
                            orient="records",
                            force_ascii=False,
                        )
                    ),
                }

            selecionados.append(encontrado.iloc[0])

        primeiro, segundo = selecionados

        if (
            primeiro["jogador"] == segundo["jogador"]
            and primeiro["equipe"] == segundo["equipe"]
        ):
            return {
                "sucesso": False,
                "erro": "Selecione dois jogadores diferentes.",
            }

        diferencas = {
            indicador: int(primeiro[indicador] - segundo[indicador])
            for indicador in ["passes", "finalizacoes", "desarmes"]
        }

        diferencas["minutos_jogados"] = round(
            float(primeiro["minutos_jogados"] - segundo["minutos_jogados"]),
            2,
        )

        return {
            "sucesso": True,
            "jogadores": json.loads(
                pd.DataFrame(selecionados).to_json(
                    orient="records",
                    force_ascii=False,
                )
            ),
            "diferencas_primeiro_menos_segundo": diferencas,
            "observacao": (
                "Passes são tentativas. Minutos são decimais e incluem "
                "acréscimos. Os totais não estão ajustados pelo tempo "
                "jogado e não determinam, isoladamente, melhor desempenho."
            ),
        }

    return [consultar_lideres, consultar_eventos, comparar_jogadores]
