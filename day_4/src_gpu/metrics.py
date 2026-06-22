from collections import Counter, defaultdict #teste!

def calculate_soft_criteria(true_labels, pred_labels, m_min=5):
    pred_counts = Counter(pred_labels)
    true_counts = Counter(true_labels)

    valid_preds_strict = [k for k, v in pred_counts.items() if k != -1 and v >= m_min]
    valid_preds_all = [k for k, v in pred_counts.items() if k != -1]
    valid_trues = {k for k, v in true_counts.items() if v >= m_min}

    if len(valid_preds_strict) == 0 or len(valid_trues) == 0:
        return 0.0, 0.0

    pred_indices = defaultdict(set)
    true_indices = defaultdict(set)

    for idx, (p_lab, t_lab) in enumerate(zip(pred_labels, true_labels)):
        if p_lab != -1:
            pred_indices[p_lab].add(idx)
        if t_lab in valid_trues:
            true_indices[t_lab].add(idx)

    pure_groups_strict = 0
    recovered_true_groups = set()

    for p_lab in valid_preds_all:
        p_set = pred_indices[p_lab]
        is_pure = False

        for t_lab in valid_trues:
            t_set = true_indices[t_lab]
            intersection = len(p_set.intersection(t_set))

            if intersection / len(p_set) >= 2 / 3:
                is_pure = True

                if intersection / len(t_set) >= 1 / 2:
                    recovered_true_groups.add(t_lab)

        if is_pure and p_lab in valid_preds_strict:
            pure_groups_strict += 1

    purity_rate = pure_groups_strict / len(valid_preds_strict)
    recovery_rate = len(recovered_true_groups) / len(valid_trues)

    return purity_rate, recovery_rate