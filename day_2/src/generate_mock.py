import pandas as pd
import numpy as np
import os

def main():
    input_path = "../data/millennium.csv"
    output_path = "../data/millennium_mock.csv"

    if not os.path.exists(input_path):
        print(f"Error: {input_path} not found.")
        return

    df = pd.read_csv(input_path, comment="#")
    
    X = df[["x", "y", "z"]].values
    true_labels = df["haloId"].values

    np.random.seed(42)
    
    unique_halos = np.unique(true_labels)

    for halo_id in unique_halos:
        if halo_id == -1:
            continue
            
        mask = (true_labels == halo_id)
        
        stretch = np.random.normal(loc=0.0, scale=0.4, size=mask.sum())
        
        X[mask, 2] += stretch

    df_mock = df.copy()
    df_mock["z"] = X[:, 2]

    df_mock.to_csv(output_path, index=False)

if __name__ == "__main__":
    main()