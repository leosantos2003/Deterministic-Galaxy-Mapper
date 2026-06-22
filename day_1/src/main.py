import pandas as pd
from sklearn.cluster import DBSCAN, OPTICS

from metrics import calculate_soft_criteria
from clustering import extract_parent_clusters

def main():
    df = pd.read_csv("../data/millennium.csv", comment="#")
    X = df[["x", "y", "z"]].values
    true_labels = df["haloId"].values

    dbscan_model = DBSCAN(eps=0.2, min_samples=2, metric="euclidean")
    dbscan_preds = dbscan_model.fit_predict(X)
    db_purity, db_recovery = calculate_soft_criteria(true_labels, dbscan_preds, m_min=5)
    
    print("DBSCAN:")
    print(f"Purity:   {db_purity * 100:.1f}%")
    print(f"Recovery: {db_recovery * 100:.1f}%\n")

    optics_model = OPTICS(
        max_eps=0.25,
        min_samples=3,
        metric="euclidean",
        cluster_method="dbscan",
    )
    optics_model.fit(X)
    op_preds = extract_parent_clusters(optics_model, min_cluster_size=2, xi=0.05)
    op_purity, op_recovery = calculate_soft_criteria(true_labels, op_preds, m_min=5)
    
    print("OPTICS:")
    print(f"Purity:   {op_purity * 100:.1f}%")
    print(f"Recovery: {op_recovery * 100:.1f}%")

if __name__ == "__main__":
    main()