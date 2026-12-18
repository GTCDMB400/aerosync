"""Legacy Day-6 API checks — superseded by test_thin_api_contract.py.

Kept as an explicit skip so old docs/links do not reintroduce mismatched
expectations (health status string, PUT vs POST, unauthenticated routes).
"""

import unittest

import pytest


@pytest.mark.skip(reason="Superseded by tests/test_thin_api_contract.py (auth + online status)")
class TestDay6APIRoutes(unittest.TestCase):
    def test_placeholder(self):
        self.fail("unreachable")
