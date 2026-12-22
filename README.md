# pironman5-homelab

## Day 1: Headless SSH & GitHub Connected

## Day 2: VS Code Remote-SSH & Python Hardware Monitor
- Connected VS Code on Windows to Pironman 5 via Remote-SSH
- Built `system_monitor.py` to read live CPU temperature, RAM, and NVMe SSD stats from Linux system files

## Day 3: Automated Historical Telemetry & Linux Cron
- Upgraded `system_monitor.py` to log timestamped CPU, RAM, and NVMe metrics to `health_log.csv`
- Configured a Linux `cron` job (`crontab`) to execute hardware monitoring automatically every 5 minutes in the background
- Built `dashboard.py` using Flask to serve a live hardware dashboard over local HTTP (`Port 5000`)
- Upgraded from Flask's dev server to **Gunicorn** (production WSGI server)
- Configured a persistent Linux `systemd` service (`pironman-dashboard.service`) so the dashboard runs 24/7 and auto-starts on boot

## Day 4: Docker Containerization, Uptime Monitoring & Automated Alerts
- Installed **Docker** and **Docker Compose** on Raspberry Pi OS
- Deployed **Uptime Kuma** via `docker-compose.yml` (`Port 3001`) to actively monitor the local telemetry dashboard
- Built `alert_check.py` using Python's built-in `urllib` to evaluate thermal, RAM, and NVMe thresholds and trigger webhook/log alerts
- Added environment-variable secret management (`.env` excluded via `.gitignore`) to send live Discord webhook notifications on threshold breaches and service outages
- Added CLI flag support (`--summary` via `sys.argv`) and a daily 8:00 AM `cron` job to post automated daily health reports to Discord

## Day 5: SQLite Relational Database & JSON REST API
- Built `database.py` using Python's `sqlite3` with a timestamp-indexed `metrics` table (`telemetry.db` excluded via `.gitignore`)
- Migrated `system_monitor.py` and `dashboard.py` from flat CSV files to structured SQL `INSERT` and `SELECT` queries
- Exposed `/api/metrics` and `/api/history` JSON REST API endpoints via Flask `jsonify`
- Upgraded `alert_check.py --summary` with SQL aggregations (`AVG`, `MAX`, `COUNT`) to report 24-hour thermal and memory trends to Discord
