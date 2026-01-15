import math
import random
import json
import os
from typing import Dict, Tuple
from ambientes import Accao, Observacao
from .base import Agente

class AgenteQLearningFarol(Agente):

    def __init__(self, agente_id: int = 0, alpha: float = 0.3, gamma: float = 0.95, epsilon: float = 0.2):
        super().__init__(agente_id)
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = 1.0
        self.epsilon_min = 0.1
        self.epsilon_decay = 0.99995
        self.q: Dict[Tuple[int, int, int, int, int, int], Dict[Tuple[int, int], float]] = {}
        self.ultima_acao: Accao | None = None
        self.ultimo_estado: Tuple[int, int, int, int, int, int] | None = None

    def _discretizar_estado(self, obs: Observacao) -> Tuple[int, int, int, int, int, int]:
        dx = int(math.copysign(1, obs.dados["dx"])) if obs.dados["dx"] != 0 else 0
        dy = int(math.copysign(1, obs.dados["dy"])) if obs.dados["dy"] != 0 else 0
        obstaculos = tuple(obs.dados.get("obstaculos", [0, 0, 0, 0]))
        return (dx, dy) + obstaculos

    def _todas_acoes(self):
        return [(0, 1), (0, -1), (1, 0), (-1, 0)]

    def _q_valor(self, estado, accao) -> float:
        return self.q.get(estado, {}).get(accao, 0.0)

    def age(self) -> Accao:
        if self.ultima_obs is None:
            return Accao((0, 0))

        estado = self._discretizar_estado(self.ultima_obs)
        a = self._escolher_acao(estado)
        
        if self.modo == "learning" and self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

        self.ultimo_estado = estado
        self.ultima_acao = Accao(a)
        return self.ultima_acao

    def avaliacaoEstadoAtual(self, recompensa: float) -> None:
        if self.modo != "learning":
            return

        if self.ultima_obs is None or self.ultimo_estado is None or self.ultima_acao is None:
            return

        novo_estado = self._discretizar_estado(self.ultima_obs)

            accoes = self._todas_acoes()
        max_q_novo = max(self._q_valor(novo_estado, a) for a in accoes)

        q_atual = self._q_valor(self.ultimo_estado, self.ultima_acao.direccao)
        novo_q = (1 - self.alpha) * q_atual + self.alpha * (recompensa + self.gamma * max_q_novo)

        if self.ultimo_estado not in self.q:
            self.q[self.ultimo_estado] = {}
        self.q[self.ultimo_estado][self.ultima_acao.direccao] = novo_q

    def guardar_qtable(self, caminho: str) -> None:
        print(f"A guardar Q-Table Farol com {len(self.q)} estados conhecidos...")
        dados = []
        for estado, accoes in self.q.items():
            estado_lista = list(estado)
            for accao, valor in accoes.items():
                ax, ay = accao
                dados.append({
                    "estado": estado_lista,
                    "accao": [ax, ay],
                    "q": float(valor),
                })

        try:
            with open(caminho, "w", encoding="utf-8") as f:
                json.dump(dados, f)
        except OSError:
            pass

    def carregar_qtable(self, caminho: str) -> None:
        """Carrega a Q-table de um ficheiro, se existir."""
        if not os.path.exists(caminho):
            print(f"AVISO: Ficheiro {caminho} não existe. O agente vai começar do zero.")
            return

        try:
            with open(caminho, "r", encoding="utf-8") as f:
                dados = json.load(f)
        except (OSError, json.JSONDecodeError):
            print(f"ERRO: Não foi possível ler {caminho}.")
            return

        self.q.clear()
        for item in dados:
            e_lista = item.get("estado", [])
            
            if len(e_lista) == 6:
                estado = tuple(e_lista)
            elif len(e_lista) == 2:
                 estado = (e_lista[0], e_lista[1], 0, 0, 0, 0)
            else:
                continue

            ax, ay = item.get("accao", [0, 0])
            accao = (int(ax), int(ay))
            valor = float(item.get("q", 0.0))
            
            if estado not in self.q:
                self.q[estado] = {}
            self.q[estado][accao] = valor
        
        print(f"SUCESSO: Q-Table Farol carregada com {len(self.q)} estados.")

    def _escolher_acao(self, estado) -> Tuple[int, int]:
        prob_random = self.epsilon if self.modo == "learning" else 0.0
        
        if random.random() < prob_random:
            return random.choice(self._todas_acoes())

        melhor_a = None
        melhor_q = -1e9
        for a in self._todas_acoes():
            q = self._q_valor(estado, a)
            if q > melhor_q:
                melhor_q = q
                melhor_a = a
        
        if melhor_a is None:
            melhor_a = self._todas_acoes()[0]
        
        return melhor_a
