from datetime import datetime
from flask import Flask, jsonify, render_template_string, request
from database import get_recent_metrics
from system_monitor import get_cpu_temp, get_ram_usage, get_nvme_usage

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Pironman 5 Telemetry</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; padding: 30px; }
        h1 { color: #22c55e; margin-bottom: 5px; }
        .subtitle { color: #94a3b8; margin-bottom: 25px; }
        .cards { display: flex; gap: 20px; margin-bottom: 30px; flex-wrap: wrap; }
        .card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 20px; min-width: 200px; flex: 1; }
        .card h3 { margin: 0 0 10px 0; color: #94a3b8; font-size: 13px; text-transform: uppercase; }
        .card p { margin: 0; font-size: 24px; font-weight: bold; color: #38bdf8; }
        .controls { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
        select { background: #1e293b; color: #f8fafc; border: 1px solid #334155; padding: 8px 12px; border-radius: 6px; font-size: 14px; }
        .charts { display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .chart-box { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 20px; }
        table { width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 8px; overflow: hidden; }
        th, td { padding: 12px 15px; text-align: left; border-bottom: 1px solid #334155; }
        th { background: #334155; color: #22c55e; }
        a { color: #38bdf8; text-decoration: none; }
    </style>
</head>
<body>
    <h1>Pironman 5 Live Server Dashboard</h1>
    <p class="subtitle">
        Live Chart.js Telemetry &bull; Powered by SQLite &bull; JSON API:
        <a href="/api/metrics">/api/metrics</a> &bull; <a href="/api/history">/api/history</a>
    </p>

    <div class="cards">
        <div class="card">
            <h3>CPU Temperature</h3>
            <p id="cpu-val">{{ temp_c }}°C ({{ temp_f }}°F)</p>
        </div>
        <div class="card">
            <h3>RAM Usage</h3>
            <p id="ram-val">{{ ram_used }} / {{ ram_total }} GB ({{ ram_pct }}%)</p>
        </div>
        <div class="card">
            <h3>NVMe Storage</h3>
            <p id="nvme-val">{{ disk_used }} / {{ disk_total }} GB ({{ disk_pct }}%)</p>
        </div>
    </div>

    <div class="controls">
        <h2 style="margin:0;">Historical Telemetry Trends</h2>
        <div>
            <label for="rangeSelect" style="color:#94a3b8; margin-right:8px;">Time Window:</label>
            <select id="rangeSelect" onchange="loadCharts()">
                <option value="12">Last 1 Hour (12 pts)</option>
                <option value="72" selected>Last 6 Hours (72 pts)</option>
                <option value="288">Last 24 Hours (288 pts)</option>
            </select>
        </div>
    </div>

    <div class="charts">
        <div class="chart-box">
            <canvas id="tempChart"></canvas>
        </div>
        <div class="chart-box">
            <canvas id="ramChart"></canvas>
        </div>
    </div>

    <h2>Recent SQLite Telemetry Records (Last 10 Entries)</h2>
    <table>
        <tr>
            <th>Timestamp</th>
            <th>Temp (°C / °F)</th>
            <th>RAM Used</th>
            <th>NVMe Used</th>
        </tr>
        {% for row in logs %}
        <tr>
            <td>{{ row["timestamp"] }}</td>
            <td>{{ row["cpu_temp_c"] }}°C ({{ row["cpu_temp_f"] }}°F)</td>
            <td>{{ row["ram_used_gb"] }} / {{ row["ram_total_gb"] }} GB ({{ row["ram_percent"] }}%)</td>
            <td>{{ row["nvme_used_gb"] }} / {{ row["nvme_total_gb"] }} GB ({{ row["nvme_percent"] }}%)</td>
        </tr>
        {% endfor %}
    </table>

    <script>
        let tempChart, ramChart;

        async function refreshLiveCards() {
            const res = await fetch('/api/metrics');
            const data = await res.json();
            document.getElementById('cpu-val').textContent = `${data.cpu.temp_c}°C (${data.cpu.temp_f}°F)`;
            document.getElementById('ram-val').textContent = `${data.ram.used_gb} / ${data.ram.total_gb} GB (${data.ram.percent}%)`;
            document.getElementById('nvme-val').textContent = `${data.nvme.used_gb} / ${data.nvme.total_gb} GB (${data.nvme.percent}%)`;
        }

        async function loadCharts() {
            const limit = document.getElementById('rangeSelect').value;
            const res = await fetch(`/api/history?limit=${limit}`);
            const data = await res.json();
            const records = data.records.reverse();

            const labels = records.map(r => r.timestamp.slice(11, 16));
            const temps = records.map(r => r.cpu_temp_c);
            const rams = records.map(r => r.ram_percent);

            if (tempChart) tempChart.destroy();
            if (ramChart) ramChart.destroy();

            tempChart = new Chart(document.getElementById('tempChart'), {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'CPU Temp (°C)',
                        data: temps,
                        borderColor: '#22c55e',
                        backgroundColor: 'rgba(34, 197, 94, 0.15)',
                        fill: true,
                        tension: 0.3
                    }]
                },
                options: {
                    responsive: true,
                    plugins: { legend: { labels: { color: '#f8fafc' } } },
                    scales: {
                        x: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' } },
                        y: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' } }
                    }
                }
            });

            ramChart = new Chart(document.getElementById('ramChart'), {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'RAM Usage (%)',
                        data: rams,
                        borderColor: '#38bdf8',
                        backgroundColor: 'rgba(56, 189, 248, 0.15)',
                        fill: true,
                        tension: 0.3
                    }]
                },
                options: {
                    responsive: true,
                    plugins: { legend: { labels: { color: '#f8fafc' } } },
                    scales: {
                        x: { ticks: { color: '#94a3b8' }, grid: { color: '#334155' } },
                        y: { min: 0, max: 100, ticks: { color: '#94a3b8' }, grid: { color: '#334155' } }
                    }
                }
            });
        }

        loadCharts();
        setInterval(() => { refreshLiveCards(); loadCharts(); }, 30000);
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    c, f = get_cpu_temp()
    ram_used, ram_total, ram_pct = get_ram_usage()
    disk_used, disk_total, disk_pct = get_nvme_usage()
    recent_logs = get_recent_metrics(limit=10)

    return render_template_string(
        HTML_PAGE,
        temp_c=c, temp_f=f,
        ram_used=ram_used, ram_total=ram_total, ram_pct=ram_pct,
        disk_used=disk_used, disk_total=disk_total, disk_pct=disk_pct,
        logs=recent_logs
    )

@app.route("/api/metrics")
def api_metrics():
    c, f = get_cpu_temp()
    ram_used, ram_total, ram_pct = get_ram_usage()
    disk_used, disk_total, disk_pct = get_nvme_usage()

    return jsonify({
        "status": "ok",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu": {"temp_c": c, "temp_f": f},
        "ram": {"used_gb": ram_used, "total_gb": ram_total, "percent": ram_pct},
        "nvme": {"used_gb": disk_used, "total_gb": disk_total, "percent": disk_pct}
    })

@app.route("/api/history")
def api_history():
    limit = request.args.get("limit", default=10, type=int)
    limit = max(1, min(limit, 500))
    records = get_recent_metrics(limit=limit)
    return jsonify({"count": len(records), "records": records})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
