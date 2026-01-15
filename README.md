# Simulador de Sistemas Multi-Agente (SMA)

Este projeto implementa um simulador modular de Agentes Autónomos em Python, desenvolvido no âmbito da disciplina de Agentes Autónomos.

O sistema permite comparar o desempenho de agentes com **Políticas Fixas (Greedy)** contra agentes com **Aprendizagem por Reforço (Q-Learning)** em dois ambientes distintos.

## Cenários Implementados

1.  **Farol (Navegação):** O agente deve encontrar um alvo fixo contornando obstáculos.
2.  **Foraging (Recoleção):** O agente deve recolher recursos e levá-los ao ninho num tempo limitado.

## Agentes

*   **Agente Greedy:** Segue heurísticas simples baseadas na perceção imediata.
*   **Agente Q-Learning:** Aprende uma política de atuação através de tentativa e erro, utilizando uma Q-Table e sensores de visão limitada.

## Como Executar

### Pré-requisitos
*   Python 3.8+
*   Matplotlib (para gerar gráficos)

```bash
pip install matplotlib
```

### 1. Treinar os Agentes (Learning Mode)
Para treinar os agentes e gerar as tabelas de conhecimento (Q-Tables):

```bash
# Treinar no ambiente Farol
python main.py params_farol_qlearning.json

# Treinar no ambiente Foraging
python main.py params_foraging_qlearning.json
```

### 2. Testar os Agentes (Test Mode)
Para avaliar o desempenho dos agentes treinados (com semente fixa para reprodutibilidade):

```bash
python main.py params_farol_qlearning_test.json
python main.py params_foraging_qlearning_test.json
```

### 3. Analisar Resultados
Para gerar gráficos comparativos de recompensa e passos:

```bash
python analise.py metricas_farol_qlearning.csv metricas_farol_test.csv metricas_foraging_qlearning.csv metricas_foraging_test.csv
```

## Estrutura do Projeto

*   `agentes/`: Lógica dos agentes (Greedy, Q-Learning) e sensores.
*   `ambientes/`: Definição dos mundos (Farol, Foraging).
*   `simulacao/`: Motor de simulação principal.
*   `visualizacao/`: Interface gráfica simples.
*   `params_*.json`: Ficheiros de configuração.

## Autores

Projeto desenvolvido por AA46 (Duarte Clemente 110994, Tomás Leal 111491, Gonçalo Silva 123275).
