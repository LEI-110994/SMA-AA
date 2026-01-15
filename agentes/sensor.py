from abc import ABC, abstractmethod
from typing import Any, List, Tuple

class Sensor(ABC):
    @abstractmethod
    def ler(self, dados: Any) -> Any:
        pass

class SensorVisao(Sensor):

    def __init__(self, raio: int = 2):
        self.raio = raio

    def get_alcance(self):
        return self.raio

    def ler(self, dados: Any) -> Any:
        grelha, pos = dados
        return self.ler_grelha(grelha, pos)

    def ler_grelha(self, grid: List[List[int]], pos: Tuple[int, int], valor_fora: int = 1) -> List[List[int]]:

        x, y = pos
        altura = len(grid)
        largura = len(grid[0])
        visao = []
        
        for dy in range(-self.raio, self.raio + 1):
            linha = []
            for dx in range(-self.raio, self.raio + 1):
                nx = x + dx
                ny = y + dy
                
                if 0 <= nx < largura and 0 <= ny < altura:
                    linha.append(grid[ny][nx])
                else:
                    linha.append(valor_fora)
            visao.append(linha)
        return visao

    def alvo_esta_visivel(self, pos_agente: Tuple[int, int], pos_alvo: Tuple[int, int]) -> bool:
        ax, ay = pos_agente
        tx, ty = pos_alvo
        dist = abs(ax - tx) + abs(ay - ty)
        return dist <= self.raio