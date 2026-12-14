from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class ConsultaPerfil(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    partida_id: int = Field(gt=0)
    jogador: str = Field(min_length=1)
    equipe: str = Field(min_length=1)


class PerfilJogador(BaseModel):
    jogador: str
    equipe: str
    passes: int = Field(ge=0)
    finalizacoes: int = Field(ge=0)
    desarmes: int = Field(ge=0)
    minutos_jogados: float = Field(ge=0)


class ConsultaPartida(BaseModel):
    partida_id: int = Field(gt=0)


class RespostaSumarizacao(BaseModel):
    partida_id: int = Field(gt=0)
    resumo: str = Field(min_length=1)


class ConsultaNarracao(ConsultaPartida):
    estilo: Literal["formal", "humoristico", "tecnico"]


class RespostaNarracao(BaseModel):
    partida_id: int = Field(gt=0)
    estilo: Literal["formal", "humoristico", "tecnico"]
    narracao: str = Field(min_length=1)
