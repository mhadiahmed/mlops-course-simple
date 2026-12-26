MIN_ROC_AUC = 0.77
MIN_RECALL = 0.30


def should_promote(metrics: dict, champoin_metric: dict) -> bool:
    if metrics["roc_auc"] < MIN_ROC_AUC:
        return False
    if metrics["recall"] < MIN_RECALL:
        return False
    return not (champoin_metric is not None and metrics["roc_auc"] <= champoin_metric["roc_auc"])



champion = {"roc_auc": 0.773, "recall": 0.348}
candidate = {"roc_auc": 0.734, "recall": 0.332}

print("Promote candidate:", should_promote(candidate, champion))

better = {"roc_auc": 0.790, "recall": 0.360}
print("Promote better model:", should_promote(better, champion))
