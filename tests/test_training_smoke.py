from churn_platform.data import load_data, split_data
from churn_platform.train import train_model


def train_small_model():
    df = load_data().sample(n=600, random_state=42)
    x_train, x_val, x_test, y_train, y_val, y_test = split_data(df)
    model = train_model(x_train, y_train)
    return model, x_val


def test_training_smoke_predictions():
    model, x_val = train_small_model()
    predictions = model.predict(x_val)
    assert len(predictions) == 120
    assert set(predictions) <= {0, 1}


def test_training_smoke_probabilities():
    model, x_val = train_small_model()
    probabilities = model.predict_proba(x_val)[:, 1]
    assert probabilities.min() >= 0.0
    assert probabilities.max() <= 1.0
