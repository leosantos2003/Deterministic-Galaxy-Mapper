import pandas as pd
from collections import Counter, defaultdict

def calcular_metricas(df, min_tamanho=3):
    print(f"Total de galáxias para validação cruzada: {len(df)}")
    
    df_clustered = df[df['cluster_label'] != -1]
    
    agrupamentos_preditos = df_clustered['cluster_label'].unique()
    
    pureza_total = 0
    recuperacao_total = 0
    grupos_validos = 0
    
    print("\n--- Analisando Aglomerados Individuais ---")
    
    for cluster_id in agrupamentos_preditos:
        galaxias_no_cluster = df_clustered[df_clustered['cluster_label'] == cluster_id]
        
        if len(galaxias_no_cluster) < min_tamanho:
            continue
            
        grupo_real_dominante = galaxias_no_cluster['group_id'].mode()[0]
        
        acertos_puros = len(galaxias_no_cluster[galaxias_no_cluster['group_id'] == grupo_real_dominante])
        pureza = acertos_puros / len(galaxias_no_cluster)
        
        tamanho_grupo_real = len(df[df['group_id'] == grupo_real_dominante])
        recuperacao = acertos_puros / tamanho_grupo_real if tamanho_grupo_real > 0 else 0
        
        pureza_total += pureza
        recuperacao_total += recuperacao
        grupos_validos += 1
        
        
        if grupos_validos <= 5:
            print(f"Aglomerado Predito {cluster_id} (Tamanho: {len(galaxias_no_cluster)} galáxias)")
            print(f"  -> Bateu com Grupo NYU: {grupo_real_dominante}")
            print(f"  -> Pureza: {pureza*100:.1f}% | Recuperação: {recuperacao*100:.1f}%")

    if grupos_validos > 0:
        media_pureza = pureza_total / grupos_validos
        media_recuperacao = recuperacao_total / grupos_validos
        
        print("\n==========================================")
        print("RESULTADO FINAL(MÉDIA GLOBAL)")
        print("==========================================")
        print(f"Aglomerados Validados: {grupos_validos}")
        print(f"Pureza Média: {media_pureza * 100:.2f}%")
        print(f"Recuperação Média: {media_recuperacao * 100:.2f}%")
        print("==========================================")
    else:
        print("Nenhum aglomerado válido encontrado para gerar métricas.")

if __name__ == "__main__":
    print("A carregar predições do nosso modelo...")
    df_preds = pd.read_csv("../data/sdss_clusters_final.csv")
    
    print("A carregar gabarito da NYU (ipetroA_1)...")
    df_gabarito = pd.read_csv(
        "../data/ipetroA_1", 
        sep='\s+', 
        header=None, 
        usecols=[0, 2], 
        names=['galaxy_id', 'group_id']
    )
    
    df_final = pd.merge(df_preds, df_gabarito, on='galaxy_id', how='inner')
    
    calcular_metricas(df_final)