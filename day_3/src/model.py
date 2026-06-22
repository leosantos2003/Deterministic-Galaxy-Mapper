import pandas as pd
from sklearn.cluster import OPTICS

class CosmicWebSegmenter:
    def __init__(self, min_samples=15, xi=0.10):
        # native euclidian + xi method for KD-TREE usage
        self.model = OPTICS(
            min_samples=min_samples,
            metric='euclidean',
            algorithm='kd_tree',
            cluster_method='xi',
            xi=xi
        )

    def fit_predict(self, data_path):
        print("A carregar coordenadas pré-processadas...")
        df = pd.read_csv(data_path)
        
        X = df[['X_transverse', 'Y_transverse', 'Z_scaled']].values

        print("A construir a KD-Tree e a mapear a topologia...")
        self.model.fit(X)

        print("A extrair fronteiras dos aglomerados galácticos...")
        df['cluster_label'] = self.model.labels_
        
        return df

if __name__ == "__main__":
    segmenter = CosmicWebSegmenter(min_samples=15, xi=0.10)
    
    resultados = segmenter.fit_predict("../data/sdss_prepared.csv")
    
    n_clusters = len(set(resultados['cluster_label'])) - (1 if -1 in resultados['cluster_label'].values else 0)
    print(f"Processo concluído! Encontrados {n_clusters} aglomerados densos.")
    
    resultados.to_csv("../data/sdss_clusters_final.csv", index=False)
    print("Ficheiro final gerado com sucesso.")