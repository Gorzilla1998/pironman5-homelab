import json
import os
import sys
import urllib.request
from datetime import datetime
from database import get_24h_stats
from system_monitor import get_cpu_temp, get_ram_usage, get_nvme_usage

MAX_TEMP_C = 75.0
MAX_RAM_PCT = 90.0
MAX_DISK_PCT = 85.0

BASE_DIR = "/home/gorzilla1998/pironman5-homelab"
ALERT_LOG = os.path.join(BASE_DIR, "alerts.log")
ENV_FILE = os.path.join(BASE_DIR, ".env")

def load_webhook_url():
    if os.path.isfile(ENV_FILE):
        with open(ENV_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line.startswith("DISCORD_WEBHOOK_URL="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

def post_to_discord(text):
    webhook_url = load_webhook_url()
    if webhook_url:
        data = json.dumps({"content": text}).encode("utf-8")
        req = urllib.request.Request(
            webhook_url,
            data=data,
            headers={"Content-Type": "application/json", "User-Agent": "PironmanMonitor/1.0"}
        )
        urllib.request.urlopen(req, timeout=10)

def send_alert(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{timestamp}] ALERT: {message}\n"
    print(entry.strip())

    with open(ALERT_LOG, "a") as f:
        f.write(entry)

    post_to_discord(f"🚨 **Pironman 5 Alert:** {message}")

if __name__ == "__main__":
    c, f = get_cpu_temp()
    ram_used, ram_total, ram_pct = get_ram_usage()
    disk_used, disk_total, disk_pct = get_nvme_usage()

    if "--summary" in sys.argv:
        stats = get_24h_stats()
        summary = (
            f"✅ **Pironman 5 Daily Health Summary**\n"
            f"• **Current CPU Temp:** {c}°C ({f}°F)\n"
            f"• **24h Temp (Avg / Peak):** {stats['avg_temp_c']}°C / {stats['max_temp_c']}°C ({stats['sample_count']} samples)\n"
            f"• **RAM Usage:** {ram_used} / {ram_total} GB ({ram_pct}% | 24h Peak: {stats['max_ram_pct']}%)\n"
            f"• **NVMe Storage:** {disk_used} / {disk_total} GB ({disk_pct}%)"
        )
        post_to_discord(summary)
        print("Sent SQL-aggregated daily summary to Discord.")
    else:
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
