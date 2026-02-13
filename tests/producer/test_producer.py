import requests

def test_health():
    r = requests.get("http://localhost:8000/health")
    assert r.status_code == 200

def test_event_track():
    payload = {
        "user_id": 10,
        "event_type": "login",
        "timestamp": "2024-10-27T10:00:00",
        "metadata": {"test": True}
    }
    r = requests.post(
        "http://localhost:8000/api/v1/events/track",
        json=payload
    )
    assert r.status_code == 202
