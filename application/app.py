import os
import random
from flask import Flask, jsonify, request
from prometheus_client import Counter, Histogram, make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

app = Flask(__name__)
VERSION = os.getenv('APP_VERSION', 'v1.0.0')
FAILURE_RATE = float(os.getenv('FAILURE_RATE', '0'))
REQUESTS = Counter('sentinelops_http_requests_total', 'HTTP requests', ['endpoint', 'status'])
LATENCY = Histogram('sentinelops_request_duration_seconds', 'Order request duration')

@app.after_request
def record(response):
    REQUESTS.labels(request.endpoint or 'unknown', str(response.status_code)).inc()
    return response

@app.get('/')
def home():
    return jsonify(application='SentinelOps', version=VERSION, status='running')

@app.get('/health')
def health():
    return jsonify(status='healthy')

@app.get('/api/orders')
@LATENCY.time()
def orders():
    if random.random() < FAILURE_RATE:
        return jsonify(error='Order processing failed'), 500
    return jsonify(message='Order processed successfully', version=VERSION)

app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {'/metrics': make_wsgi_app()})

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
