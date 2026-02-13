import requests

def test_consumer_health():
    r = requests.get("http://localhost:8001/health")
    assert r.status_code == 200
