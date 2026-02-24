import psutil
from flask import Flask, render_template, jsonify
import threading
import time
from prometheus_client import start_http_server, Gauge

app = Flask(__name__)

# Prometheus gauges
cpu_gauge = Gauge('cpu_usage_percent', 'CPU usage %')
ram_gauge = Gauge('ram_usage_percent', 'RAM usage %')

# Shared latest snapshot
stats = {'cpu': 0.0, 'ram': 0.0, 'cores': [], 'mem': {}, 'uptime': 0, 'history': []}
HISTORY_MAX = 60

def collect_metrics():
    '''Background thread: sample CPU/RAM every 1 second.'''
    while True:
        cpu = psutil.cpu_percent(interval=1)
        cores = psutil.cpu_percent(percpu=True)
        ram = psutil.virtual_memory()
        cpu_gauge.set(cpu)
        ram_gauge.set(ram.percent)
        stats['cpu'] = cpu
        stats['ram'] = ram.percent
        stats['cores'] = cores
        stats['mem'] = {
            'used': round(ram.used / (1024**3), 1),
            'total': round(ram.total / (1024**3), 1)
        }
        stats['uptime'] = int(time.time() - psutil.boot_time())
        stats['history'].append({'ts': time.time(), 'cpu': cpu, 'ram': ram.percent})
        if len(stats['history']) > HISTORY_MAX:
            stats['history'] = stats['history'][-HISTORY_MAX:]

# Start collector + Prometheus on import (works for both gunicorn and direct run)
start_http_server(9100)
threading.Thread(target=collect_metrics, daemon=True).start()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats')
def api_stats():
    return jsonify(stats)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
