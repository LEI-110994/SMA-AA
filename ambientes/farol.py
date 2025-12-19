import random
from typing import List, Dict, Tuple
from .base import AmbienteBase, Observacao, Accao
from agentes.sensor import SensorVisao

class AmbienteFarol(AmbienteBase):
    VAZIO = 0
    OBSTACULO = 1
    FAROL = 2

    def __init__(self, largura: int, altura: int, usar_obstaculos: bool = False, raio_visao: int = 100):
        super().__init__(largura, altura)
        self.usar_obstaculos = usar_obstaculos
        # Criar a grelha base e gerar obstáculos UMA VEZ
        self.grid_base = [[self.VAZIO for _ in range(largura)] for _ in range(altura)]
        self.pos_farol = (largura - 2, altura - 2)
        self.grid_base[self.pos_farol[1]][self.pos_farol[0]] = self.FAROL
        
        self.sensor = SensorVisao(raio=raio_visao)

        if self.usar_obstaculos:
            self._colocar_obstaculos_simples()
        
        # A grid atual começa como uma cópia da base
        self.grid = [linha[:] for linha in self.grid_base]
        self.pos_agentes = {}

    def _colocar_obstaculos_simples(self):
        # Gera obstáculos na grid_base
        for x in range(2, self.largura - 2):
            if random.random() < 0.2:
                self.grid_base[3][x] = self.OBSTACULO

    def reset(self, agentes: List) -> None:
        # Restaurar a grid a partir da base (mantendo obstáculos fixos)
        self.grid = [linha[:] for linha in self.grid_base]
        self.pos_agentes.clear()

        for i, agente in enumerate(agentes):
            x = 1
            y = 1 + i
            self.pos_agentes[agente] = [x, y]

    def atualizacao(self) -> None:
        pass

    def observacaoPara(self, agente) -> Observacao:
        x, y = self.pos_agentes[agente]
        fx, fy = self.pos_farol
        
        visivel = self.sensor.alvo_esta_visivel((x, y), (fx, fy))
        
        if visivel:
            dx = fx - x
            dy = fy - y
        else:
            dx = 0
            dy = 0

        obstaculo_cima = 1 if not self._pos_valida(x, y - 1) else 0
        obstaculo_baixo = 1 if not self._pos_valida(x, y + 1) else 0
        obstaculo_esq = 1 if not self._pos_valida(x - 1, y) else 0
        obstaculo_dir = 1 if not self._pos_valida(x + 1, y) else 0

        obs = {
            "dx": dx,
            "dy": dy,
            "pos": (x, y),
            "obstaculos": [obstaculo_cima, obstaculo_baixo, obstaculo_esq, obstaculo_dir],
            "farol_visivel": visivel
        }
        return Observacao(obs)

    def _pos_valida(self, x: int, y: int) -> bool:
        return 0 <= x < self.largura and 0 <= y < self.altura and self.grid[y][x] != self.OBSTACULO

    def agir(self, accao: Accao, agente) -> Tuple[float, bool]:
        x, y = self.pos_agentes[agente]
        dx, dy = accao.direccao
        nx = x + dx
        ny = y + dy

        recompensa = -0.1
        terminou = False

        if self._pos_valida(nx, ny):
            self.pos_agentes[agente] = [nx, ny]
            if (nx, ny) == self.pos_farol:
                recompensa = 100.0
                terminou = True
        else:
            recompensa = -5.0

        return recompensa, terminou
