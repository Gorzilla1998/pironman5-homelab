# pironman5-homelab

![Homelab CI](https://github.com/Gorzilla1998/pironman5-homelab/actions/workflows/ci.yml/badge.svg)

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

## Day 6: Interactive Frontend Charts & Automated Database Maintenance
- Upgraded `dashboard.py` with **Chart.js** and asynchronous JavaScript `fetch()` polling to render interactive CPU thermal and RAM trend graphs with selectable time windows
- Built `db_maintenance.py` using SQLite's online `.backup()` API, rolling backup rotation, 30-day data retention pruning, and `VACUUM` optimization
- Scheduled weekly automated database maintenance via Linux `cron` (`0 3 * * 0`)

## Day 7: Automated Unit Testing & GitHub Actions CI/CD
- Built `test_homelab.py` using Python's `unittest` framework and Flask's `test_client()` to validate SQLite schema creation, SQL aggregations, and `/api/metrics` + `/api/history` JSON endpoints
- Configured a **GitHub Actions CI pipeline** (`.github/workflows/ci.yml`) to automatically execute tests on Ubuntu Linux runners on every push to `main`
