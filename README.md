# pironman5-homelab

## Day 1: Headless SSH & GitHub Connected

## Day 2: VS Code Remote-SSH & Python Hardware Monitor
- Connected VS Code on Windows to Pironman 5 via Remote-SSH
- Built `system_monitor.py` to read live CPU temperature, RAM, and NVMe SSD stats from Linux system files

## Day 3: Automated Historical Telemetry & Linux Cron
- Upgraded `system_monitor.py` to log timestamped CPU, RAM, and NVMe metrics to `health_log.csv`
- Configured a Linux `cron` job (`crontab`) to execute hardware monitoring automatically every 5 minutes in the background

## Day 4: Production Web Telemetry Dashboard (Flask + Gunicorn + Systemd)
- Built `dashboard.py` using Flask to serve a live hardware dashboard over local HTTP (`Port 5000`)
- Upgraded from Flask's dev server to **Gunicorn** (production WSGI server)
- Configured a persistent Linux `systemd` service (`pironman-dashboard.service`) so the dashboard runs 24/7 and auto-starts on boot
