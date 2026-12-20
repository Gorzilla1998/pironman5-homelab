import json
import urllib.request
from datetime import datetime
from system_monitor import get_cpu_temp, get_ram_usage, get_nvme_usage

# Thresholds (Set low temporarily if you want to test an alert!)
MAX_TEMP_C = 75.0
MAX_RAM_PCT = 90.0
MAX_DISK_PCT = 85.0

# Optional: Paste a Discord Channel Webhook URL inside the quotes to get phone notifications
WEBHOOK_URL = ""
ALERT_LOG = "/home/gorzilla1998/pironman5-homelab/alerts.log"

def send_alert(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{timestamp}] ALERT: {message}\n"
    print(entry.strip())

    with open(ALERT_LOG, "a") as f:
        f.write(entry)

    if WEBHOOK_URL:
        data = json.dumps({"content": f"🚨 **Pironman 5 Alert:** {message}"}).encode("utf-8")
        req = urllib.request.Request(
            WEBHOOK_URL,
            data=data,
            headers={"Content-Type": "application/json", "User-Agent": "PironmanMonitor/1.0"}
        )
        urllib.request.urlopen(req, timeout=10)

if __name__ == "__main__":
    c, f = get_cpu_temp()
    _, _, ram_pct = get_ram_usage()
    _, _, disk_pct = get_nvme_usage()

    warnings = []
    if c > MAX_TEMP_C:
        warnings.append(f"High CPU Temp: {c}°C ({f}°F)")
    if ram_pct > MAX_RAM_PCT:
        warnings.append(f"High RAM Usage: {ram_pct}%")
    if disk_pct > MAX_DISK_PCT:
        warnings.append(f"High NVMe Disk Usage: {disk_pct}%")

    if warnings:
        send_alert(" | ".join(warnings))
    else:
        print(f"OK: Temp {c}°C | RAM {ram_pct}% | Disk {disk_pct}%")
