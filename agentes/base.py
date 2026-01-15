from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List
from ambientes import Observacao, Accao
from .sensor import Sensor

class Agente(ABC):
    def __init__(self, agente_id: int = 0):
        self.agente_id = agente_id
        self.ultima_obs: Observacao | None = None
        self.modo = "learning"
        self.sensores: List[Sensor] = []

    @classmethod
    def cria(cls, nome_do_ficheiro_parametros: str):
        raise NotImplementedError

    def observacao(self, obs: Observacao) -> None:
        self.ultima_obs = obs

    @abstractmethod
    def age(self) -> Accao:
        pass

    def avaliacaoEstadoAtual(self, recompensa: float) -> None:
        pass

    def instala(self, sensor: Sensor) -> None:
        self.sensores.append(sensor)

    def comunica(self, mensagem: str, de_agente: "Agente") -> None:
        print(f"Agente {self.agente_id} recebeu mensagem de Agente {de_agente.agente_id}: {mensagem}")
