"""Check Markdown pipe table row widths and separator cells."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SEPARATOR = re.compile(r":?-{3,}:?")


def split_cells(line: str) -> list[str]:
    cells: list[str] = []
    buffer: list[str] = []
    code_ticks = 0
    escaped = False
    source = line.strip()
    index = 0
    while index < len(source):
        char = source[index]
        if escaped:
            buffer.append(char)
            escaped = False
            index += 1
            continue
        if char == "\\":
            buffer.append(char)
            escaped = True
            index += 1
            continue
        if char == "`":
            end = index + 1
            while end < len(source) and source[end] == "`":
                end += 1
            run = end - index
            if code_ticks == 0:
                code_ticks = run
            elif run == code_ticks:
                code_ticks = 0
            buffer.extend(source[index:end])
            index = end
            continue
        if char == "|" and not code_ticks:
            cells.append("".join(buffer).strip())
            buffer.clear()
        else:
            buffer.append(char)
        index += 1
    cells.append("".join(buffer).strip())
    if line.strip().startswith("|") and cells:
        cells.pop(0)
    if line.strip().endswith("|") and cells:
        cells.pop()
    return cells


def is_table_row(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith("|") or ("|" in stripped and not stripped.startswith(("#", ">")))


def audit(text: str) -> list[str]:
    lines = text.splitlines()
    issues: list[str] = []
    in_fence = False
    fence_char = ""
    index = 0
    found = False
    while index < len(lines):
        line = lines[index]
        fence = re.match(r"^\s*(```+|~~~+)", line)
        if fence:
            marker = fence.group(1)[0]
            if not in_fence:
                in_fence, fence_char = True, marker
            elif marker == fence_char:
                in_fence = False
            index += 1
            continue
        if in_fence or index + 1 >= len(lines) or not is_table_row(line) or not is_table_row(lines[index + 1]):
            index += 1
            continue
        header = split_cells(line)
        separator = split_cells(lines[index + 1])
        if not separator or not all(SEPARATOR.fullmatch(cell) for cell in separator):
            index += 1
            continue
        found = True
        width = len(header)
        if len(separator) != width:
            issues.append(f"line {index + 2}: separator has {len(separator)} columns; header has {width}")
        index += 2
        while index < len(lines) and is_table_row(lines[index]) and lines[index].strip():
            row = split_cells(lines[index])
            if len(row) != width:
                issues.append(f"line {index + 1}: row has {len(row)} columns; expected {width}")
            index += 1
    if not found:
        issues.append("file: no pipe table with a valid separator row found")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit Markdown pipe table column counts")
    parser.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        text = args.file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    issues = audit(text)
    if issues:
        print("\n".join(issues))
        return 1
    print("Markdown table audit passed: all pipe table rows match their headers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
