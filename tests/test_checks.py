"""Tests for the three fake-completion detectors."""

import unittest

from proofgate.checks import (
    FAIL,
    WARN,
    check_mock_masking,
    check_phantom_imports,
    check_swallowed_fallbacks,
    run_all,
)
from proofgate.diffparse import parse_diff

PHANTOM_DIFF = """diff --git a/src/pay.py b/src/pay.py
--- a/src/pay.py
+++ b/src/pay.py
@@ -0,0 +1,3 @@
+import stripe_plus_ultra
+from fakepay_sdk import Client
+import json
"""

MOCK_DIFF = """diff --git a/tests/test_pay.py b/tests/test_pay.py
--- a/tests/test_pay.py
+++ b/tests/test_pay.py
@@ -0,0 +1,5 @@
+def test_charge_works():
+    charge_mock = MagicMock()
+    with patch("pay.charge", charge_mock):
+        result = charge_mock("x")
+    assert charge_mock.call_count == 1
"""

MOCK_CLEAN_DIFF = """diff --git a/tests/test_pay.py b/tests/test_pay.py
--- a/tests/test_pay.py
+++ b/tests/test_pay.py
@@ -0,0 +1,4 @@
+def test_charge_works():
+    result = do_charge("x")
+    assert result.status == "ok"
+    assert result.amount == 100
"""

SWALLOW_DIFF = """diff --git a/src/pay.py b/src/pay.py
--- a/src/pay.py
+++ b/src/pay.py
@@ -0,0 +1,8 @@
+def load_config():
+    try:
+        return json.load(f)
+    except Exception:
+        pass
+def fetch():
+    try:
+        return api.get()
+    except Exception:
+        return None
"""


class TestPhantomImport(unittest.TestCase):
    def test_flags_missing_packages(self):
        added = parse_diff(PHANTOM_DIFF)
        findings = check_phantom_imports(added, search_paths=[])
        flagged = {f["detail"].split("`")[1] for f in findings}
        self.assertIn("stripe_plus_ultra", flagged)
        self.assertIn("fakepay_sdk", flagged)
        # stdlib not flagged
        self.assertNotIn("json", flagged)
        self.assertTrue(all(f["severity"] == FAIL for f in findings))

    def test_resolvable_package_not_flagged(self):
        diff = "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -0,0 +1 @@\n+import json\n"
        findings = check_phantom_imports(parse_diff(diff), search_paths=[])
        self.assertEqual(findings, [])


class TestMockMasking(unittest.TestCase):
    def test_mock_only_test_flagged(self):
        findings = check_mock_masking(parse_diff(MOCK_DIFF))
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["check"], "mock-masking")
        self.assertEqual(findings[0]["severity"], FAIL)

    def test_real_test_not_flagged(self):
        findings = check_mock_masking(parse_diff(MOCK_CLEAN_DIFF))
        self.assertEqual(findings, [])


class TestSwallowedFallback(unittest.TestCase):
    def test_both_patterns_flagged(self):
        findings = check_swallowed_fallbacks(parse_diff(SWALLOW_DIFF))
        self.assertEqual(len(findings), 2)
        self.assertTrue(all(f["severity"] == WARN for f in findings))

    def test_strict_escalates(self):
        added = parse_diff(SWALLOW_DIFF)
        findings = run_all(added, search_paths=[], strict=True)
        swallow = [f for f in findings if f["check"] == "swallowed-fallback"]
        self.assertTrue(all(f["severity"] == FAIL for f in swallow))


if __name__ == "__main__":
    unittest.main()