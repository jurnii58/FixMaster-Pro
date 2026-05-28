import requests

BASE = 'http://localhost:5001/api'

def test_config():
    r = requests.get(f"{BASE}/config", timeout=5)
    assert r.status_code == 200

def test_empleados():
    r = requests.get(f"{BASE}/empleados", timeout=5)
    assert r.status_code == 200
