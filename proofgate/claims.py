"""Claim extraction.

A "completion claim" is a checked box in a claims file (usually the PR
description or ``.proofgate/claims.md``)::

    - [x] Add retry to the HTTP client -> proof: pytest tests/test_http.py -q
    - [x] Fix parse crash on empty input

Unchecked boxes are *not* claims. The optional ``-> proof: <cmd>`` suffix
attaches a command that must pass for the claim to count as verified.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

CHECKED_RE = re.compile(r"^\s*[-*]\s+\[x\]\s+(?P<text>.+?)\s*$", re.IGNORECASE)
UNCHECKED_RE = re.compile(r"^\s*[-*]\s+\[\s?\]\s+(?P<text>.+?)\s*$")
PROOF_RE = re.compile(r"\s*(?:->|=>|-{1,2}>)\s*proof\s*:\s*(?P<cmd>.+?)\s*$", re.IGNORECASE)
# also accept a bare "proof: cmd" suffix
PROOF_RE_ALT = re.compile(r"\s*\|\s*proof\s*:\s*(?P<cmd>.+?)\s*$", re.IGNORECASE)


@dataclass
class Claim:
    index: int
    text: str
    proof: str | None = None
    # filled by the gate
    status: str = "UNVERIFIED"  # VERIFIED | FAILED | UNVERIFIED
    proof_exit_code: int | None = None
    proof_output_tail: str = ""
    findings: List[dict] = field(default_factory=list)


def extract_claims(markdown: str) -> tuple[List[Claim], List[str]]:
    """Return (checked claims, unchecked texts)."""
    claims: List[Claim] = []
    unchecked: List[str] = []
    for line in markdown.splitlines():
        m = CHECKED_RE.match(line)
        if m:
            text = m.group("text")
            proof = None
            for rx in (PROOF_RE, PROOF_RE_ALT):
                pm = rx.search(text)
                if pm:
                    proof = pm.group("cmd").strip()
                    text = text[: pm.start()].strip()
                    # tidy trailing separators left behind
                    text = text.rstrip("->=> |").rstrip()
                    break
            claims.append(
                Claim(index=len(claims) + 1, text=text, proof=proof)
            )
            continue
        um = UNCHECKED_RE.match(line)
        if um:
            unchecked.append(um.group("text").strip())
    return claims, unchecked