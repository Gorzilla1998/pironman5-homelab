import os
import sqlite3

BASE_DIR = "/home/gorzilla1998/pironman5-homelab"
DB_PATH = os.path.join(BASE_DIR, "telemetry.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                cpu_temp_c REAL NOT NULL,
                cpu_temp_f REAL NOT NULL,
                ram_used_gb REAL NOT NULL,
                ram_total_gb REAL NOT NULL,
                ram_percent REAL NOT NULL,
                nvme_used_gb REAL NOT NULL,
                nvme_total_gb REAL NOT NULL,
                nvme_percent REAL NOT NULL
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_metrics_timestamp
            ON metrics (timestamp)
        """)

def insert_metric(timestamp, c, f, ram_used, ram_total, ram_pct, disk_used, disk_total, disk_pct):
    init_db()
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO metrics (
                timestamp, cpu_temp_c, cpu_temp_f,
                ram_used_gb, ram_total_gb, ram_percent,
                nvme_used_gb, nvme_total_gb, nvme_percent
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (timestamp, c, f, ram_used, ram_total, ram_pct, disk_used, disk_total, disk_pct))

def get_recent_metrics(limit=10):
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM metrics ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [dict(row) for row in rows]

def get_24h_stats():
    init_db()
    with get_connection() as conn:
        row = conn.execute("""
            SELECT
                COUNT(*) AS sample_count,
                ROUND(AVG(cpu_temp_c), 1) AS avg_temp_c,
                ROUND(MAX(cpu_temp_c), 1) AS max_temp_c,
                ROUND(AVG(ram_percent), 1) AS avg_ram_pct,
                ROUND(MAX(ram_percent), 1) AS max_ram_pct
            FROM metrics
            WHERE timestamp >= datetime('now', 'localtime', '-24 hours')
        """).fetchone()
    return dict(row)

