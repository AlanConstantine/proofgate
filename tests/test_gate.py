"""End-to-end gate tests: claims + diff + proof runs -> report."""

import json
import os
import tempfile
import unittest

from proofgate.gate import render_markdown, run_gate

CLAIMS = """## Done
- [x] add hello module -> proof: python3 -c "import hello; assert hello.greet()=='hi'"
- [x] add utils with no proof attached
- [ ] still working on docs
"""

CLEAN_DIFF = """diff --git a/hello.py b/hello.py
--- a/hello.py
+++ b/hello.py
@@ -0,0 +1,2 @@
+def greet():
+    return "hi"
"""

BAD_DIFF = """diff --git a/hello.py b/hello.py
--- a/hello.py
+++ b/hello.py
@@ -0,0 +1,2 @@
+def greet():
+    return "different"
"""

PHANTOM_DIFF = """diff --git a/hello.py b/hello.py
--- a/hello.py
+++ b/hello.py
@@ -0,0 +1,3 @@
+import totally_made_up_pkg
+def greet():
+    return "hi"
"""


class TestGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = self.tmp.name
        with open(os.path.join(self.cwd, "hello.py"), "w") as f:
            f.write('def greet():\n    return "hi"\n')

    def tearDown(self):
        self.tmp.cleanup()

    def test_passing_gate(self):
        report = run_gate(CLAIMS, CLEAN_DIFF, cwd=self.cwd)
        self.assertEqual(report.gate_result, "PASS")
        self.assertEqual(report.n_verified, 1)
        self.assertEqual(report.n_unverified, 1)
        self.assertEqual(report.unchecked, ["still working on docs"])

    def test_failing_proof_fails_gate(self):
        # the working tree does not match the claim: proof command must fail
        with open(os.path.join(self.cwd, "hello.py"), "w") as f:
            f.write('def greet():\n    return "different"\n')
        report = run_gate(CLAIMS, BAD_DIFF, cwd=self.cwd)
        self.assertEqual(report.gate_result, "FAIL")
        self.assertEqual(report.n_failed, 1)

    def test_phantom_import_blocks_gate(self):
        report = run_gate(CLAIMS, PHANTOM_DIFF, cwd=self.cwd)
        self.assertEqual(report.gate_result, "FAIL")
        checks = [f["check"] for f in report.findings]
        self.assertIn("phantom-import", checks)

    def test_fail_unverified_policy(self):
        report = run_gate(CLAIMS, CLEAN_DIFF, cwd=self.cwd)
        md = render_markdown(report, fail_unverified=True)
        self.assertIn("FAIL", md)
        self.assertEqual(report.gate_result, "FAIL")

    def test_json_serializable(self):
        report = run_gate(CLAIMS, CLEAN_DIFF, cwd=self.cwd)
        d = report.to_dict()
        json.dumps(d)  # must not raise
        self.assertEqual(d["summary"]["claims"], 2)


if __name__ == "__main__":
    unittest.main()