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

# Imperative completion verbs used to mine claims from commit messages /
# PR body text. English (optionally past-tense) + Chinese.
VERB_RE = re.compile(
    r"\b(?:add(?:s|ed)?|implement(?:s|ed|ing)?|fix(?:es|ed)?|support(?:s|ed|ing)?"
    r"|resolve(?:s|d)?|complet(?:e|es|ed)|finish(?:es|ed)|introduc(?:e|es|ed))\b"
    r"|完成|实现|修复|支持|新增|添加|解决",
    re.IGNORECASE,
)
# Lines that mention a verb but are not completion claims.
NOISE_RE = re.compile(
    r"^(?:merge\b|revert\b|bump\b|fixup!|wip\b)|TODO|FIXME|XXX\b", re.IGNORECASE,
)


@dataclass
class Claim:
    index: int
    text: str
    proof: str | None = None
    # where the claim came from and how much we trust the extraction
    source: str = "claims-file"  # claims-file | commit-message | pr-body
    confidence: str = "high"     # high (explicit checkbox) | low (verb heuristic)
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


def _too_short(line: str) -> bool:
    """Length floor to skip noise like 'add it.'; CJK is denser, lower bar."""
    if re.search(r"[\u4e00-\u9fff]", line):
        return len(line) < 4
    return len(line) < 8


def extract_message_claims(text: str) -> List[Claim]:
    """Mine completion claims from free text (commit messages, PR body).

    Heuristic: a line that states an imperative/past-tense completion verb
    is a candidate claim. These are *low confidence*: they never count as
    verified on their own (no proof command attached) — they surface as
    ``unverified`` items for a human, or force proof under
    ``--fail-unverified``. This keeps precision safe: the heuristic can
    never turn a gate red by itself, only ask for evidence.
    """
    claims: List[Claim] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or NOISE_RE.search(line):
            continue
        # strip common bullet/commit prefixes
        line = re.sub(r"^[-*+]\s+", "", line)
        if not VERB_RE.search(line):
            continue
        proof = None
        for rx in (PROOF_RE, PROOF_RE_ALT):
            pm = rx.search(line)
            if pm:
                proof = pm.group("cmd").strip()
                line = line[: pm.start()].strip().rstrip("->=> |")
                break
        if _too_short(line):
            continue
        claims.append(
            Claim(
                index=len(claims) + 1,
                text=line,
                proof=proof,
                source="commit-message",
                confidence="low" if proof is None else "high",
            )
        )
    return claims