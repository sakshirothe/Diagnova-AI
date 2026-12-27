import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError


BASE = "http://127.0.0.1:8001"


def request(path: str, payload: dict | None = None) -> tuple[int, dict]:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(BASE + path, data=data, headers=headers)
    try:
        with urlopen(req, timeout=10) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


def test_real_samples_and_predictions() -> None:
    routes = {"ckd": "/predict/ckd", "diabetes": "/predict/diabetes", "cvd": "/predict/cardiovascular"}
    for condition, route in routes.items():
        status, samples = request(f"/samples/{condition}")
        assert status == 200
        for label in ("positive", "negative"):
            status, result = request(route, samples[label])
            assert status == 200, result
            expected = "Positive" if label == "positive" else "Negative"
            assert result["predicted_class"] == expected, (condition, label, result)


def test_validation_and_health() -> None:
    status, health = request("/health")
    assert status == 200
    assert set(health["models"]) == {"ckd", "diabetes", "cvd"}

    status, result = request("/predict/diabetes", {})
    assert status == 422

    status, result = request("/predict/cvd", {"age": -1})
    assert status == 422


if __name__ == "__main__":
    test_real_samples_and_predictions()
    test_validation_and_health()
    print("Diagnova AI endpoint tests passed")
