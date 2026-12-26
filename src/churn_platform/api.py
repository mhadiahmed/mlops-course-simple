"""Serve the model with FastAPI. Completed on Day 15.

Serving means: other software can ask the model for a prediction.
GET /health  -> is the service alive?
POST /predict -> send customer facts, get churn probability.
"""
# TODO (Day 15): create the FastAPI app.
# TODO (Day 15): load the model once at startup, not per request.
# TODO (Day 15): define the request shape with Pydantic.
# TODO (Day 15): add /health and /predict endpoints.
# TODO (Day 20): log each prediction safely (no sensitive data).
