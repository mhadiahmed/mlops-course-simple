def churn_rate(churned, total):
    return churned / total


def test_churn_rate_quarter():
    assert churn_rate(25, 100) == 0.25


def test_churn_rate_zero():
    assert churn_rate(0, 100) == 0.0
