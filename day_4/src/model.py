import pandas as pd
import time
from sklearn.cluster import DBSCAN, OPTICS

class CosmicWebSegmenter:
    # AQUI ESTÁ A CORREÇÃO: Parâmetros estritos do Grid Search
    def __init__(self, s_los=0.5, min_samples=5, xi=0.01):
        self.s_los = s_los
        
        # 1. DBSCAN Padrão
        self.dbscan = DBSCAN(eps=2.0, min_samples=min_samples, metric='euclidean')
        
        # 2. OPTICS Padrão 
        self.optics = OPTICS(min_samples=min_samples, metric='euclidean', cluster_method='xi', xi=xi)
        
        # 3. sOPTICS (Implementação otimizada)
        self.soptics = OPTICS(min_samples=min_samples, metric='euclidean', algorithm='kd_tree', cluster_method='xi', xi=xi)

    def fit_predict(self, data_path):
        print("A carregar coordenadas pré-processadas...")
        df = pd.read_csv(data_path)
        
        df['Z_radial'] = df['Z_scaled'] / self.s_los
        
        X_padrao = df[['X_transverse', 'Y_transverse', 'Z_radial']].values
        X_escalado = df[['X_transverse', 'Y_transverse', 'Z_scaled']].values

        print("\n1. A mapear topologia com DBSCAN...")
        inicio = time.time()
        df['label_dbscan'] = self.dbscan.fit_predict(X_padrao)
        print(f"   -> Tempo: {time.time() - inicio:.4f} segundos")

        print("2. A mapear topologia com OPTICS...")
        inicio = time.time()
        self.optics.fit(X_padrao)
        df['label_optics'] = self.optics.labels_
        print(f"   -> Tempo: {time.time() - inicio:.4f} segundos")

        print("3. A mapear topologia com sOPTICS...")
        inicio = time.time()
        self.soptics.fit(X_escalado)
        df['label_soptics'] = self.soptics.labels_
        print(f"   -> Tempo: {time.time() - inicio:.4f} segundos")

        df = df.drop(columns=['Z_radial'])
        
        return df

if __name__ == "__main__":
    segmenter = CosmicWebSegmenter(s_los=0.5, min_samples=5, xi=0.01)
    
    resultados = segmenter.fit_predict("../data/sdss_prepared.csv")
    resultados.to_csv("../data/sdss_clusters_final.csv", index=False)
    print("\nFicheiro final gerado com as predições dos 3 modelos (sdss_clusters_final.csv).")
