import random
from ambientes import Accao
from .base import Agente

class AgenteGreedyFarol(Agente):
    def age(self) -> Accao:
        if self.ultima_obs is None:
            return Accao((0, 0))

        dx = self.ultima_obs.dados["dx"]
        dy = self.ultima_obs.dados["dy"]

        # escolhemos o eixo onde a diferença é maior
        if abs(dx) > abs(dy):
            passo_x = 1 if dx > 0 else -1
            return Accao((passo_x, 0))
        elif dy != 0:
            passo_y = 1 if dy > 0 else -1
            return Accao((0, passo_y))
        else:
            return Accao((0, 0))


class AgenteGreedyForaging(Agente):
    def age(self) -> Accao:
        if self.ultima_obs is None:
            return Accao((0, 0))

        dados = self.ultima_obs.dados
        tem_recurso = dados["tem_recurso"]
        visao = dados["visao"]

        # quando tem recurso, tenta ir para o centro da visão (que é sempre a sua posição)
        # mas podemos usar uma heurística simples: mover para cima/baixo/esquerda/direita
        # consoante haja ninho na vizinhança
        if tem_recurso:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    if visao[dy + 1][dx + 1] == 3:  # NINHO
                        return Accao((dx, dy))

        # caso contrário, se vir recurso ao lado, vai buscá-lo
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                if visao[dy + 1][dx + 1] == 2:  # RECURSO
                    return Accao((dx, dy))

        # se não vir nada de especial, anda ao acaso
        return Accao(random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)]))
