"""Tests for claim extraction."""

import unittest

from proofgate.claims import extract_claims


class TestClaims(unittest.TestCase):
    def test_checked_box_is_claim(self):
        claims, unchecked = extract_claims("- [x] Fix the login bug\n")
        self.assertEqual(len(claims), 1)
        self.assertEqual(claims[0].text, "Fix the login bug")
        self.assertIsNone(claims[0].proof)
        self.assertEqual(unchecked, [])

    def test_unchecked_box_is_not_claim(self):
        claims, unchecked = extract_claims("- [ ] TODO: fix later\n")
        self.assertEqual(claims, [])
        self.assertEqual(unchecked, ["TODO: fix later"])

    def test_proof_suffix_arrow(self):
        claims, _ = extract_claims(
            "- [x] Add retry -> proof: pytest tests/test_http.py -q\n"
        )
        self.assertEqual(claims[0].text, "Add retry")
        self.assertEqual(claims[0].proof, "pytest tests/test_http.py -q")

    def test_proof_suffix_pipe(self):
        claims, _ = extract_claims(
            "- [x] Add retry | proof: make test\n"
        )
        self.assertEqual(claims[0].proof, "make test")

    def test_uppercase_x(self):
        claims, _ = extract_claims("- [X] Done thing\n")
        self.assertEqual(len(claims), 1)

    def test_multiple_claims_numbered(self):
        claims, _ = extract_claims(
            "- [x] one\n- [ ] two\n- [x] three -> proof: echo ok\n"
        )
        self.assertEqual([c.index for c in claims], [1, 2])
        self.assertEqual(claims[1].proof, "echo ok")


class TestMessageClaims(unittest.TestCase):
    def test_english_verbs(self):
        from proofgate.claims import extract_message_claims
        claims = extract_message_claims(
            "Add retry to HTTP client\n\nDetails here\n"
            "fixed the crash on empty input\n"
            "chore: cleanup\n"
        )
        texts = [c.text for c in claims]
        self.assertIn("Add retry to HTTP client", texts)
        self.assertIn("fixed the crash on empty input", texts)
        self.assertNotIn("chore: cleanup", texts)
        for c in claims:
            self.assertEqual(c.confidence, "low")
            self.assertEqual(c.status, "UNVERIFIED")

    def test_chinese_verbs(self):
        from proofgate.claims import extract_message_claims
        claims = extract_message_claims("修复了空指针崩溃\n新增导出功能\n日常维护\n")
        texts = [c.text for c in claims]
        self.assertIn("修复了空指针崩溃", texts)
        self.assertIn("新增导出功能", texts)
        self.assertNotIn("日常维护", texts)

    def test_merge_and_bump_noise_skipped(self):
        from proofgate.claims import extract_message_claims
        claims = extract_message_claims(
            "Merge branch 'main'\nBump version to 1.2.3\nfix merge conflict handling\n"
        )
        texts = [c.text for c in claims]
        self.assertNotIn("Merge branch 'main'", texts)
        self.assertNotIn("Bump version to 1.2.3", texts)
        self.assertIn("fix merge conflict handling", texts)

    def test_proof_attached_is_high_confidence(self):
        from proofgate.claims import extract_message_claims
        claims = extract_message_claims("Add retry -> proof: pytest -q\n")
        self.assertEqual(claims[0].proof, "pytest -q")
        self.assertEqual(claims[0].confidence, "high")

    def test_gate_merges_and_dedupes(self):
        from proofgate.gate import run_gate
        claims = ("- [x] Add retry to HTTP client -> proof: echo ok\n",)
        msgs = "Add retry to HTTP client\nfix export csv bug\n"
        report = run_gate(claims[0], "", cwd=".", run_proofs=False, message_text=msgs)
        texts = [c.text for c in report.claims]
        self.assertEqual(texts.count("Add retry to HTTP client"), 1)
        self.assertIn("fix export csv bug", texts)
        mined = [c for c in report.claims if c.source == "commit-message"]
        self.assertEqual(mined[0].confidence, "low")

    def test_mined_claims_never_turn_gate_red(self):
        # mined low-confidence claims have no proof and must not FAIL the gate
        from proofgate.gate import run_gate
        report = run_gate("", "", cwd=".", run_proofs=False,
                          message_text="added support for webp\n")
        self.assertEqual(report.gate_result, "PASS")
        self.assertEqual(report.n_unverified, 1)


if __name__ == "__main__":
    unittest.main()