"""Settings for the project. Completed on Day 10.

Idea: paths and names live in one place.
Other files import them. Nobody hard-codes a path.
"""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "churn.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "model.joblib"
RANDOM_STATE = 42
IDENTIFIER = "customer_id"
LABEL = "churned"
NUMERIC_FEATURES = [
    "tenure_months",
    "monthly_charges",
    "support_tickets",
    "late_payments",
    "usage_hours",
]
CATEGORICAL_FEATURES = ["contract_type"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
THRESHOLD = 0.5

# TODO (Day 11): add EXPECTED_COLUMNS, NUMERIC_RANGES,
# ALLOWED_CONTRACT_TYPES, ALLOWED_LABEL_VALUES.
# TODO (Day 10): write in notes why THRESHOLD is a business choice.
