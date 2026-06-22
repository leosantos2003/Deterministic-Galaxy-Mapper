import pandas as pd
import numpy as np
# 1. IMPORTAMOS O cuML PARA OS MODELOS PADRÕES (GPU)
from cuml.cluster import DBSCAN as cuDBSCAN
from cuml.cluster import OPTICS as cuOPTICS
# 2. MANTEMOS O SKLEARN PARA O MODELO COM MÉTRICA CUSTOMIZADA (CPU)
from sklearn.cluster import OPTICS as skOPTICS

from metrics import calculate_soft_criteria
from clustering import extract_parent_clusters, get_soptics_metric
from clustering import extract_parent_clusters, compute_soptics_dist_matrix_gpu

def main():
    df = pd.read_csv("../data/sdss_processed.csv")
    
    # 3. CONVERSÃO PARA FLOAT32: GPUs trabalham muito melhor e mais rápido com float32
    X = df[["x", "y", "z"]].values.astype(np.float32)
    true_labels = df["haloId"].values

    print(f"Dataset carregado com {len(df)} galáxias.")

    # ==========================================
    # DBSCAN na GPU
    # ==========================================
    dbscan_model = cuDBSCAN(eps=2.0, min_samples=3, metric="euclidean")
    dbscan_preds = dbscan_model.fit_predict(X)
    db_purity, db_recovery = calculate_soft_criteria(true_labels, dbscan_preds, m_min=3)
    print("\nDBSCAN (GPU):")
    print(f"Purity:   {db_purity * 100:.1f}%")
    print(f"Recovery: {db_recovery * 100:.1f}%")

    # ==========================================
    # OPTICS na GPU
    # ==========================================
    optics_model = cuOPTICS(
        max_eps=5.0,
        min_samples=4,
        metric="euclidean",
        cluster_method="dbscan",
    )
    optics_model.fit(X)
    
    # O cuML retorna os atributos no formato de arrays da GPU (cupy arrays). 
    # Precisamos convertê-los de volta para numpy (CPU) para a sua função de extração funcionar sem mexer nela.
    optics_model.reachability_ = optics_model.reachability_.get()
    optics_model.predecessor_ = optics_model.predecessor_.get()
    optics_model.ordering_ = optics_model.ordering_.get()

    op_preds = extract_parent_clusters(optics_model, min_cluster_size=3, xi=0.05)
    op_purity, op_recovery = calculate_soft_criteria(true_labels, op_preds, m_min=3)
    print("\nOPTICS (GPU):")
    print(f"Purity:   {op_purity * 100:.1f}%")
    print(f"Recovery: {op_recovery * 100:.1f}%")

    # ==========================================
    # sOPTICS (Matriz calculada na GPU + Árvore na CPU)
    # ==========================================
    print("\nCalculando matriz do sOPTICS na GPU...")
    # Calcula a matriz na placa de vídeo e traz pronta para cá
    dist_matrix = compute_soptics_dist_matrix_gpu(X, s_los=0.5)
    
    soptics_model = skOPTICS(
        max_eps=5.0,
        min_samples=6,
        metric="precomputed",  # <-- Avisamos que já calculamos a distância
        cluster_method="dbscan",
    )
    # Passamos a matriz de distâncias ao invés das posições brutas
    soptics_model.fit(dist_matrix) 
    
    sop_preds = extract_parent_clusters(soptics_model, min_cluster_size=3, xi=0.05)
    sop_purity, sop_recovery = calculate_soft_criteria(true_labels, sop_preds, m_min=3)
    print("sOPTICS:")
    print(f"Purity:   {sop_purity * 100:.1f}%")
    print(f"Recovery: {sop_recovery * 100:.1f}%")

    # ==========================================
    # sOPTICS optimization (Grid Search)
    # ==========================================
    best_recovery = 0
    best_purity = 0
    best_params = {}

    print("\nIniciando otimização do sOPTICS (Grid Search acelerado na GPU)...")
    for s_los_test in [0.3, 0.5, 0.7]:
        
        # 1. Calculamos a matriz na GPU uma única vez por s_los!
        dist_matrix_test = compute_soptics_dist_matrix_gpu(X, s_los=s_los_test)
        
        for min_samples_test in [3, 4, 5]:
            soptics_model = skOPTICS(
                max_eps=5.0,
                min_samples=min_samples_test,
                metric="precomputed", 
                cluster_method="dbscan",
            )
            # 2. Reaproveitamos a matriz calculada para os 3 testes de min_samples
            soptics_model.fit(dist_matrix_test) 
            sop_preds = extract_parent_clusters(soptics_model, min_cluster_size=3, xi=0.05)
            sop_purity, sop_recovery = calculate_soft_criteria(true_labels, sop_preds, m_min=3)
            
            if sop_recovery > best_recovery:
                best_recovery = sop_recovery
                best_purity = sop_purity
                best_params = {'s_los': s_los_test, 'min_samples': min_samples_test}

    print("\nOptimized sOPTICS:")
    print(f"Parameters: s_los={best_params['s_los']}, min_samples={best_params['min_samples']}")
    print(f"Purity:   {best_purity * 100:.1f}%")
    print(f"Recovery: {best_recovery * 100:.1f}%")

if __name__ == "__main__":
    main()