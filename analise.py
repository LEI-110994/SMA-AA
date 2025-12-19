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

def plot_metrics(csv_file):
    if not os.path.exists(csv_file):
        print(f"Ficheiro {csv_file} não encontrado.")
        return

    print(f"A analisar {csv_file}...")
    episodios, recompensas, passos_lista = ler_csv(csv_file)

    if not episodios:
        print("Ficheiro vazio ou inválido.")
        return

    # Calcular estatísticas globais
    recompensa_media = sum(recompensas) / len(recompensas)
    passos_medios = sum(passos_lista) / len(passos_lista)
    
    # Binning para muitos dados
    num_pontos = len(episodios)
    if num_pontos > 200:
        tamanho_grupo = max(1, num_pontos // 100)
        eps_plot = []
        rec_plot = []
        passos_plot = []
        
        for i in range(0, num_pontos, tamanho_grupo):
            fim = i + tamanho_grupo
            chunk_recs = recompensas[i:fim]
            chunk_passos = passos_lista[i:fim]
            if chunk_recs:
                eps_plot.append(episodios[min(fim-1, num_pontos-1)])
                rec_plot.append(sum(chunk_recs) / len(chunk_recs))
                passos_plot.append(sum(chunk_passos) / len(chunk_passos))
        subtitulo = f"(Dados agrupados a cada {tamanho_grupo} episódios)"
    else:
        eps_plot = episodios
        rec_plot = recompensas
        passos_plot = passos_lista
        subtitulo = "(Dados Completos)"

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
    plt.plot(eps_plot, rec_plot, label='Recompensa', color='blue', linewidth=1.5)
    plt.axhline(y=recompensa_media, color='r', linestyle='--', alpha=0.7, label=f'Média Global ({recompensa_media:.1f})')
    plt.xlabel('Episódio')
    plt.ylabel('Recompensa')
    plt.title(f'Evolução da Recompensa\n{subtitulo}')
    plt.legend()
    plt.grid(True, alpha=0.3)

    # Gráfico 2: Passos
    plt.subplot(1, 2, 2)
    plt.plot(eps_plot, passos_plot, label='Passos', color='orange', linewidth=1.5)
    plt.axhline(y=passos_medios, color='r', linestyle='--', alpha=0.7, label=f'Média Global ({passos_medios:.1f})')
    plt.xlabel('Episódio')
    plt.ylabel('Nº Passos')
    plt.title(f'Evolução do Nº de Passos\n{subtitulo}')
    plt.legend()
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    # Ajuste para o suptitle não ficar cortado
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
