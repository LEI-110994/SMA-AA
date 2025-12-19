from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Tuple, List, Dict

# Representamos observações e acções de forma simples
@dataclass
class Observacao:
    dados: Dict

@dataclass
class Accao:
    direccao: Tuple[int, int]  # (dx, dy) numa grelha

class AmbienteBase(ABC):
    def __init__(self, largura: int, altura: int):
        self.largura = largura
        self.altura = altura

    @abstractmethod
    def observacaoPara(self, agente) -> Observacao:
        pass

    @abstractmethod
    def atualizacao(self) -> None:
        pass

    @abstractmethod
    def agir(self, accao: Accao, agente) -> Tuple[float, bool]:
        pass

    @abstractmethod
    def reset(self, agentes: List) -> None:
        pass

    def tamanho(self) -> Tuple[int, int]:
        return self.largura, self.altura
