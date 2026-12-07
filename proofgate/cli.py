"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from typing import Optional

from . import __version__
from .gate import get_diff, render_markdown, run_gate

DEFAULT_CLAIMS_FILES = (
    ".proofgate/claims.md",
    ".proofgate/claims.txt",
    "PROOFGATE_CLAIMS.md",
)


def load_claims_text(args) -> str:
    if args.claims and args.claims != "-":
        with open(args.claims, encoding="utf-8") as f:
            return f.read()
    for candidate in DEFAULT_CLAIMS_FILES:
        if os.path.exists(candidate):
            with open(candidate, encoding="utf-8") as f:
                return f.read()
    env = os.environ.get("PROOFGATE_CLAIMS_TEXT")
    if env:
        return env
    return ""


def load_diff_text(args) -> str:
    if args.diff_file and args.diff_file != "-":
        with open(args.diff_file, encoding="utf-8") as f:
            return f.read()
    if args.diff_file == "-":
        return sys.stdin.read()
    return get_diff(args.base, args.head, args.cwd or os.getcwd())


def get_commit_messages(base: Optional[str], head: Optional[str], cwd: str) -> str:
    """Commit messages in range, for claim mining (skipped in --diff-file mode)."""
    args = ["git", "log", "--no-merges", "--format=%B"]
    if base and head:
        args += [f"{base}..{head}"]
    elif base:
        args += [f"{base}..HEAD"]
    else:
        return ""
    try:
        proc = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    if proc.returncode != 0:
        return ""
    return proc.stdout


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="proofgate",
        description="Acceptance gate: does this diff prove what the claims say?",
    )
    p.add_argument("--version", action="version", version=f"proofgate {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="run the gate")
    c.add_argument("--base", help="git base ref (e.g. origin/main or a SHA)")
    c.add_argument("--head", help="git head ref (default: working tree)")
    c.add_argument("--claims", help="claims file path, or '-' for stdin")
    c.add_argument("--pr-body", help="file with PR description; mined for completion claims")
    c.add_argument("--no-message-claims", action="store_true",
                   help="do not mine claims from commit messages in range")
    c.add_argument("--diff-file", help="read diff from file instead of git, '-' for stdin")
    c.add_argument("--cwd", help="directory to run in (default: current)")
    c.add_argument("--no-proofs", action="store_true",
                   help="do not execute proof commands (static checks only)")
    c.add_argument("--proof-timeout", type=int, default=600)
    c.add_argument("--strict", action="store_true",
                   help="treat warnings (e.g. swallowed-fallback) as blocking")
    c.add_argument("--fail-unverified", action="store_true",
                   help="claims without a passing proof command fail the gate")
    c.add_argument("--json", dest="json_out", help="write JSON report to this path")
    c.add_argument("--md", dest="md_out", help="write Markdown report to this path")
    c.add_argument("--search-path", action="append", default=[],
                   help="extra path for import resolution (repeatable)")

    args = p.parse_args(argv)
    cwd = os.path.abspath(args.cwd or os.getcwd())

    claims_text = load_claims_text(args)
    try:
        diff_text = load_diff_text(args)
    except RuntimeError as e:
        print(f"proofgate: {e}", file=sys.stderr)
        return 2

    # Mine claims beyond the explicit claims file:
    # 1) commit messages in the diff range (local git mode only)
    message_text = ""
    if not args.no_message_claims and not (args.diff_file):
        message_text = get_commit_messages(args.base, args.head, cwd)
    message_source = "commit-message"
    # 2) PR body file (Action mode supplies this)
    pr_body_text = ""
    if args.pr_body:
        try:
            with open(args.pr_body, encoding="utf-8") as f:
                pr_body_text = f.read()
        except OSError as e:
            print(f"proofgate: cannot read --pr-body: {e}", file=sys.stderr)
            return 2

    report = run_gate(
        claims_text=claims_text,
        diff_text=diff_text,
        cwd=cwd,
        run_proofs=not args.no_proofs,
        proof_timeout=args.proof_timeout,
        strict=args.strict,
        search_paths=[cwd] + args.search_path,
        message_text=message_text,
        message_source=message_source,
    )
    # PR-body claims are appended in a second pass so explicit claims keep indexes
    if pr_body_text:
        from .gate import _norm
        from .claims import extract_message_claims as _emc
        seen = {_norm(c.text) for c in report.claims}
        for mc in _emc(pr_body_text):
            if _norm(mc.text) in seen:
                continue
            seen.add(_norm(mc.text))
            mc.source = "pr-body"
            # run its proof if attached, same rules as file claims
            if mc.proof and not args.no_proofs:
                from .runner import run_proof
                result = run_proof(mc.proof, cwd=cwd, timeout=args.proof_timeout)
                mc.proof_exit_code = result.exit_code
                mc.proof_output_tail = result.output_tail
                mc.status = "VERIFIED" if result.exit_code == 0 else "FAILED"
            report.claims.append(mc)
    for i, c in enumerate(report.claims, start=1):
        c.index = i
    report.n_claims = len(report.claims)
    report.n_verified = sum(1 for c in report.claims if c.status == "VERIFIED")
    report.n_failed = sum(1 for c in report.claims if c.status == "FAILED")
    report.n_unverified = sum(1 for c in report.claims if c.status == "UNVERIFIED")
    if report.n_failed > 0:
        report.gate_result = "FAIL"
    md = render_markdown(report, fail_unverified=args.fail_unverified)
    print(md)

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(report.to_dict(), f, indent=2, ensure_ascii=False)
    if args.md_out:
        with open(args.md_out, "w", encoding="utf-8") as f:
            f.write(md)

    return 1 if report.gate_result == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())