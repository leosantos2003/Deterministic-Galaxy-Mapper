import pandas as pd
from sklearn.cluster import DBSCAN, OPTICS
from metrics import calculate_soft_criteria
from clustering import extract_parent_clusters, get_soptics_metric #teste!

def main():
    df = pd.read_csv("../data/sdss_processed.csv")
    X = df[["x", "y", "z"]].values
    true_labels = df["haloId"].values

    print(f"Dataset carregado com {len(df)} galáxias.")

    # DBSCAN
    dbscan_model = DBSCAN(eps=2.0, min_samples=3, metric="euclidean")
    dbscan_preds = dbscan_model.fit_predict(X)
    db_purity, db_recovery = calculate_soft_criteria(true_labels, dbscan_preds, m_min=3)
    print("\nDBSCAN:")
    print(f"Purity:   {db_purity * 100:.1f}%")
    print(f"Recovery: {db_recovery * 100:.1f}%")

    # OPTICS
    optics_model = OPTICS(
        max_eps=5.0,
        min_samples=4,
        metric="euclidean",
        cluster_method="dbscan",
    )
    optics_model.fit(X)
    op_preds = extract_parent_clusters(optics_model, min_cluster_size=3, xi=0.05)
    op_purity, op_recovery = calculate_soft_criteria(true_labels, op_preds, m_min=3)
    print("\nOPTICS:")
    print(f"Purity:   {op_purity * 100:.1f}%")
    print(f"Recovery: {op_recovery * 100:.1f}%")

    # sOPTICS
    custom_metric = get_soptics_metric(s_los=0.5)
    soptics_model = OPTICS(
        max_eps=5.0,
        min_samples=6,
        metric=custom_metric,
        cluster_method="dbscan",
    )
    soptics_model.fit(X)
    sop_preds = extract_parent_clusters(soptics_model, min_cluster_size=3, xi=0.05)
    sop_purity, sop_recovery = calculate_soft_criteria(true_labels, sop_preds, m_min=3)
    print("\nsOPTICS:")
    print(f"Purity:   {sop_purity * 100:.1f}%")
    print(f"Recovery: {sop_recovery * 100:.1f}%")

    # sOPTICS optimization (Grid Search)
    best_recovery = 0
    best_purity = 0
    best_params = {}

    print("\nIniciando otimização do sOPTICS (Grid Search)...")
    for s_los_test in [0.3, 0.5, 0.7]:
        for min_samples_test in [3, 4, 5]:
            custom_metric = get_soptics_metric(s_los=s_los_test)
            soptics_model = OPTICS(
                max_eps=5.0,
                min_samples=min_samples_test,
                metric=custom_metric,
                cluster_method="dbscan",
            )
            soptics_model.fit(X)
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
