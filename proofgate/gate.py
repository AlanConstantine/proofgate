"""Gate orchestration: claims + diff checks + proof runs -> report."""

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass, field
from typing import List, Optional

from . import __version__
from .checks import FAIL, run_all
from .claims import Claim, extract_claims, extract_message_claims
from .diffparse import changed_files, parse_diff
from .runner import run_proof


@dataclass
class GateReport:
    base: Optional[str]
    head: Optional[str]
    n_claims: int = 0
    n_verified: int = 0
    n_failed: int = 0
    n_unverified: int = 0
    findings: List[dict] = field(default_factory=list)
    claims: List[Claim] = field(default_factory=list)
    unchecked: List[str] = field(default_factory=list)
    changed: List[str] = field(default_factory=list)
    gate_result: str = "PASS"  # PASS | FAIL
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "version": __version__,
            "gate_result": self.gate_result,
            "base": self.base,
            "head": self.head,
            "summary": {
                "claims": self.n_claims,
                "verified": self.n_verified,
                "failed": self.n_failed,
                "unverified": self.n_unverified,
                "findings_fail": sum(1 for f in self.findings if f["severity"] == FAIL),
                "findings_warn": sum(1 for f in self.findings if f["severity"] != FAIL),
            },
            "claims": [
                {
                    "index": c.index,
                    "text": c.text,
                    "proof": c.proof,
                    "source": c.source,
                    "confidence": c.confidence,
                    "status": c.status,
                    "proof_exit_code": c.proof_exit_code,
                }
                for c in self.claims
            ],
            "findings": self.findings,
            "unchecked_claims": self.unchecked,
            "changed_files": self.changed,
            "errors": self.errors,
        }


def _norm(text: str) -> str:
    return " ".join(text.lower().split())


def get_diff(base: Optional[str], head: Optional[str], cwd: str) -> str:
    args = ["git", "diff", "--unified=0", "--no-color"]
    if base and head:
        args += [f"{base}...{head}" if "..." not in base else base]
    elif base:
        args += [base]
    else:
        args += ["HEAD"]
    proc = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError(f"git diff failed: {proc.stderr.strip()}")
    return proc.stdout


def run_gate(
    claims_text: str,
    diff_text: str,
    cwd: str,
    run_proofs: bool = True,
    proof_timeout: int = 600,
    strict: bool = False,
    search_paths: Optional[List[str]] = None,
    message_text: str = "",
    message_source: str = "commit-message",
) -> GateReport:
    report = GateReport(base=None, head=None)
    claims, unchecked = extract_claims(claims_text)

    # Merge mined claims (commit messages / PR body). Explicit claims-file
    # claims win on duplicates; mined ones are deduped by normalized text.
    if message_text:
        seen = {_norm(c.text) for c in claims}
        for mc in extract_message_claims(message_text):
            if _norm(mc.text) in seen:
                continue
            seen.add(_norm(mc.text))
            mc.source = message_source
            claims.append(mc)

    for i, c in enumerate(claims, start=1):
        c.index = i
    report.claims = claims
    report.unchecked = unchecked
    report.n_claims = len(claims)

    added = parse_diff(diff_text)
    report.changed = changed_files(diff_text)

    findings = run_all(added, search_paths or [cwd], strict=strict)
    # attach findings to the claim whose text mentions the file (best effort)
    for f in findings:
        for c in claims:
            base = os.path.basename(f["file"])
            if base and base in c.text:
                c.findings.append(f)
                break
    report.findings = findings

    if run_proofs:
        for c in claims:
            if c.proof:
                result = run_proof(c.proof, cwd=cwd, timeout=proof_timeout)
                c.proof_exit_code = result.exit_code
                c.proof_output_tail = result.output_tail
                c.status = "VERIFIED" if result.exit_code == 0 else "FAILED"
            else:
                c.status = "UNVERIFIED"
    else:
        # static-only mode: nothing was executed, so nothing is verified
        for c in claims:
            c.status = "UNVERIFIED"

    report.n_verified = sum(1 for c in claims if c.status == "VERIFIED")
    report.n_failed = sum(1 for c in claims if c.status == "FAILED")
    report.n_unverified = sum(1 for c in claims if c.status == "UNVERIFIED")

    has_fail_finding = any(f["severity"] == FAIL for f in findings)
    if has_fail_finding or report.n_failed > 0:
        report.gate_result = "FAIL"
    return report


def render_markdown(report: GateReport, fail_unverified: bool = False) -> str:
    if fail_unverified and report.gate_result == "PASS" and report.n_unverified > 0:
        report.gate_result = "FAIL"
    lines = []
    icon = "✅ PASS" if report.gate_result == "PASS" else "❌ FAIL"
    lines.append(f"# ProofGate report — {icon}")
    lines.append("")
    s = report.to_dict()["summary"]
    lines.append(
        f"Claims: **{s['claims']}** (verified {s['verified']} / failed {s['failed']} / "
        f"unverified {s['unverified']}) · findings: "
        f"**{s['findings_fail']} blocking**, {s['findings_warn']} warning"
    )
    lines.append("")
    if report.claims:
        lines.append("## Claims")
        lines.append("")
        lines.append("| # | Claim | Source | Proof command | Status |")
        lines.append("|---|-------|--------|---------------|--------|")
        status_icon = {"VERIFIED": "✅", "FAILED": "❌", "UNVERIFIED": "⚠️ no proof"}
        for c in report.claims:
            proof = f"`{c.proof}`" if c.proof else "—"
            st = status_icon.get(c.status, c.status)
            if c.status == "FAILED":
                st += f" (exit {c.proof_exit_code})"
            src = "explicit" if c.source == "claims-file" else c.source
            if c.confidence == "low":
                src += " (mined)"
            lines.append(f"| {c.index} | {c.text} | {src} | {proof} | {st} |")
        lines.append("")
    blocking = [f for f in report.findings if f["severity"] == FAIL]
    warnings = [f for f in report.findings if f["severity"] != FAIL]
    if blocking:
        lines.append("## ❌ Blocking findings")
        lines.append("")
        for f in blocking:
            lines.append(
                f"- **{f['check']}** `{f['file']}:{f['line']}` — {f['detail']}\n"
                f"  ```\n  {f['evidence']}\n  ```"
            )
        lines.append("")
    if warnings:
        lines.append("## ⚠️ Warnings")
        lines.append("")
        for f in warnings:
            lines.append(f"- **{f['check']}** `{f['file']}:{f['line']}` — {f['detail']}")
        lines.append("")
    if report.unchecked:
        lines.append("## Unchecked boxes (not claims)")
        lines.append("")
        for u in report.unchecked:
            lines.append(f"- {u}")
        lines.append("")
    if not blocking and not warnings and report.n_claims == 0:
        lines.append("_No claims and no findings — nothing to verify._")
        lines.append("")
    return "\n".join(lines)