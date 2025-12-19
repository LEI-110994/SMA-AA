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
        self.epsilon = 1.0  # Começar com exploração total em modo learning
        self.epsilon_min = 0.05
        self.epsilon_decay = 0.9995
        # State: (dx_sinal, dy_sinal, obs_cima, obs_baixo, obs_esq, obs_dir)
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

    def _escolher_acao(self, estado) -> Tuple[int, int]:
        # Em modo learning, usamos o epsilon que decai
        # Em modo test, usamos epsilon=0 (greedy puro)
        prob_random = self.epsilon if self.modo == "learning" else 0.0
        
        if random.random() < prob_random:
            return random.choice(self._todas_acoes())

        # greedy
        melhor_a = None
        melhor_q = -1e9
        accoes_baralhadas = self._todas_acoes()
        random.shuffle(accoes_baralhadas)
        for a in accoes_baralhadas:
            q = self._q_valor(estado, a)
            if q > melhor_q:
                melhor_q = q
                melhor_a = a
        if melhor_a is None:
            melhor_a = random.choice(self._todas_acoes())
        return melhor_a

    def age(self) -> Accao:
        if self.ultima_obs is None:
            return Accao((0, 0))

        estado = self._discretizar_estado(self.ultima_obs)
        a = self._escolher_acao(estado)
        
        # Decaimento do epsilon a cada passo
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

    # --- funções auxiliares para gravar / carregar Q-table ---

    def guardar_qtable(self, caminho: str) -> None:
        print(f"A guardar Q-Table Farol com {len(self.q)} estados conhecidos...")
        dados = []
        for estado, accoes in self.q.items():
            # O estado agora é um tuplo de 6 elementos, convertemos para lista para o JSON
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
            
            # Formato novo: 6 inteiros (dx, dy, o1, o2, o3, o4)
            if len(e_lista) == 6:
                estado = tuple(e_lista)
            # Formatos antigos (ignorar ou adaptar se possível, mas melhor limpar)
            elif len(e_lista) == 2:
                 # adaptar antigo (sem obstáculos) -> assume 0 obstáculos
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
        # Em modo learning, usamos o epsilon que decai
        # Em modo test, usamos epsilon=0 (greedy puro)
        prob_random = self.epsilon if self.modo == "learning" else 0.0
        
        if random.random() < prob_random:
            return random.choice(self._todas_acoes())

        # Verificar se conhecemos o estado (apenas para debug em modo test)
        if self.modo == "test" and estado not in self.q:
            # Se não conhecemos, vai ser aleatório devido ao shuffle abaixo
            # print(f"Estado desconhecido: {estado}") # Descomentar se necessário
            pass

        # greedy
        melhor_a = None
        melhor_q = -1e9
        # para desempate, baralhamos as acções
        accoes_baralhadas = self._todas_acoes()
        random.shuffle(accoes_baralhadas)
        for a in accoes_baralhadas:
            q = self._q_valor(estado, a)
            if q > melhor_q:
                melhor_q = q
                melhor_a = a
        if melhor_a is None:
            melhor_a = random.choice(self._todas_acoes())
        return melhor_a
