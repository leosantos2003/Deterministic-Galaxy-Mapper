import pandas as pd
import numpy as np
import itertools

from prepare_data import prepare_catalog
from model import CosmicWebSegmenter

def avaliar_predicoes(df_preds, df_gabarito, min_tamanho=3):
    """Função enxuta para calcular Pureza e Recuperação silenciosamente"""
    df_final = pd.merge(df_preds, df_gabarito, on='galaxy_id', how='inner')
    df_clustered = df_final[df_final['cluster_label'] != -1]
    
    if df_clustered.empty:
        return 0.0, 0.0, 0
        
    agrupamentos_preditos = df_clustered['cluster_label'].unique()
    pureza_total = 0
    recuperacao_total = 0
    grupos_validos = 0
    
    for cluster_id in agrupamentos_preditos:
        galaxias = df_clustered[df_clustered['cluster_label'] == cluster_id]
        if len(galaxias) < min_tamanho: continue
            
        grupo_real_dominante = galaxias['group_id'].mode()[0]
        acertos = len(galaxias[galaxias['group_id'] == grupo_real_dominante])
        
        tamanho_grupo_real = len(df_final[df_final['group_id'] == grupo_real_dominante])
        
        pureza_total += (acertos / len(galaxias))
        recuperacao_total += (acertos / tamanho_grupo_real) if tamanho_grupo_real > 0 else 0
        grupos_validos += 1
        
    if grupos_validos == 0:
        return 0.0, 0.0, 0
        
    return (pureza_total/grupos_validos), (recuperacao_total/grupos_validos), grupos_validos

if __name__ == "__main__":
    print("Iniciando Grid Search Automatizado...\n")
    
    grade_s_los = np.round(np.arange(0.1, 1.1, 0.1), 1)  
    grade_min_samples = list(range(3, 15, 2))    
    grade_xi = [0.01, 0.03, 0.05, 0.08, 0.10]
    
    df_gabarito = pd.read_csv(
        "../data/ipetroA_1", sep='\s+', header=None, 
        usecols=[0, 2], names=['galaxy_id', 'group_id']
    )
    
    combinacoes = list(itertools.product(grade_s_los, grade_min_samples, grade_xi))
    resultados_grid = []
    
    print(f"Total de combinações a testar: {len(combinacoes)}\n")
    print(f"{'s_los':<7} | {'min_smp':<7} | {'xi':<6} | {'Aglom.':<6} | {'Pureza':<7} | {'Recuperação'}")
    print("-" * 65)
    
    for s_los, min_samples, xi in combinacoes:
        prepare_catalog("../data/SDSS7", "../data/sdss_temp.csv", s_los=s_los)        
        segmenter = CosmicWebSegmenter(min_samples=min_samples, xi=xi)
        df_preds = segmenter.fit_predict("../data/sdss_temp.csv")
        
        pureza, recuperacao, n_clusters = avaliar_predicoes(df_preds, df_gabarito)
        
        resultados_grid.append({
            's_los': s_los, 'min_samples': min_samples, 'xi': xi,
            'clusters': n_clusters, 'pureza': pureza, 'recuperacao': recuperacao
        })
        
        print(f"{s_los:<7.1f} | {min_samples:<7} | {xi:<6.2f} | {n_clusters:<6} | {pureza*100:>5.1f}% | {recuperacao*100:>5.1f}%")

    print("\n--- BUSCA CONCLUÍDA ---")
    df_res = pd.DataFrame(resultados_grid)
    
    df_res['score_equilibrio'] = (2 * df_res['pureza'] * df_res['recuperacao']) / (df_res['pureza'] + df_res['recuperacao'] + 1e-9)
    
    melhor = df_res.sort_values(by='score_equilibrio', ascending=False).iloc[0]
    
    print("\nMelhor Combinação Encontrada (Equilíbrio Pureza/Recuperação):")
    print(f"s_los: {melhor['s_los']}")
    print(f"min_samples: {melhor['min_samples']}")
    print(f"xi: {melhor['xi']}")
    print(f"Aglomerados Validados: {int(melhor['clusters'])}")
    print(f"Pureza: {melhor['pureza']*100:.2f}%")
    print(f"Recuperação: {melhor['recuperacao']*100:.2f}%")