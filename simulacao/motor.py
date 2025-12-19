import json
import csv
import os
import random
from typing import List

from ambientes import AmbienteBase, criar_ambiente
from agentes import Agente, criar_agente
from visualizacao import GridViewer


class MotorDeSimulacao:
    def __init__(self, ambiente: AmbienteBase, agentes: List[Agente], modo: str,
                 num_episodios: int, max_passos: int, usar_visualizacao: bool,
                 gamma_desconto: float, ficheiro_metricas: str | None,
                 ficheiro_qtable: str | None):
        self.ambiente = ambiente
        self.agentes = agentes
        self.modo = modo  # "learning" ou "test"
        self.num_episodios = num_episodios
        self.max_passos = max_passos
        self.usar_visualizacao = usar_visualizacao
        self.gamma_desconto = gamma_desconto
        self.ficheiro_metricas = ficheiro_metricas
        self.ficheiro_qtable = ficheiro_qtable

        self.viewer = None
        if usar_visualizacao:
            largura, altura = self.ambiente.tamanho()
            self.viewer = GridViewer(largura, altura, cell_size=25)

        # métricas muito simples
        self.hist_total_recompensa = []
        self.hist_recompensa_descontada = []
        self.hist_passos = []

        # informar agentes sobre o modo
        for a in self.agentes:
            a.modo = self.modo

    # --- interface pedida no enunciado ---

    @classmethod
    def cria(cls, nome_do_ficheiro_parametros: str) -> "MotorDeSimulacao":
        with open(nome_do_ficheiro_parametros, "r", encoding="utf-8") as f:
            params = json.load(f)

        # SEED FIXA: Garante que o mapa gerado é igual no treino e no teste
        if "seed" in params:
            print(f"Definindo seed aleatória: {params['seed']}")
            random.seed(params["seed"])

        ambiente = criar_ambiente(params)

        agentes: List[Agente] = []
        for i in range(params.get("num_agentes", 1)):
            agente = criar_agente(params, agente_id=i)
            agentes.append(agente)

        modo = params.get("modo", "learning")
        num_episodios = params.get("num_episodios", 10)
        max_passos = params.get("max_passos", 200)
        usar_visualizacao = bool(params.get("usar_visualizacao", False))
        gamma_desconto = params.get("gamma_desconto", 0.99)
        ficheiro_metricas = params.get("ficheiro_metricas", "metricas.csv")
        ficheiro_qtable = params.get("ficheiro_qtable", "qtable_farol.json")

        motor = cls(ambiente, agentes, modo, num_episodios, max_passos,
                    usar_visualizacao, gamma_desconto, ficheiro_metricas,
                    ficheiro_qtable)

        # informar agentes sobre o modo
        for a in motor.agentes:
            a.modo = motor.modo
            # se estivermos em modo de teste e existir uma Q-table gravada,
            # tentamos carregá-la para os agentes que suportem esse método
            if motor.modo == "test" and motor.ficheiro_qtable:
                if hasattr(a, "carregar_qtable"):
                    try:
                        a.carregar_qtable(motor.ficheiro_qtable)
                        print(f"Q-table carregada de {motor.ficheiro_qtable}")
                    except (OSError, json.JSONDecodeError) as e:
                        print(f"Aviso: não foi possível carregar Q-table: {e}")
                        pass

        return motor

    def listaAgentes(self) -> List[Agente]:
        return list(self.agentes)

    def executa(self) -> None:
        for ep in range(self.num_episodios):
            total_recompensa = 0.0
            recompensa_descontada = 0.0
            passos = 0
            indice_accao = 0  # usado para o expoente de desconto

            self.ambiente.reset(self.agentes)

            if self.viewer is not None:
                self.viewer.desenhar(self.ambiente, self.agentes)

            terminado = False
            while not terminado and passos < self.max_passos:
                self.ambiente.atualizacao()

                for agente in self.agentes:
                    obs = self.ambiente.observacaoPara(agente)
                    agente.observacao(obs)
                    accao = agente.age()

                    recompensa, terminou_agente = self.ambiente.agir(accao, agente)
                    agente.avaliacaoEstadoAtual(recompensa)

                    total_recompensa += recompensa

                    # recompensa descontada (por accao)
                    factor = self.gamma_desconto ** indice_accao
                    recompensa_descontada += factor * recompensa
                    indice_accao += 1

                    if terminou_agente:
                        terminado = True

                passos += 1

                if self.viewer is not None:
                    # nesta versão desenhamos sempre, não está optimizado
                    self.viewer.desenhar(self.ambiente, self.agentes)

            self.hist_total_recompensa.append(total_recompensa)
            self.hist_recompensa_descontada.append(recompensa_descontada)
            self.hist_passos.append(passos)

            print(
                f"Episodio {ep + 1}/{self.num_episodios}: "
                f"recompensa_total={total_recompensa:.2f}, "
                f"recompensa_descontada={recompensa_descontada:.2f}, "
                f"passos={passos}"
            )

            # registo em ficheiro CSV (um simples append por episódio)
            if self.ficheiro_metricas:
                escrever_header = not os.path.exists(self.ficheiro_metricas)
                try:
                    with open(self.ficheiro_metricas, "a", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        if escrever_header:
                            writer.writerow([
                                "episodio",
                                "recompensa_total",
                                "recompensa_descontada",
                                "passos",
                            ])
                        writer.writerow([
                            ep + 1,
                            f"{total_recompensa:.4f}",
                            f"{recompensa_descontada:.4f}",
                            passos,
                        ])
                except OSError:
                    # se não conseguirmos escrever, simplesmente ignoramos o erro
                    pass

        # se estivermos em modo learning, tentamos gravar Q-table para agentes que o suportem
        if self.modo == "learning" and self.ficheiro_qtable:
            for a in self.agentes:
                if hasattr(a, "guardar_qtable"):
                    try:
                        a.guardar_qtable(self.ficheiro_qtable)
                        print(f"Q-table guardada em {self.ficheiro_qtable}")
                    except OSError as e:
                        print(f"Erro ao guardar Q-table: {e}")
                    break

        # resumo final
        if self.hist_total_recompensa:
            media_recompensa = sum(self.hist_total_recompensa) / len(self.hist_total_recompensa)
            media_passos = sum(self.hist_passos) / len(self.hist_passos)
            media_desc = sum(self.hist_recompensa_descontada) / len(self.hist_recompensa_descontada)
            print("--- Resumo ---")
            print(f"Recompensa media: {media_recompensa:.2f}")
            print(f"Recompensa descontada media: {media_desc:.2f}")
            print(f"Passos medios: {media_passos:.1f}")
