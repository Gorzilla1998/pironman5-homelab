import csv
import os
from flask import Flask, render_template_string
from system_monitor import get_cpu_temp, get_ram_usage, get_nvme_usage

app = Flask(__name__)
LOG_FILE = "/home/gorzilla1998/pironman5-homelab/health_log.csv"

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Pironman 5 Telemetry</title>
    <meta http-equiv="refresh" content="30">
    <style>
        body { font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; padding: 30px; }
        h1 { color: #22c55e; }
        .cards { display: flex; gap: 20px; margin-bottom: 30px; flex-wrap: wrap; }
        .card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 20px; min-width: 200px; }
        .card h3 { margin: 0 0 10px 0; color: #94a3b8; font-size: 14px; text-transform: uppercase; }
        .card p { margin: 0; font-size: 24px; font-weight: bold; color: #38bdf8; }
        table { width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 8px; overflow: hidden; }
        th, td { padding: 12px 15px; text-align: left; border-bottom: 1px solid #334155; }
        th { background: #334155; color: #22c55e; }
    </style>
</head>
<body>
    <h1>Pironman 5 Live Server Dashboard</h1>
    <p style="color:#94a3b8;">Auto-refreshes every 30 seconds | Reading live from NVMe & Linux kernel</p>

    <div class="cards">
        <div class="card">
            <h3>CPU Temperature</h3>
            <p>{{ temp_c }}°C ({{ temp_f }}°F)</p>
        </div>
        <div class="card">
            <h3>RAM Usage</h3>
            <p>{{ ram_used }} / {{ ram_total }} GB ({{ ram_pct }}%)</p>
        </div>
        <div class="card">
            <h3>NVMe Storage</h3>
            <p>{{ disk_used }} / {{ disk_total }} GB ({{ disk_pct }}%)</p>
        </div>
    </div>

    <h2>Recent Automated Cron Logs (Last 10 Entries)</h2>
    <table>
        <tr>
            <th>Timestamp</th>
            <th>Temp (°C / °F)</th>
            <th>RAM Used</th>
            <th>NVMe Used</th>
        </tr>
        {% for row in logs %}
        <tr>
            <td>{{ row[0] }}</td>
            <td>{{ row[1] }}°C ({{ row[2] }}°F)</td>
            <td>{{ row[3] }} / {{ row[4] }} GB ({{ row[5] }}%)</td>
            <td>{{ row[6] }} / {{ row[7] }} GB ({{ row[8] }}%)</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""

@app.route("/")
def home():
    c, f = get_cpu_temp()
    ram_used, ram_total, ram_pct = get_ram_usage()
    disk_used, disk_total, disk_pct = get_nvme_usage()

    recent_logs = []
    if os.path.isfile(LOG_FILE):
        with open(LOG_FILE, "r") as csvfile:
            reader = list(csv.reader(csvfile))
            if len(reader) > 1:
                recent_logs = list(reversed(reader[1:]))[:10]

    return render_template_string(
        HTML_PAGE,
        temp_c=c, temp_f=f,
        ram_used=ram_used, ram_total=ram_total, ram_pct=ram_pct,
        disk_used=disk_used, disk_total=disk_total, disk_pct=disk_pct,
        logs=recent_logs
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
