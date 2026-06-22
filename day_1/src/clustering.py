import numpy as np
from sklearn.cluster import cluster_optics_xi

def extract_parent_clusters(optics_model, min_cluster_size=2, xi=0.05):
    reachability = optics_model.reachability_
    reachability = np.where(reachability == 0, np.finfo(float).eps, reachability)

    _, clusters = cluster_optics_xi(
        reachability=reachability,
        predecessor=optics_model.predecessor_,
        ordering=optics_model.ordering_,
        min_samples=optics_model.min_samples,
        min_cluster_size=min_cluster_size,
        xi=xi,
    )

    parent_clusters = []
    for i, current_cluster in enumerate(clusters):
        start, end = current_cluster[0], current_cluster[1]
        is_child = False

        for j, other_cluster in enumerate(clusters):
            if i == j:
                continue
            o_start, o_end = other_cluster[0], other_cluster[1]

            if start >= o_start and end <= o_end:
                is_child = True
                break

        if not is_child:
            parent_clusters.append((start, end))

    labels = np.full(len(optics_model.ordering_), -1)
    for cluster_id, (start, end) in enumerate(parent_clusters):
        point_indices = optics_model.ordering_[start : end + 1]
        labels[point_indices] = cluster_id

    return labels