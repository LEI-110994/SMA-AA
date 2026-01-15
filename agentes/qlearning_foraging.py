import math
import random
import json
import os
from typing import Dict, Tuple
from ambientes import Accao, Observacao
from .base import Agente

class AgenteQLearningForaging(Agente):
    RECURSO = 2
    NINHO = 3

    def __init__(self, agente_id: int = 0, alpha: float = 0.3, gamma: float = 0.95, epsilon: float = 0.2):
        super().__init__(agente_id)
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = 1.0  # Decay starts from 1.0
        self.epsilon_min = 0.1  # Aumentado para manter mais exploração
        self.epsilon_decay = 0.99995  # Decay mais lento para melhor exploração
        
        # State: (carrying, target_dx_sinal, target_dy_sinal, obs_up, obs_down, obs_left, obs_right)
        self.q: Dict[Tuple[bool, int, int, int, int, int, int], Dict[Tuple[int, int], float]] = {}
        self.ultima_acao: Accao | None = None
        self.ultimo_estado: Tuple[bool, int, int, int, int, int, int] | None = None

    def _sinal(self, val):
        if val > 0: return 1
        if val < 0: return -1
        return 0

    def _discretizar_estado(self, obs: Observacao) -> Tuple[bool, int, int, int, int, int, int]:
        carrying = obs.dados["tem_recurso"]
        x, y = obs.dados["pos"]
        visao = obs.dados["visao"]
        
        # Extrair obstáculos da visão 3x3 (1 = obstáculo, 0 = livre/recurso/ninho)
        # visao[0][1] é Cima (dy=-1)
        # visao[2][1] é Baixo (dy=1)
        # visao[1][0] é Esquerda (dx=-1)
        # visao[1][2] é Direita (dx=1)
        
        # Nota: assumimos que OBSTACULO=1. Se for outro valor, ajustar.
        obs_up = 1 if visao[0][1] == 1 else 0
        obs_down = 1 if visao[2][1] == 1 else 0
        obs_left = 1 if visao[1][0] == 1 else 0
        obs_right = 1 if visao[1][2] == 1 else 0
        
        if carrying:
            nx, ny = obs.dados["ninho_pos"]
            dx = nx - x
            dy = ny - y
        else:
            dx, dy = obs.dados["nearest_resource"]
        
        return (bool(carrying), self._sinal(dx), self._sinal(dy), obs_up, obs_down, obs_left, obs_right)

    def _todas_acoes(self):
        return [(0, 1), (0, -1), (1, 0), (-1, 0)]

    def _q_valor(self, estado, accao) -> float:
        return self.q.get(estado, {}).get(accao, 0.0)

    def _escolher_acao(self, estado) -> Tuple[int, int]:
        prob_random = self.epsilon if self.modo == "learning" else 0.0
        
        if random.random() < prob_random:
            return random.choice(self._todas_acoes())

        # Seleção greedy determinística
        melhor_a = None
        melhor_q = -1e9
        # Iteração determinística (ordem fixa) para comportamento consistente
        for a in self._todas_acoes():
            q = self._q_valor(estado, a)
            if q > melhor_q:
                melhor_q = q
                melhor_a = a
        
        # Se nenhuma ação foi escolhida, usa a primeira
        if melhor_a is None:
            melhor_a = self._todas_acoes()[0]
        
        return melhor_a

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

        # Q-learning update
        accoes = self._todas_acoes()
        max_q_novo = max(self._q_valor(novo_estado, a) for a in accoes)

        q_atual = self._q_valor(self.ultimo_estado, self.ultima_acao.direccao)
        novo_q = (1 - self.alpha) * q_atual + self.alpha * (recompensa + self.gamma * max_q_novo)

        if self.ultimo_estado not in self.q:
            self.q[self.ultimo_estado] = {}
        self.q[self.ultimo_estado][self.ultima_acao.direccao] = novo_q

    def guardar_qtable(self, caminho: str) -> None:
        print(f"A guardar Q-Table Foraging com {len(self.q)} estados conhecidos...")
        dados = []
        for estado, accoes in self.q.items():
            # Converter tuplo de estado (7 elementos) para lista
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
        if not os.path.exists(caminho):
            print(f"AVISO: Ficheiro {caminho} não existe. Agente Foraging começa do zero.")
            return

        try:
            with open(caminho, "r", encoding="utf-8") as f:
                dados = json.load(f)
        except (OSError, json.JSONDecodeError):
            print(f"ERRO: ficheiro {caminho} corrompido.")
            return

        self.q.clear()
        for item in dados:
            e_lista = item.get("estado", [])
            
            # Formato novo: 7 elementos
            if len(e_lista) == 7:
                estado = tuple(e_lista)
            # Formato antigo (3 elementos) - converter e assumir sem obstáculos (0,0,0,0)
            elif len(e_lista) == 3:
                # carrying, dx, dy -> carrying, dx, dy, 0, 0, 0, 0
                estado = (bool(e_lista[0]), int(e_lista[1]), int(e_lista[2]), 0, 0, 0, 0)
            else:
                continue

            ax, ay = item.get("accao", [0, 0])
            accao = (int(ax), int(ay))
            valor = float(item.get("q", 0.0))
            
            if estado not in self.q:
                self.q[estado] = {}
            self.q[estado][accao] = valor
        
        print(f"SUCESSO: Q-Table Foraging carregada com {len(self.q)} estados.")