import numpy as np
from sklearn.cluster import cluster_optics_xi #teste!
import cupy as cp

def extract_parent_clusters(optics_model, min_cluster_size=2, xi=0.05):
    """
    Idêntico ao Dia 2. Extrai clusters de nível superior da árvore do OPTICS.
    """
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

def get_soptics_metric(s_los=0.5):
    """
    Returns custom metrics function for sOPTICS (Dia 3).
    Diferente do Dia 2, os dados observacionais reais não estão perfeitamente
    alinhados com o eixo Z puro. A linha de visão é radial a partir da origem (0,0,0).
    """
    def soptics_metric(u, v):
        # O vetor que liga as duas galáxias
        vec_d = u - v
        
        # O vetor médio da posição das galáxias (linha de visão radial)
        vec_r = (u + v) / 2.0
        norm_r = np.linalg.norm(vec_r)
        
        # Se norm_r for 0 (estamos na origem), a distância é simplesmente a norma de d
        if norm_r == 0:
            return np.linalg.norm(vec_d)
            
        unit_r = vec_r / norm_r
        
        # Componente da distância paralela à linha de visão (Line Of Sight)
        d_los = np.dot(vec_d, unit_r)
        
        # Componente da distância transversal à linha de visão (Teorema de Pitágoras)
        # Proteção contra erros de precisão flutuante que podem dar número negativo muito próximo de 0
        d_transverse_sq = max(0, np.dot(vec_d, vec_d) - d_los**2)
        
        # Aplicamos o fator de escala (s_los) APENAS na componente radial (linha de visão)
        d_los_scaled = s_los * abs(d_los)
        
        # Distância final recalculada
        return np.sqrt(d_transverse_sq + d_los_scaled**2)
        
    return soptics_metric

def compute_soptics_dist_matrix_gpu(X, s_los=0.5):
    """
    Calcula a matriz de distâncias do sOPTICS rodando 100% na GPU.
    Utiliza uma abordagem de repetição otimizada para evitar
    estouro de memória (VRAM) em datasets grandes.
    """
    N = X.shape[0]
    # Envia os dados para a VRAM da GPU em float32 (muito mais rápido)
    X_gpu = cp.asarray(X, dtype=cp.float32)
    dist_matrix = cp.zeros((N, N), dtype=cp.float32)

    for i in range(N):
        u = X_gpu[i]
        
        # Matemática vetorizada sendo executada nos milhares de núcleos da GPU
        vec_d = u - X_gpu  
        vec_r = (u + X_gpu) / 2.0  
        
        norm_r = cp.linalg.norm(vec_r, axis=1) 
        norm_r = cp.where(norm_r == 0, 1e-10, norm_r) # Proteção contra div por zero
        
        unit_r = vec_r / norm_r[:, cp.newaxis] 
        
        d_los = cp.sum(vec_d * unit_r, axis=1) 
        vec_d_sq = cp.sum(vec_d**2, axis=1) 
        
        d_transverse_sq = cp.maximum(0, vec_d_sq - d_los**2)
        d_los_scaled = s_los * cp.abs(d_los)
        
        # Preenche a linha i da matriz de distâncias
        dist_matrix[i] = cp.sqrt(d_transverse_sq + d_los_scaled**2)
        
    # Extrai o resultado da GPU de volta para a RAM comum (formato NumPy)
    return cp.asnumpy(dist_matrix)