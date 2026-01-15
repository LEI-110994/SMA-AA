import sys
import os
import csv

try:
    import matplotlib.pyplot as plt
except ImportError:
    print("Erro: matplotlib não está instalado. Instale com 'pip install matplotlib'.")
    sys.exit(1)

def ler_csv(caminho):
    episodios = []
    recompensas = []
    passos = []
    
    with open(caminho, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            episodios.append(int(row['episodio']))
            recompensas.append(float(row['recompensa_total']))
            passos.append(int(row['passos']))
            
    return episodios, recompensas, passos

def gerar_titulo_descritivo(nome_ficheiro):
    nome = nome_ficheiro.lower()
    
    # Detetar Ambiente
    if "farol" in nome:
        ambiente = "Farol"
    elif "foraging" in nome:
        ambiente = "Recoleção (Foraging)"
    else:
        ambiente = "Desconhecido"
        
    # Detetar Agente/Algoritmo
    if "greedy" in nome:
        agente = "Greedy (Heurística)"
    elif "qlearning" in nome:
        agente = "Q-Learning"
    else:
        agente = "Agente Genérico"
        
    # Detetar Modo
    if "test" in nome:
        modo = "Modo Teste"
    else:
        modo = "Modo Treino"
        
    return f"{ambiente} - {agente} [{modo}]"

def calcular_ema(dados, alpha=0.05):
    """Calcula a Média Móvel Exponencial (EMA) para suavizar os dados."""
    if not dados:
        return []
    ema = [dados[0]]
    for i in range(1, len(dados)):
        ema.append(alpha * dados[i] + (1 - alpha) * ema[-1])
    return ema

def plot_metrics(csv_file):
    if not os.path.exists(csv_file):
        print(f"Ficheiro {csv_file} não encontrado.")
        return

    print(f"A analisar {csv_file}...")
    episodios, recompensas, passos_lista = ler_csv(csv_file)

    if not episodios:
        print("Ficheiro vazio ou inválido.")
        return

    recompensa_media = sum(recompensas) / len(recompensas)
    passos_medios = sum(passos_lista) / len(passos_lista)
    
    # Calcular EMA para suavização (alpha menor = mais suave)
    recompensas_ema = calcular_ema(recompensas, alpha=0.02)
    passos_ema = calcular_ema(passos_lista, alpha=0.02)

    # Taxa de Sucesso
    sucessos = 0
    for r, p in zip(recompensas, passos_lista):
        if "farol" in csv_file:
            if r > 0 and p < 200: sucessos += 1
        else:
            if r > 20: sucessos += 1
    taxa_sucesso = (sucessos / len(episodios)) * 100

    titulo_principal = gerar_titulo_descritivo(os.path.basename(csv_file))

    print(f"--- Relatório: {titulo_principal} ---")
    print(f"Episódios: {len(episodios)}")
    print(f"Média Recompensa: {recompensa_media:.2f}")
    print(f"Média Passos: {passos_medios:.2f}")
    print(f"Taxa Sucesso: {taxa_sucesso:.1f}%")
    print("---------------------------------------------------")

    # Configuração da Imagem
    plt.figure(figsize=(14, 6))
    plt.suptitle(titulo_principal, fontsize=16, fontweight='bold')

    # Gráfico 1: Recompensa
    plt.subplot(1, 2, 1)
    # Dados originais (transparentes)
    plt.plot(episodios, recompensas, color='lightblue', alpha=0.3, linewidth=0.5, label='Dados por episódio')
    # Tendência suavizada (sólida)
    plt.plot(episodios, recompensas_ema, color='blue', linewidth=2, label='Tendência (EMA)')
    plt.axhline(y=recompensa_media, color='r', linestyle='--', alpha=0.7, label=f'Média ({recompensa_media:.1f})')
    plt.xlabel('Episódio')
    plt.ylabel('Recompensa')
    plt.title('Evolução da Recompensa')
    plt.legend()
    plt.grid(True, alpha=0.3)

    # Gráfico 2: Passos
    plt.subplot(1, 2, 2)
    # Dados originais (transparentes)
    plt.plot(episodios, passos_lista, color='moccasin', alpha=0.3, linewidth=0.5, label='Dados por episódio')
    # Tendência suavizada (sólida)
    plt.plot(episodios, passos_ema, color='darkorange', linewidth=2, label='Tendência (EMA)')
    plt.axhline(y=passos_medios, color='r', linestyle='--', alpha=0.7, label=f'Média ({passos_medios:.1f})')
    plt.xlabel('Episódio')
    plt.ylabel('Nº Passos')
    plt.title('Evolução do Nº de Passos')
    plt.legend()
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.subplots_adjust(top=0.88)
    
    output_file = csv_file.replace('.csv', '.png')
    plt.savefig(output_file)
    print(f"Gráfico salvo em {output_file}\n")
    plt.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python analise.py ficheiro_metricas.csv [ficheiro2.csv ...]")
    else:
        for f in sys.argv[1:]:
            plot_metrics(f)
