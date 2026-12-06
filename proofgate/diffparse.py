"""Parse a unified diff (``git diff -U0 base...head``) into added lines."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

DIFF_FILE_RE = re.compile(r"^\+\+\+ b/(?P<path>.+)$")
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(?P<start>\d+)(?:,\d+)? @@")
TEST_PATH_RE = re.compile(r"(^|/)(tests?|__tests__)(/|$)|(^|/)test_[^/]+\.py$|_test\.(py|go|js|ts)$|\.test\.(js|ts|jsx|tsx)$|_test\.rb$")


@dataclass
class AddedLine:
    file: str
    line_no: int
    text: str  # content without the leading '+'

    @property
    def is_test(self) -> bool:
        return bool(TEST_PATH_RE.search(self.file))


def parse_diff(diff_text: str) -> List[AddedLine]:
    added: List[AddedLine] = []
    current_file = ""
    line_no = 0
    for raw in diff_text.splitlines():
        m = DIFF_FILE_RE.match(raw)
        if m:
            path = m.group("path")
            current_file = "" if path == "/dev/null" else path
            continue
        m = HUNK_RE.match(raw)
        if m:
            line_no = int(m.group("start"))
            continue
        if raw.startswith("+++"):
            continue
        if raw.startswith("+"):
            added.append(AddedLine(file=current_file, line_no=line_no, text=raw[1:]))
            line_no += 1
        elif raw.startswith("-"):
            pass  # removed line; new-file numbering unaffected
        elif raw.startswith(" "):
            line_no += 1
        elif raw.startswith("\\"):
            pass  # "\ No newline at end of file"
    return added


def changed_files(diff_text: str) -> List[str]:
    files: List[str] = []
    for raw in diff_text.splitlines():
        m = re.match(r"^diff --git a/.+ b/(?P<path>.+)$", raw)
        if m:
            files.append(m.group("path"))
    return files