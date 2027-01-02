import os
import unittest
import database
from dashboard import app

class TestPironmanHomelab(unittest.TestCase):
    def setUp(self):
        # Point database module to an isolated temporary test DB
        self.test_db = "/tmp/test_telemetry.db"
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        database.DB_PATH = self.test_db
        database.init_db()

        # Configure Flask's built-in test client
        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_insert_and_fetch_metrics(self):
        database.insert_metric(
            "2027-01-01 12:00:00", 34.5, 94.1, 3.8, 16.0, 23.8, 67.5, 457.9, 14.7
        )
        rows = database.get_recent_metrics(limit=5)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["cpu_temp_c"], 34.5)
        self.assertEqual(rows[0]["ram_percent"], 23.8)

    def test_24h_stats_aggregation(self):
        from datetime import datetime
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        database.insert_metric(now, 30.0, 86.0, 3.0, 16.0, 18.8, 67.5, 457.9, 14.7)
        database.insert_metric(now, 40.0, 104.0, 4.0, 16.0, 25.0, 67.5, 457.9, 14.7)

        stats = database.get_24h_stats()
        self.assertEqual(stats["sample_count"], 2)
        self.assertEqual(stats["avg_temp_c"], 35.0)
        self.assertEqual(stats["max_temp_c"], 40.0)

    def test_api_metrics_endpoint(self):
        response = self.client.get("/api/metrics")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "ok")
        self.assertIn("cpu", data)
        self.assertIn("ram", data)
        self.assertIn("nvme", data)

    def test_api_history_endpoint(self):
        database.insert_metric(
            "2027-01-01 12:05:00", 33.0, 91.4, 3.5, 16.0, 21.9, 67.5, 457.9, 14.7
        )
        response = self.client.get("/api/history?limit=5")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["records"][0]["cpu_temp_c"], 33.0)

if __name__ == "__main__":
    unittest.main()
