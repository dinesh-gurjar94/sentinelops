import app as application
client = application.app.test_client()

def test_home():
    assert client.get('/').json['application'] == 'SentinelOps'

def test_health():
    assert client.get('/health').json['status'] == 'healthy'

def test_successful_order(monkeypatch):
    monkeypatch.setattr(application, 'FAILURE_RATE', 0)
    assert client.get('/api/orders').status_code == 200

def test_failed_order(monkeypatch):
    monkeypatch.setattr(application, 'FAILURE_RATE', 1)
    assert client.get('/api/orders').status_code == 500

def test_metrics():
    response = client.get('/metrics')
    assert response.status_code == 200
    assert b'sentinelops_http_requests_total' in response.data
