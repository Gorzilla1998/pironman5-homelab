import csv
import os
import shutil
from datetime import datetime

LOG_FILE = "/home/gorzilla1998/pironman5-homelab/health_log.csv"

def get_cpu_temp():
    with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
        temp_c = int(f.read().strip()) / 1000.0
    temp_f = (temp_c * 9 / 5) + 32
    return round(temp_c, 1), round(temp_f, 1)

def get_ram_usage():
    mem = {}
    with open("/proc/meminfo", "r") as f:
        for line in f:
            parts = line.split()
            mem[parts[0].rstrip(":")] = int(parts[1])
    total_gb = mem["MemTotal"] / (1024 ** 2)
    avail_gb = mem["MemAvailable"] / (1024 ** 2)
    used_gb = total_gb - avail_gb
    percent = (used_gb / total_gb) * 100
    return round(used_gb, 2), round(total_gb, 2), round(percent, 1)

def get_nvme_usage():
    total, used, free = shutil.disk_usage("/")
    total_gb = total / (1024 ** 3)
    used_gb = used / (1024 ** 3)
    percent = (used / total) * 100
    return round(used_gb, 1), round(total_gb, 1), round(percent, 1)

def log_metrics(timestamp, c, f, ram_used, ram_total, ram_pct, disk_used, disk_total, disk_pct):
    file_exists = os.path.isfile(LOG_FILE)
    with open(LOG_FILE, "a", newline="") as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow([
                "Timestamp", "CPU_Temp_C", "CPU_Temp_F",
                "RAM_Used_GB", "RAM_Total_GB", "RAM_Percent",
                "NVMe_Used_GB", "NVMe_Total_GB", "NVMe_Percent"
            ])
        writer.writerow([
            timestamp, c, f,
            ram_used, ram_total, ram_pct,
            disk_used, disk_total, disk_pct
        ])

if __name__ == "__main__":
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c, f = get_cpu_temp()
    ram_used, ram_total, ram_pct = get_ram_usage()
    disk_used, disk_total, disk_pct = get_nvme_usage()

    log_metrics(now, c, f, ram_used, ram_total, ram_pct, disk_used, disk_total, disk_pct)

    print(f"=== Pironman 5 Health Check ({now}) ===")
    print(f"CPU Temp : {c}°C ({f}°F)")
    print(f"RAM Usage: {ram_used} GB / {ram_total} GB ({ram_pct}%)")
    print(f"NVMe Disk: {disk_used} GB / {disk_total} GB ({disk_pct}%)")
    print(f"Logged to: {LOG_FILE}")
