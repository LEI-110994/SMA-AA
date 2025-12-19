from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List
from ambientes import Observacao, Accao
from .sensor import Sensor

class Agente(ABC):
    def __init__(self, agente_id: int = 0):
        self.agente_id = agente_id
        self.ultima_obs: Observacao | None = None
        self.modo = "learning"  # alterado pelo MotorDeSimulacao
        self.sensores: List[Sensor] = []

    @classmethod
    def cria(cls, nome_do_ficheiro_parametros: str):  # não usamos ficheiro aqui
        raise NotImplementedError

    def observacao(self, obs: Observacao) -> None:
        # Aqui poderíamos processar a observação através dos sensores
        # Por agora, assumimos que a observação já vem processada do ambiente
        self.ultima_obs = obs

    @abstractmethod
    def age(self) -> Accao:
        pass

    def avaliacaoEstadoAtual(self, recompensa: float) -> None:
        # por omissão não faz nada (para agentes fixos)
        pass

    def instala(self, sensor: Sensor) -> None:
        self.sensores.append(sensor)

    def comunica(self, mensagem: str, de_agente: "Agente") -> None:
        print(f"Agente {self.agente_id} recebeu mensagem de Agente {de_agente.agente_id}: {mensagem}")
