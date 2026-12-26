"""Prepare features for the model. Completed on Day 6 / Day 10.

Features are the facts the model uses.
Preprocessing means: scale numbers, turn text into numbers.
It lives in a Pipeline so training and serving do the same steps.
"""
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from churn_platform.config import CATEGORICAL_FEATURES, NUMERIC_FEATURES


def build_preprocessor(numeric_columns=None):
    """Return a ColumnTransformer: scale numeric, one-hot categorical."""
    # TODO (Day 6): build and return the ColumnTransformer.
    return ColumnTransformer([
        ("numeric", StandardScaler(),  NUMERIC_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES)
    ])
    # Hint: see the Day 6 worked example, then write it here yourself.
    # raise NotImplementedError("Complete build_preprocessor on Day 6")


def build_pipeline(classifier):
    """Return Pipeline([preprocess, classifier])."""
    # TODO (Day 10): combine build_preprocessor() with the classifier.
    prep = build_preprocessor(NUMERIC_FEATURES)
    return Pipeline([
        ("prep", prep),
        ("classifier", classifier),
    ])
    # raise NotImplementedError("Complete build_pipeline on Day 10")
