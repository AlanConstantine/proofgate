"""Run proof commands and collect results."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from typing import List


@dataclass
class ProofResult:
    command: str
    exit_code: int
    output_tail: str


def run_proof(command: str, cwd: str, timeout: int = 600) -> ProofResult:
    try:
        proc = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        tail = "\n".join(out.splitlines()[-30:])
        return ProofResult(command=command, exit_code=proc.returncode, output_tail=tail)
    except subprocess.TimeoutExpired:
        return ProofResult(command=command, exit_code=-1,
                           output_tail=f"timed out after {timeout}s")