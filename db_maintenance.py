import glob
import os
import sqlite3
from datetime import datetime

BASE_DIR = "/home/gorzilla1998/pironman5-homelab"
DB_PATH = os.path.join(BASE_DIR, "telemetry.db")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
RETENTION_DAYS = 30
MAX_BACKUPS = 5

def backup_database():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(BACKUP_DIR, f"telemetry_{stamp}.db")

    with sqlite3.connect(DB_PATH) as src, sqlite3.connect(backup_path) as dst:
        src.backup(dst)

    print(f"Created hot backup: {backup_path}")

    backups = sorted(glob.glob(os.path.join(BACKUP_DIR, "telemetry_*.db")))
    for old_file in backups[:-MAX_BACKUPS]:
        os.remove(old_file)
        print(f"Removed old backup: {old_file}")

def prune_old_records():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "DELETE FROM metrics WHERE timestamp < datetime('now', 'localtime', ?)",
            (f"-{RETENTION_DAYS} days",)
        )
        deleted = cursor.rowcount
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("VACUUM")
    print(f"Pruned {deleted} records older than {RETENTION_DAYS} days and ran VACUUM.")

if __name__ == "__main__":
    backup_database()
    prune_old_records()
