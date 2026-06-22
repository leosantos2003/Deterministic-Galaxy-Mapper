import pandas as pd

def avaliar_modelo(df, nome_modelo, coluna_label, min_tamanho=5):
    df_clustered = df[df[coluna_label] != -1]
    agrupamentos_preditos = df_clustered[coluna_label].unique()
    
    pureza_total = 0
    recuperacao_total = 0
    grupos_validos = 0
    
    for cluster_id in agrupamentos_preditos:
        galaxias_no_cluster = df_clustered[df_clustered[coluna_label] == cluster_id]
        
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

    if grupos_validos > 0:
        media_pureza = pureza_total / grupos_validos
        media_recuperacao = recuperacao_total / grupos_validos
        return grupos_validos, media_pureza, media_recuperacao
    else:
        return 0, 0.0, 0.0

if __name__ == "__main__":
    print("A carregar predições dos nossos modelos...")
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
    print(f"Total de galáxias para validação cruzada: {len(df_final)}\n")
    
    modelos_para_avaliar = {
        'DBSCAN': 'label_dbscan',
        'OPTICS': 'label_optics',
        'sOPTICS': 'label_soptics'
    }

    resultados = {}

    for nome, coluna in modelos_para_avaliar.items():
        if coluna in df_final.columns:
            g, p, r = avaliar_modelo(df_final, nome, coluna, min_tamanho=5)
            resultados[nome] = {'grupos': g, 'pureza': p, 'recuperacao': r}
        else:
            print(f"Aviso: Coluna {coluna} não encontrada!")

    print("======================================================")
    print("        COMPARAÇÃO FINAL DOS ALGORITMOS (MÉDIA)       ")
    print("======================================================")
    print(f"{'Algoritmo':<10} | {'Aglom. Validos':<14} | {'Pureza':<9} | {'Recuperação'}")
    print("-" * 54)
    
    for nome, res in resultados.items():
        grupos = res['grupos']
        pureza_str = f"{res['pureza']*100:.1f}%" if grupos > 0 else "N/A"
        recup_str = f"{res['recuperacao']*100:.1f}%" if grupos > 0 else "N/A"
        
        print(f"{nome:<10} | {grupos:<14} | {pureza_str:<9} | {recup_str}")
    print("======================================================")
