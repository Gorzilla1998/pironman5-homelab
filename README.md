# pironman5-homelab

## Day 1: Headless SSH & GitHub Connected

## Day 2: VS Code Remote-SSH & Python Hardware Monitor
- Connected VS Code on Windows to Pironman 5 via Remote-SSH
- Built `system_monitor.py` to read live CPU temperature, RAM, and NVMe SSD stats from Linux system files

## Day 3: Automated Historical Telemetry & Linux Cron
- Upgraded `system_monitor.py` to log timestamped CPU, RAM, and NVMe metrics to `health_log.csv`
- Configured a Linux `cron` job (`crontab`) to execute hardware monitoring automatically every 5 minutes in the background
