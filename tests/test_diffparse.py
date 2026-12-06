"""Tests for diff parsing."""

import unittest

from proofgate.diffparse import changed_files, parse_diff

SAMPLE = """diff --git a/src/app.py b/src/app.py
index 1234567..89abcde 100644
--- a/src/app.py
+++ b/src/app.py
@@ -10,0 +11,2 @@
+import nonexistent_pkg
+from another_fake import thing
diff --git a/tests/test_app.py b/tests/test_app.py
--- a/tests/test_app.py
+++ b/tests/test_app.py
@@ -0,0 +1,3 @@
+def test_fake():
+    m = MagicMock()
+    assert m.called
"""


class TestDiffParse(unittest.TestCase):
    def test_added_lines(self):
        added = parse_diff(SAMPLE)
        self.assertEqual(len(added), 5)
        self.assertEqual(added[0].file, "src/app.py")
        self.assertEqual(added[0].line_no, 11)
        self.assertEqual(added[0].text, "import nonexistent_pkg")

    def test_test_file_detection(self):
        added = parse_diff(SAMPLE)
        self.assertFalse(added[0].is_test)
        self.assertTrue(added[3].is_test)

    def test_changed_files(self):
        self.assertEqual(changed_files(SAMPLE), ["src/app.py", "tests/test_app.py"])

    def test_no_newline_marker_ignored(self):
        diff = "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -0,0 +1 @@\n+x = 1\n\\ No newline at end of file\n"
        added = parse_diff(diff)
        self.assertEqual(len(added), 1)


if __name__ == "__main__":
    unittest.main()