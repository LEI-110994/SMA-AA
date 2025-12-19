import random
from typing import List, Dict, Tuple
from .base import AmbienteBase, Observacao, Accao
from agentes.sensor import SensorVisao

class AmbienteForaging(AmbienteBase):

    VAZIO = 0
    OBSTACULO = 1
    RECURSO = 2
    NINHO = 3

    def __init__(self, largura: int, altura: int, num_recursos: int = 5, raio_visao: int = 2):
        super().__init__(largura, altura)
        # 1. Configurar grid base
        self.grid_base = [[self.VAZIO for _ in range(largura)] for _ in range(altura)]
        self.pos_ninho = (largura // 2, altura // 2)
        self.grid_base[self.pos_ninho[1]][self.pos_ninho[0]] = self.NINHO
        self.num_recursos_iniciais = num_recursos
        
        # 2. Gerar recursos UMA VEZ
        self.posicoes_recursos_iniciais = []
        colocados = 0
        while colocados < self.num_recursos_iniciais:
            x = random.randint(0, self.largura - 1)
            y = random.randint(0, self.altura - 1)
            if self.grid_base[y][x] == self.VAZIO:
                self.grid_base[y][x] = self.RECURSO
                self.posicoes_recursos_iniciais.append((x, y))
                colocados += 1
        
        self.sensor = SensorVisao(raio=raio_visao)
        
        # Estado atual
        self.grid = [] # será preenchido no reset
        self.pos_agentes: Dict = {}
        self.tem_recurso: Dict = {}

    def reset(self, agentes: List) -> None:
        # 3. Restaurar grid a partir da base
        self.grid = [linha[:] for linha in self.grid_base]
        self.pos_agentes.clear()
        self.tem_recurso.clear()
        
        for i, agente in enumerate(agentes):
            self.pos_agentes[agente] = [self.pos_ninho[0], self.pos_ninho[1]]
            self.tem_recurso[agente] = False

    def atualizacao(self) -> None:
        # Contar recursos atuais
        conta_recursos = 0
        for y in range(self.altura):
            for x in range(self.largura):
                if self.grid[y][x] == self.RECURSO:
                    conta_recursos += 1
        
        # Respawn se houver poucos
        if conta_recursos < self.num_recursos_iniciais:
            if random.random() < 0.1: # 10% de chance por frame de nascer um novo
                x = random.randint(0, self.largura - 1)
                y = random.randint(0, self.altura - 1)
                # Só coloca se estiver vazio e não for ninho
                if self.grid[y][x] == self.VAZIO:
                    self.grid[y][x] = self.RECURSO

    def observacaoPara(self, agente) -> Observacao:
        x, y = self.pos_agentes[agente]
        
        grelha_visao = self.sensor.ler_grelha(self.grid, (x, y), valor_fora=self.OBSTACULO)

        min_dist = float('inf')
        nearest_dx, nearest_dy = 0, 0
        
        # Procura global mas filtrada pelo sensor
        for ry in range(self.altura):
            for rx in range(self.largura):
                if self.grid[ry][rx] == self.RECURSO:
                    if self.sensor.alvo_esta_visivel((x, y), (rx, ry)):
                        dist = abs(rx - x) + abs(ry - y)
                        if dist < min_dist:
                            min_dist = dist
                            nearest_dx = rx - x
                            nearest_dy = ry - y

        obs = {
            "visao": grelha_visao,
            "pos": (x, y),
            "no_ninho": (x, y) == self.pos_ninho,
            "tem_recurso": self.tem_recurso.get(agente, False),
            "nearest_resource": (nearest_dx, nearest_dy),
            "ninho_pos": self.pos_ninho 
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
        else:
            return -2.0, False

        if self.grid[ny][nx] == self.RECURSO and not self.tem_recurso[agente]:
            self.grid[ny][nx] = self.VAZIO
            self.tem_recurso[agente] = True
            recompensa = 20.0

        if (nx, ny) == self.pos_ninho and self.tem_recurso[agente]:
            self.tem_recurso[agente] = False
            recompensa = 100.0

        return recompensa, terminou
