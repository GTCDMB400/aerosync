import unittest
from fastapi.testclient import TestClient
from main import app

class TestDay6APIRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_01_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_02_get_athlete_profile(self):
        response = self.client.get("/athlete/profile")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("ftp", data)
        self.assertIn("weight_kg", data)
        self.assertIn("name", data)

    def test_03_update_athlete_profile(self):
        # Test update FTP
        payload = {"ftp": 255.0}
        response = self.client.put("/athlete/profile", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["profile"]["ftp"], 255.0)

        # Reset back to 250.0
        self.client.put("/athlete/profile", json={"ftp": 250.0})

    def test_04_query_invalid_empty(self):
        response = self.client.post("/query", json={"query": "   ", "session_id": "test_session"})
        self.assertEqual(response.status_code, 422)

    def test_05_openapi_docs_route(self):
        response = self.client.get("/docs")
        self.assertEqual(response.status_code, 200)

if __name__ == "__main__":
    unittest.main(verbosity=2)
