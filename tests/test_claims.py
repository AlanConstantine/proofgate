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


if __name__ == "__main__":
    unittest.main()