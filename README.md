##This is a web application to track CPU and Memory load.

Keep an eye on your system's CPU and RAM usage through a clean web interface. Built with Flask, powered by psutil, and ready to deploy anywhere with Docker.

---

### What You Get

- A live dashboard at `localhost:5000` showing CPU and RAM percentages
- A JSON API at `/api/stats` with current readings and 60-point history
- Prometheus-compatible metrics at port `9100` for production monitoring
- One-command deployment to Google Cloud via Ansible

---

### Running It

**Bare metal:**
```bash
pip install -r requirements.txt
python core.py
```

**Containerized:**
```bash
docker compose up --build
```

Both options give you the dashboard at http://localhost:5000

---

### How It Works

`core.py` runs a background thread that samples CPU and RAM every second using `psutil`. The readings are exposed three ways:

1. **Web dashboard** (port 5000) — auto-refreshing HTML page
2. **JSON API** (port 5000/api/stats) — for programmatic access
3. **Prometheus exporter** (port 9100) — for scraping into Prometheus/Grafana

Docker Compose bundles the app with a Prometheus instance (port 9090) that scrapes metrics automatically.

---

### Files at a Glance

| File | What it does |
|------|-------------|
| `core.py` | App entry point — Flask routes, metrics collector, Prometheus gauges |
| `Dockerfile` | Builds a slim Python image, runs gunicorn in production |
| `docker-compose.yaml` | Orchestrates the app + Prometheus as two containers |
| `prometheus.yml` | Tells Prometheus where to scrape (the app on port 9100) |
| `templates/index.html` | Dashboard UI with live-updating values and canvas chart |
| `ansible/deploy.yml` | Playbook that copies files to a server and starts containers |
| `ansible/inventory.ini` | List of target servers with SSH credentials |
| `ansible/vars.yml` | Configurable app settings (install path) |

---

### How to run

This installation instruction is only for Compute Engine, you can also use GKE but in my opinion it's overkill (unless you want to add more features)

Start with creatng a VM, open the ports, then let Ansible do the rest.

```bash
# Create VM with Docker
gcloud compute instances create cpumem-monitor \
  --zone=$your_zone --machine-type=e2-small \
  --image-family=ubuntu-2204-lts --image-project=ubuntu-os-cloud \
  --tags=monitor \
  --metadata=startup-script='#!/bin/bash
    apt update && apt install -y docker.io docker-compose-v2'

# Open ports
gcloud compute firewall-rules create allow-monitor \
  --allow=tcp:5000,tcp:9090,tcp:9100 --target-tags=monitor

# Get the external IP
gcloud compute instances describe cpumem-monitor \
  --zone='$your_zone' \
  --format='get(networkInterfaces[0].accessConfigs[0].natIP)'
```

Add that IP to `ansible/inventory.ini`, then:

```bash
cd ansible && ansible-playbook deploy.yml
```

Visit `http://<your-ip>:5000` and you're live.

---

### Don't forget to stop/delete instances and firewall rules.

```bash
gcloud compute instances delete cpumem-monitor --zone=$your_zone
gcloud compute firewall-rules delete allow-monitor
```
