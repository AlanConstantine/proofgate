"""Deterministic fake-completion detectors.

Three checks, matching the three classic "AI said done, reality says no"
patterns:

1. ``phantom-import``   — code imports a package that does not exist
                          (hallucinated dependency). Severity: fail.
2. ``mock-masking``     — a test asserts only against mocks/stubs and never
                          exercises real code. Severity: fail.
3. ``swallowed-fallback`` — ``except: pass`` / ``except: return <default>``
                          that hides failures. Severity: warn (``--strict``
                          turns it into fail).

Everything here is static, deterministic and model-free on purpose: a gate
that cries wolf is worse than no gate.
"""

from __future__ import annotations

import re
import sys
from typing import List

from .diffparse import AddedLine

FAIL = "fail"
WARN = "warn"

# --- stdlib fallback for Python < 3.10 -------------------------------------
_FALLBACK_STDLIB = {
    "os", "sys", "re", "json", "math", "time", "datetime", "collections",
    "itertools", "functools", "typing", "pathlib", "subprocess", "logging",
    "unittest", "io", "abc", "enum", "dataclasses", "contextlib", "copy",
    "hashlib", "random", "string", "textwrap", "tempfile", "shutil",
    "glob", "csv", "sqlite3", "socket", "ssl", "threading", "multiprocessing",
    "argparse", "configparser", "urllib", "http", "email", "xml", "html",
    "decimal", "fractions", "statistics", "array", "bisect", "heapq",
    "queue", "traceback", "warnings", "weakref", "gc", "inspect", "ast",
    "dis", "pickle", "struct", "gzip", "zipfile", "tarfile", "base64",
    "hmac", "secrets", "getpass", "platform", "signal", "asyncio", "json",
    "codecs", "unicodedata", "operator", "reprlib", "numbers", "cmath",
}


def _stdlib_names() -> set:
    return getattr(sys, "stdlib_module_names", _FALLBACK_STDLIB)


IMPORT_RE = re.compile(r"^\s*(?:import|from)\s+([A-Za-z_][\w.]*?)\s")
IMPORT_RE_NOSPACE_END = re.compile(r"^\s*(?:import|from)\s+([A-Za-z_][\w.]*)\s*$")

MOCK_ASSERT_RE = re.compile(
    r"assert[^\n]*\b\w*(mock|stub|patch|fake|magicmock|autospec)\w*",
    re.IGNORECASE,
)
MOCK_METHOD_RE = re.compile(
    r"\b\w*(mock|stub|patch|fake)\w*\.\w*(assert_called|called|call_count|call_args|assert_any_call|assert_not_called|reset_mock)",
    re.IGNORECASE,
)
MOCK_SETUP_RE = re.compile(
    r"\b(MagicMock|Mock|AsyncMock|patch(\.object)?|create_autospec|autospec)\s*\("
)
REAL_CALL_RE = re.compile(r"^\s*[A-Za-z_][\w.\[\]]*\s*\(")
DEF_TEST_RE = re.compile(r"^\s*(?:async\s+)?def\s+(test_\w+|async_\w+)\s*\(")

EXCEPT_PASS_RE = re.compile(
    r"^\s*except\b[^\n:]*:\s*(pass|continue)\s*(#.*)?$"
)
EXCEPT_RETURN_RE = re.compile(
    r"^\s*except\b[^\n:]*:\s*return\s*(None|\[\]|\{\}|0\b|-?\d+|\"\"|'')\s*(#.*)?$"
)
EXCEPT_HEADER_RE = re.compile(r"^\s*except\b.*:\s*$")
BARE_BODY_RE = re.compile(r"^\s*(pass|return\s*(None|\[\]|\{\}|0\b))\s*(#.*)?$")


def _resolve_top_level(module: str, search_paths: List[str]) -> bool:
    """True if a top-level module can be imported/found."""
    import importlib.util

    top = module.split(".")[0]
    old_path = list(sys.path)
    try:
        for p in reversed(search_paths):
            if p not in sys.path:
                sys.path.insert(0, p)
        spec = importlib.util.find_spec(top)
        return spec is not None
    except (ImportError, ValueError, ModuleNotFoundError):
        return False
    finally:
        sys.path[:] = old_path


def check_phantom_imports(added: List[AddedLine], search_paths: List[str]) -> List[dict]:
    findings = []
    stdlib = _stdlib_names()
    seen = set()
    for line in added:
        if line.is_test:
            continue
        if not line.text.lstrip().startswith(("import ", "from ")):
            continue
        m = IMPORT_RE.match(line.text) or IMPORT_RE_NOSPACE_END.match(line.text)
        if not m:
            continue
        module = m.group(1)
        top = module.split(".")[0]
        if top in stdlib or top in seen:
            continue
        seen.add(top)
        if not _resolve_top_level(top, search_paths):
            findings.append({
                "check": "phantom-import",
                "severity": FAIL,
                "file": line.file,
                "line": line.line_no,
                "detail": f"import of `{module}` does not resolve: package not installed, "
                          f"not stdlib, and not found in the working tree "
                          f"(hallucinated dependency?)",
                "evidence": line.text.strip(),
            })
    return findings


def check_mock_masking(added: List[AddedLine]) -> List[dict]:
    findings = []
    # group consecutive added test lines per test function
    funcs = []  # list of (file, name, start_line, lines)
    current = None
    for line in added:
        if not line.is_test:
            current = None
            continue
        dm = DEF_TEST_RE.match(line.text)
        if dm:
            current = {"file": line.file, "name": dm.group(1),
                       "start": line.line_no, "lines": [line]}
            funcs.append(current)
            continue
        if current is not None:
            current["lines"].append(line)

    for fn in funcs:
        body = [l.text for l in fn["lines"][1:]]  # skip def line
        if not body:
            continue
        has_mock_assert = any(
            MOCK_ASSERT_RE.search(t) or MOCK_METHOD_RE.search(t) for t in body
        )
        if not has_mock_assert:
            continue
        has_mock_setup = any(MOCK_SETUP_RE.search(t) for t in body)
        if not has_mock_setup:
            continue
        # a "real" call: any call that is not mock setup and not assert
        real_calls = 0
        for t in body:
            stripped = t.strip()
            if stripped.startswith(("assert", "#", "@", ")")) or not REAL_CALL_RE.match(t):
                continue
            if MOCK_SETUP_RE.search(t):
                continue
            real_calls += 1
        if real_calls == 0:
            findings.append({
                "check": "mock-masking",
                "severity": FAIL,
                "file": fn["file"],
                "line": fn["start"],
                "detail": f"test `{fn['name']}` asserts only against mocks and never "
                          f"calls real code — it cannot fail when the implementation "
                          f"is wrong (false completion)",
                "evidence": fn["lines"][0].text.strip(),
            })
    return findings


def check_swallowed_fallbacks(added: List[AddedLine]) -> List[dict]:
    findings = []
    for i, line in enumerate(added):
        if line.is_test:
            continue
        t = line.text
        if EXCEPT_PASS_RE.match(t) or EXCEPT_RETURN_RE.match(t):
            findings.append({
                "check": "swallowed-fallback",
                "severity": WARN,
                "file": line.file,
                "line": line.line_no,
                "detail": "broad exception handler swallows the failure "
                          "(error is hidden; callers cannot detect it)",
                "evidence": t.strip(),
            })
            continue
        if EXCEPT_HEADER_RE.match(t):
            nxt = added[i + 1] if i + 1 < len(added) else None
            if (nxt and nxt.file == line.file and nxt.line_no == line.line_no + 1
                    and BARE_BODY_RE.match(nxt.text)):
                findings.append({
                    "check": "swallowed-fallback",
                    "severity": WARN,
                    "file": line.file,
                    "line": line.line_no,
                    "detail": "exception handler body only passes/returns a default "
                              "— the failure is hidden",
                    "evidence": (t.strip() + " / " + nxt.text.strip()),
                })
    return findings


ALL_CHECKS = (
    ("phantom-import", check_phantom_imports),
    ("mock-masking", check_mock_masking),
    ("swallowed-fallback", check_swallowed_fallbacks),
)


def run_all(added: List[AddedLine], search_paths: List[str], strict: bool = False) -> List[dict]:
    findings: List[dict] = []
    findings += check_phantom_imports(added, search_paths)
    findings += check_mock_masking(added)
    findings += check_swallowed_fallbacks(added)
    if strict:
        for f in findings:
            if f["severity"] == WARN:
                f["severity"] = FAIL
    order = {FAIL: 0, WARN: 1}
    findings.sort(key=lambda f: (order.get(f["severity"], 2), f["file"], f["line"]))
    return findings