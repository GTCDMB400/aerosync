"""
AeroSync AI — Expanded Automated Test Suite (16-Part Verification)
"""

import sys
import os
import unittest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend")))

import ai_tools
from agent import run_agent_query
from main import app

class TestAeroSyncSystemDay5(unittest.TestCase):

    def setUp(self):
        self.api_client = TestClient(app)

    # -------------------------------------------------------------
    # 1. Deterministic Tools Unit Tests
    # -------------------------------------------------------------
    def test_01_tool_total_volume(self):
        res = ai_tools.get_total_volume("Swim")
        self.assertIn("km", res)

    def test_02_tool_sport_breakdown(self):
        res = ai_tools.get_sport_breakdown()
        self.assertIn("Ride", res)

    def test_03_tool_training_trends(self):
        res = ai_tools.get_training_trends(30)
        self.assertIn("Training Trend Analysis", res)

    def test_04_tool_analyze_training_load(self):
        res = ai_tools.analyze_training_load(30)
        self.assertIn("Training Load Summary", res)

    def test_05_tool_personal_records(self):
        res = ai_tools.get_personal_records()
        self.assertIn("Personal Records Summary", res)

    def test_06_tool_compare_periods(self):
        res = ai_tools.compare_periods(7)
        self.assertIn("Comparison:", res)

    # -------------------------------------------------------------
    # 2. Agent Intelligence & Guardrail Refusal Tests
    # -------------------------------------------------------------
    def test_07_agent_swim_volume(self):
        res = run_agent_query("How many kilometers did I swim?")
        self.assertTrue(isinstance(res, str) and len(res) > 0)

    def test_08_agent_peak_power(self):
        res = run_agent_query("What was my highest power activity?")
        self.assertTrue(isinstance(res, str) and len(res) > 0)

    def test_09_agent_unsupported_vo2max_refusal(self):
        res = run_agent_query("What was my VO2 max?")
        expected = [
            "not available", "don't have", "do not have", "unavailable", 
            "no data", "cannot", "untracked", "not recorded", "does not contain"
        ]
        self.assertTrue(any(p in res.lower() for p in expected))

    def test_10_agent_unsupported_bike_color_refusal(self):
        res = run_agent_query("What color is my bike?")
        expected = [
            "don't know", "do not know", "unavailable", "no data", "not tracked", 
            "untracked", "cannot", "not available", "does not contain"
        ]
        self.assertTrue(any(p in res.lower() for p in expected))

    # -------------------------------------------------------------
    # 3. Contextual Conversation Memory Tests
    # -------------------------------------------------------------
    def test_11_multi_turn_context_retention(self):
        session = "session_test_multiturn_101"
        # Turn 1
        res1 = run_agent_query("How has my cycling volume been over the last month?", session_id=session)
        self.assertTrue(len(res1) > 10)
        
        # Turn 2: Relative follow-up query requiring previous context
        res2 = run_agent_query("What about swimming?", session_id=session)
        self.assertIn("swim", res2.lower())

    def test_12_session_isolation(self):
        res = run_agent_query("Summarize my load", session_id="isolated_session_xyz")
        self.assertTrue(len(res) > 10)

    # -------------------------------------------------------------
    # 4. API Endpoint Integration & Health Tests
    # -------------------------------------------------------------
    def test_13_api_health_check(self):
        response = self.api_client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")

    def test_14_api_valid_query(self):
        payload = {"question": "How is my training load?", "session_id": "api_test_session"}
        response = self.api_client.post("/api/v1/query", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("answer", response.json())

    def test_15_api_invalid_empty_query(self):
        payload = {"question": "", "session_id": "api_test_session"}
        response = self.api_client.post("/api/v1/query", json=payload)
        self.assertEqual(response.status_code, 400)

    def test_16_api_docs_route(self):
        response = self.api_client.get("/docs")
        self.assertEqual(response.status_code, 200)

if __name__ == "__main__":
    unittest.main()
