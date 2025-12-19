from .base import Agente
from .greedy import AgenteGreedyFarol, AgenteGreedyForaging
from .qlearning import AgenteQLearningFarol
from .qlearning_foraging import AgenteQLearningForaging

def criar_agente(params: dict, agente_id: int = 0) -> Agente:
    nome = params.get("tipo_agente", "greedy")
    ambiente = params.get("ambiente", "farol")

    if ambiente == "foraging":
        if nome == "qlearning":
            alpha = params.get("alpha", 0.3)
            gamma = params.get("gamma", 0.95)
            epsilon = params.get("epsilon", 0.2)
            return AgenteQLearningForaging(agente_id, alpha=alpha, gamma=gamma, epsilon=epsilon)
        else:
            return AgenteGreedyForaging(agente_id)

    if nome == "qlearning":
        alpha = params.get("alpha", 0.3)
        gamma = params.get("gamma", 0.95)
        epsilon = params.get("epsilon", 0.2)
        return AgenteQLearningFarol(agente_id, alpha=alpha, gamma=gamma, epsilon=epsilon)
    else:
        return AgenteGreedyFarol(agente_id)
