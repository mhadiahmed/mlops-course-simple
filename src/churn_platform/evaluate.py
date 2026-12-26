"""Measure model quality. Completed on Day 7 / Day 10.

Metrics answer: how good is the model, and in what way?
Accuracy alone can lie when classes are not balanced.
"""
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)


def evaluate_model(model, X, y) -> dict:
    """Return a dict: accuracy, precision, recall, f1, roc_auc."""
    # TODO (Day 7): write this in your exercise first.
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)[:, 1]
    return{
        "accuracy": accuracy_score(y, predictions),
        "precision": precision_score(y, predictions, zero_division=0), # type: ignore[arg-type]
        "recall": recall_score(y, predictions),
        "f1": f1_score(y, predictions),
        "roc_auc": roc_auc_score(y, probabilities)
    }

    # TODO (Day 10): move it here and import it in train.py.
    # raise NotImplementedError("Complete evaluate_model on Day 10")
