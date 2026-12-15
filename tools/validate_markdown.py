#!/usr/bin/env python3
"""Validate the rebuilt GitLab tutorial without modifying its content.

The validator intentionally uses only the Python standard library so it can run
in the bundled DSH Python environment.  It writes one Markdown report and exits
nonzero when any error-level check fails.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import unquote, urlsplit


EXPECTED_MARKDOWN = (
    "README.md",
    "01-local-repo-basics.md",
    "02-remote-collaboration.md",
    "03-workflow-management.md",
)
CHAPTER_MARKDOWN = EXPECTED_MARKDOWN[1:]

MANIFEST_HEADER = [
    "source_kind",
    "source_name",
    "relationship_id",
    "section",
    "occurrence_count",
    "new_path",
    "alt_text",
    "caption",
    "sha256",
    "notes",
]

EXPECTED_SOURCE_COUNTS = {
    "logical_textboxes": 110,
    "logical_tables": 100,
    "image_occurrences": 129,
    "unique_pngs": 127,
    "diagrams": 8,
}

EXPECTED_H2_SEQUENCES = {
    "01-local-repo-basics.md": [f"1.{number:02d}" for number in range(1, 23)],
    "02-remote-collaboration.md": [f"2.{number:02d}" for number in range(1, 19)],
}

COMMAND_HINTS = {
    "bash",
    "sh",
    "shell",
    "console",
    "powershell",
    "ps",
    "ps1",
    "bat",
    "cmd",
    "zsh",
    "ini",
    "gitconfig",
}

COMMAND_START_RE = re.compile(
    r"^(?:"
    r"git(?:-[a-z]+)?|cd|pwd|ls|dir|mkdir|rmdir|rm|del|copy|cp|move|mv|"
    r"touch|cat|type|more|less|head|tail|grep|find|sed|awk|echo|printf|"
    r"vim|vi|nvim|nano|emacs|code|notepad|explorer|open|xdg-open|"
    r"ssh|ssh-keygen|ssh-add|scp|sftp|curl|wget|chmod|chown|clear|cls|"
    r"exit|logout|source|sudo|apt|apt-get|yum|dnf|pacman|brew|"
    r"make|cmake|gcc|g\+\+|clang|clang\+\+|python|python3|node|npm|pnpm|"
    r"bash|sh|zsh|fish|powershell|pwsh|cmd|tree|gitk|git-gui"
    r")(?:\s|$)",
    re.IGNORECASE,
)

PROMPT_RE = re.compile(
    r"^(?:(?:[$#>]|PS\s*>|[A-Za-z]:\\[^>]*>)\s*)?"
    r"(?:"
    r"git(?:-[a-z]+)?|cd|pwd|ls|dir|mkdir|rm|del|cp|mv|touch|cat|type|"
    r"vim|nano|code|notepad|ssh|ssh-keygen|curl|wget|chmod|clear|cls|"
    r"echo|printf|source|sudo|make|cmake|python3?|node|npm|pnpm|bash|sh|"
    r"powershell|pwsh|cmd"
    r")(?:\s|$)",
    re.IGNORECASE,
)

FENCE_OPEN_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$")
ATX_HEADING_RE = re.compile(r"^[ \t]{0,3}(#{1,6})(?:[ \t]+|$)(.*?)\s*$")
NUMBERED_H2_RE = re.compile(r"^(\d+)\.(\d{2})\b")
REFERENCE_DEF_RE = re.compile(r"^[ \t]{0,3}\[([^\]]+)\]:\s*(\S+)(?:\s+.*)?$")
INLINE_IMAGE_RE = re.compile(
    r"!\[([^\]]*)\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
)
REFERENCE_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\[([^\]]*)\]")
SHORTCUT_IMAGE_RE = re.compile(r"!\[([^\]]+)\](?![\[(])")
HTML_IMAGE_RE = re.compile(
    r"<img\b[^>]*\balt\s*=\s*([\"'])(.*?)\1[^>]*\bsrc\s*=\s*([\"'])(.*?)\3[^>]*>",
    re.IGNORECASE,
)
OLD_IMAGE_RE = re.compile(
    r"(?i)(?:references[\\/])?image\d+\.(?:png|jpe?g|gif|webp|svg)"
)
GENERIC_ALT_RE = re.compile(r"^(?:图片|图像|截图|图|image|screenshot|figure)\s*\d*$", re.IGNORECASE)
HORIZONTAL_RULE_RE = re.compile(r"^[ \t]{0,3}(?:(?:\*\s*){3,}|(?:-\s*){3,}|(?:_\s*){3,})$")
LIST_ITEM_RE = re.compile(r"^[ \t]*(?:[-+*]|\d+[.)])\s+")

TEXT_FIELD_NAMES = {
    "text",
    "source_text",
    "source",
    "content",
    "paragraph",
    "paragraph_text",
    "cell_text",
    "heading",
    "title",
    "value",
    "lines",
}
TEXT_CONTAINER_FIELDS = {
    "blocks",
    "items",
    "elements",
    "content",
    "paragraphs",
    "textboxes",
    "tables",
    "rows",
    "cells",
    "children",
    "section",
    "sections",
}
TEXT_BLOCK_TYPES = {
    "paragraph",
    "textbox",
    "text",
    "heading",
    "table",
    "table_row",
    "row",
    "cell",
}


@dataclass(frozen=True)
class Issue:
    severity: str
    category: str
    message: str
    path: str | None = None
    line: int | None = None

    def location(self) -> str:
        if self.path and self.line:
            return f"{self.path}:{self.line}"
        if self.path:
            return self.path
        return "repository"


@dataclass
class MarkdownDocument:
    path: Path
    relative_path: str
    text: str
    lines: list[str]


@dataclass
class ImageOccurrence:
    path: str
    line: int
    alt: str
    destination: str
    resolved_path: str | None


@dataclass
class FencedBlock:
    path: str
    start_line: int
    end_line: int
    marker: str
    info: str
    content: list[str]


@dataclass
class TableBlock:
    path: str
    line: int
    rows: list[list[str]]
    raw_rows: list[str]
    signature: str


def normalize_inline_text(text: str) -> str:
    """Normalize prose for duplicate detection while keeping meaningful text."""

    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = text.replace("**", "").replace("__", "").replace("`", "")
    return text.strip()


def normalize_coverage_text(text: str) -> str:
    """Normalize source and Markdown text for containment checks."""

    text = unicodedata.normalize("NFKC", text).casefold()
    return "".join(character for character in text if character.isalnum())


def split_table_row(line: str) -> list[str]:
    """Split a Markdown table row without splitting escaped/code-span pipes."""

    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]

    cells: list[str] = []
    current: list[str] = []
    in_code = False
    escaped = False
    index = 0
    while index < len(text):
        character = text[index]
        if escaped:
            if character == "|":
                current.append("|")
            else:
                current.extend(("\\", character))
            escaped = False
            index += 1
            continue
        if character == "\\":
            escaped = True
            index += 1
            continue
        if character == "`":
            run_length = 1
            while index + run_length < len(text) and text[index + run_length] == "`":
                run_length += 1
            if not in_code:
                in_code = True
            elif run_length >= 1:
                in_code = False
            current.append("`" * run_length)
            index += run_length
            continue
        if character == "|" and not in_code:
            cells.append("".join(current).strip())
            current = []
            index += 1
            continue
        current.append(character)
        index += 1
    if escaped:
        current.append("\\")
    cells.append("".join(current).strip())
    return cells


def is_delimiter_row(line: str) -> bool:
    cells = split_table_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells)


def looks_like_table_row(line: str) -> bool:
    stripped = line.strip()
    if not stripped or "|" not in stripped:
        return False
    if stripped.startswith("|") and stripped.endswith("|"):
        return True
    return stripped.count("|") >= 1


def strip_optional_title(destination: str) -> str:
    destination = destination.strip()
    if destination.startswith("<") and ">" in destination:
        return destination[1 : destination.index(">")]
    return destination.split()[0] if destination else ""


def resolve_image_destination(document: MarkdownDocument, repo: Path, destination: str) -> str | None:
    destination = strip_optional_title(destination)
    if not destination or destination.startswith("#"):
        return None
    parsed = urlsplit(destination)
    if parsed.scheme or parsed.netloc or destination.startswith("//"):
        return None
    path_text = unquote(parsed.path).replace("\\", "/")
    if not path_text:
        return None
    candidate = (document.path.parent / path_text).resolve()
    try:
        relative = candidate.relative_to(repo.resolve())
    except ValueError:
        return f"<outside-repo>:{path_text}"
    return relative.as_posix()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_png(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            return handle.read(8) == b"\x89PNG\r\n\x1a\n"
    except OSError:
        return False


def command_block(content: list[str]) -> bool:
    for raw_line in content:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if PROMPT_RE.match(line):
            return True
        # A bare command may be indented for presentation.
        if COMMAND_START_RE.match(line):
            return True
    return False


class Validator:
    def __init__(self, repo: Path) -> None:
        self.repo = repo.resolve()
        self.issues: list[Issue] = []
        self.skips: list[str] = []
        self.documents: dict[str, MarkdownDocument] = {}
        self.fenced_lines: dict[str, set[int]] = defaultdict(set)
        self.fenced_blocks: list[FencedBlock] = []
        self.headings: dict[str, list[tuple[int, int, str]]] = defaultdict(list)
        self.images: list[ImageOccurrence] = []
        self.image_references: Counter[str] = Counter()
        self.tables: list[TableBlock] = []
        self.paragraphs: list[tuple[str, int, str]] = []
        self.manifest_rows: list[dict[str, str]] = []
        self.manifest_counts: Counter[str] = Counter()
        self.text_coverage: dict[str, Any] | None = None

    def relative(self, path: Path) -> str:
        try:
            return path.resolve().relative_to(self.repo).as_posix()
        except ValueError:
            return str(path)

    def error(self, category: str, message: str, path: str | None = None, line: int | None = None) -> None:
        self.issues.append(Issue("ERROR", category, message, path, line))

    def warning(self, category: str, message: str, path: str | None = None, line: int | None = None) -> None:
        self.issues.append(Issue("WARNING", category, message, path, line))

    def run(self) -> None:
        self.check_expected_markdown()
        for document in self.documents.values():
            self.scan_document(document)
        self.check_heading_hierarchy()
        self.check_heading_sequences()
        self.check_old_image_names()
        self.check_duplicate_blocks()
        self.check_source_count_documentation()
        self.check_asset_directories()
        self.check_manifest()
        self.check_text_coverage()

    def check_expected_markdown(self) -> None:
        for relative_path in EXPECTED_MARKDOWN:
            path = self.repo / relative_path
            if not path.is_file():
                self.error("markdown-files", f"缺少预期的 Markdown 文件: {relative_path}", relative_path)
                continue
            try:
                raw = path.read_bytes()
                text = raw.decode("utf-8-sig")
            except UnicodeDecodeError as exc:
                self.error("utf-8", f"文件不是有效的 UTF-8: {exc}", relative_path)
                continue
            except OSError as exc:
                self.error("markdown-files", f"无法读取文件: {exc}", relative_path)
                continue
            self.documents[relative_path] = MarkdownDocument(
                path=path,
                relative_path=relative_path,
                text=text,
                lines=text.splitlines(),
            )

    def scan_document(self, document: MarkdownDocument) -> None:
        self.scan_fences(document)
        self.scan_headings(document)
        self.scan_images(document)
        self.scan_tables(document)
        self.scan_paragraphs(document)

    def scan_fences(self, document: MarkdownDocument) -> None:
        open_marker: str | None = None
        open_line = 0
        open_info = ""
        content: list[str] = []

        for line_number, raw_line in enumerate(document.lines, 1):
            match = FENCE_OPEN_RE.match(raw_line)
            if open_marker is None:
                if match:
                    open_marker = match.group(1)
                    open_line = line_number
                    open_info = match.group(2).strip()
                    content = []
                continue

            self.fenced_lines[document.relative_path].add(line_number)
            marker_char = open_marker[0]
            closing_re = re.compile(
                rf"^[ \t]{{0,3}}{re.escape(marker_char)}{{{len(open_marker)},}}[ \t]*$"
            )
            if closing_re.match(raw_line):
                self.fenced_blocks.append(
                    FencedBlock(
                        path=document.relative_path,
                        start_line=open_line,
                        end_line=line_number,
                        marker=open_marker,
                        info=open_info,
                        content=content,
                    )
                )
                if command_block(content):
                    hint = open_info.split()[0].casefold() if open_info else ""
                    if not hint:
                        self.error(
                            "code-fences",
                            "命令代码块缺少语言提示",
                            document.relative_path,
                            open_line,
                        )
                    elif hint not in COMMAND_HINTS:
                        self.error(
                            "code-fences",
                            f"命令代码块使用了不合适的语言提示: {hint}",
                            document.relative_path,
                            open_line,
                        )
                open_marker = None
                open_info = ""
                content = []
                continue

            if match and match.group(1)[0] == marker_char and match.group(2).strip():
                self.error(
                    "code-fences",
                    "代码块围栏行后带有额外文本，无法作为闭合围栏",
                    document.relative_path,
                    line_number,
                )
                # Resynchronize at the malformed closing fence instead of
                # treating every later fence as content until another marker.
                self.fenced_blocks.append(
                    FencedBlock(
                        path=document.relative_path,
                        start_line=open_line,
                        end_line=line_number,
                        marker=open_marker,
                        info=open_info,
                        content=content,
                    )
                )
                if command_block(content):
                    hint = open_info.split()[0].casefold() if open_info else ""
                    if not hint:
                        self.error(
                            "code-fences",
                            "命令代码块缺少语言提示",
                            document.relative_path,
                            open_line,
                        )
                    elif hint not in COMMAND_HINTS:
                        self.error(
                            "code-fences",
                            f"命令代码块使用了不合适的语言提示: {hint}",
                            document.relative_path,
                            open_line,
                        )
                open_marker = None
                open_info = ""
                content = []
                continue
            content.append(raw_line)

        if open_marker is not None:
            self.error(
                "code-fences",
                f"代码块围栏未闭合（起始行 {open_line}）",
                document.relative_path,
                open_line,
            )
            if command_block(content):
                hint = open_info.split()[0].casefold() if open_info else ""
                if not hint:
                    self.error(
                        "code-fences",
                        "命令代码块缺少语言提示",
                        document.relative_path,
                        open_line,
                    )
                elif hint not in COMMAND_HINTS:
                    self.error(
                        "code-fences",
                        f"命令代码块使用了不合适的语言提示: {hint}",
                        document.relative_path,
                        open_line,
                    )

    def scan_headings(self, document: MarkdownDocument) -> None:
        for line_number, raw_line in enumerate(document.lines, 1):
            if line_number in self.fenced_lines[document.relative_path]:
                continue
            match = ATX_HEADING_RE.match(raw_line)
            if not match:
                continue
            level = len(match.group(1))
            title = re.sub(r"[ \t]+#+[ \t]*$", "", match.group(2)).strip()
            self.headings[document.relative_path].append((line_number, level, title))

    def check_heading_hierarchy(self) -> None:
        for relative_path in EXPECTED_MARKDOWN:
            headings = self.headings.get(relative_path, [])
            if not headings:
                if relative_path in self.documents:
                    self.error("heading-hierarchy", "文件没有 ATX 标题", relative_path)
                continue
            first_line, first_level, _ = headings[0]
            if first_level != 1:
                self.error(
                    "heading-hierarchy",
                    f"首个标题应为 H1，实际为 H{first_level}",
                    relative_path,
                    first_line,
                )
            h1_count = sum(level == 1 for _, level, _ in headings)
            if h1_count != 1:
                self.error(
                    "heading-hierarchy",
                    f"应恰好有一个 H1，实际为 {h1_count}",
                    relative_path,
                )
            previous_level = first_level
            for line_number, level, _ in headings[1:]:
                if level > previous_level + 1:
                    self.error(
                        "heading-hierarchy",
                        f"标题层级从 H{previous_level} 跳升到 H{level}",
                        relative_path,
                        line_number,
                    )
                previous_level = level

    def check_heading_sequences(self) -> None:
        for relative_path in CHAPTER_MARKDOWN:
            numbered: list[str] = []
            for _, level, title in self.headings.get(relative_path, []):
                if level != 2:
                    continue
                match = NUMBERED_H2_RE.match(title)
                if match:
                    numbered.append(f"{match.group(1)}.{match.group(2)}")
            expected_chapter = str(int(relative_path[:2]))
            for line_number, level, title in self.headings.get(relative_path, []):
                if level != 2:
                    continue
                match = NUMBERED_H2_RE.match(title)
                if match and match.group(1) != expected_chapter:
                    self.error(
                        "heading-sequence",
                        f"章节号 {match.group(1)} 与文件章节 {expected_chapter} 不一致",
                        relative_path,
                        line_number,
                    )

            expected = EXPECTED_H2_SEQUENCES.get(relative_path)
            if expected is None and numbered:
                expected = [f"{expected_chapter}.{index:02d}" for index in range(1, len(numbered) + 1)]
            if expected is None:
                continue
            if numbered != expected:
                missing = [item for item in expected if item not in numbered]
                unexpected = [item for item in numbered if item not in expected]
                duplicates = sorted(item for item, count in Counter(numbered).items() if count > 1)
                details = []
                if missing:
                    details.append(f"缺少 {', '.join(missing)}")
                if unexpected:
                    details.append(f"多余/乱序 {', '.join(unexpected)}")
                if duplicates:
                    details.append(f"重复 {', '.join(duplicates)}")
                if not details:
                    details.append("顺序不符合连续编号")
                self.error(
                    "heading-sequence",
                    f"H2 编号序列不正确: {'; '.join(details)}；实际: {', '.join(numbered) or '(无)'}",
                    relative_path,
                )

    def scan_images(self, document: MarkdownDocument) -> None:
        reference_definitions: dict[str, str] = {}
        for line_number, raw_line in enumerate(document.lines, 1):
            if line_number in self.fenced_lines[document.relative_path]:
                continue
            match = REFERENCE_DEF_RE.match(raw_line)
            if match:
                reference_definitions[match.group(1).casefold()] = match.group(2)

        found: list[tuple[int, str, str]] = []
        for line_number, raw_line in enumerate(document.lines, 1):
            if line_number in self.fenced_lines[document.relative_path]:
                continue
            for match in INLINE_IMAGE_RE.finditer(raw_line):
                found.append((line_number, match.group(1), match.group(2)))
            for match in REFERENCE_IMAGE_RE.finditer(raw_line):
                label = (match.group(2) or match.group(1)).casefold()
                destination = reference_definitions.get(label)
                if destination:
                    found.append((line_number, match.group(1), destination))
            for match in SHORTCUT_IMAGE_RE.finditer(raw_line):
                label = match.group(1).casefold()
                destination = reference_definitions.get(label)
                if destination:
                    found.append((line_number, match.group(1), destination))
            for match in HTML_IMAGE_RE.finditer(raw_line):
                found.append((line_number, match.group(2), match.group(4)))

        for line_number, alt, destination in found:
            resolved = resolve_image_destination(document, self.repo, destination)
            occurrence = ImageOccurrence(
                path=document.relative_path,
                line=line_number,
                alt=alt.strip(),
                destination=destination,
                resolved_path=resolved,
            )
            self.images.append(occurrence)
            if not alt.strip():
                self.error("image-alt", "图片链接缺少替代文本", document.relative_path, line_number)
            elif GENERIC_ALT_RE.fullmatch(alt.strip()):
                self.error(
                    "image-alt",
                    f"图片替代文本过于泛化: {alt.strip()}",
                    document.relative_path,
                    line_number,
                )
            if resolved is None:
                continue
            if resolved.startswith("<outside-repo>"):
                self.error(
                    "image-links",
                    f"图片路径超出仓库范围: {destination}",
                    document.relative_path,
                    line_number,
                )
                continue
            self.image_references[resolved] += 1
            target = self.repo / resolved
            if not target.is_file():
                self.error(
                    "image-links",
                    f"图片文件不存在: {destination}",
                    document.relative_path,
                    line_number,
                )

    def check_old_image_names(self) -> None:
        for document in self.documents.values():
            matches: list[tuple[int, str]] = []
            for line_number, line in enumerate(document.lines, 1):
                for match in OLD_IMAGE_RE.finditer(line):
                    matches.append((line_number, match.group(0)))
            if matches:
                sample = ", ".join(f"{line}:{name}" for line, name in matches[:8])
                suffix = f" ...（共 {len(matches)} 处）" if len(matches) > 8 else ""
                self.error(
                    "old-image-names",
                    f"仍引用旧 imageN 名称: {sample}{suffix}",
                    document.relative_path,
                )

    def scan_tables(self, document: MarkdownDocument) -> None:
        lines = document.lines
        index = 0
        while index < len(lines):
            line_number = index + 1
            if line_number in self.fenced_lines[document.relative_path] or not looks_like_table_row(lines[index]):
                index += 1
                continue
            start = index
            raw_rows: list[str] = []
            while index < len(lines):
                current_line_number = index + 1
                if current_line_number in self.fenced_lines[document.relative_path]:
                    break
                if not looks_like_table_row(lines[index]):
                    break
                raw_rows.append(lines[index])
                index += 1
            delimiter_indices = [offset for offset, row in enumerate(raw_rows) if is_delimiter_row(row)]
            if not delimiter_indices:
                continue
            if delimiter_indices != [1]:
                self.error(
                    "table-columns",
                    f"表格分隔行应位于第 2 行，实际位于 {[offset + 1 for offset in delimiter_indices]}",
                    document.relative_path,
                    start + 1,
                )
                continue
            rows = [split_table_row(row) for row in raw_rows]
            expected_columns = len(rows[0])
            if expected_columns < 2:
                self.error(
                    "table-columns",
                    "表格至少需要两列",
                    document.relative_path,
                    start + 1,
                )
                continue
            for offset, cells in enumerate(rows):
                if len(cells) != expected_columns:
                    self.error(
                        "table-columns",
                        f"表格行列数不一致: 期望 {expected_columns} 列，实际 {len(cells)} 列",
                        document.relative_path,
                        start + offset + 1,
                    )
            signature = "\n".join(" | ".join(cells) for cells in rows)
            self.tables.append(
                TableBlock(
                    path=document.relative_path,
                    line=start + 1,
                    rows=rows,
                    raw_rows=raw_rows,
                    signature=normalize_inline_text(signature),
                )
            )

    def scan_paragraphs(self, document: MarkdownDocument) -> None:
        table_lines: set[int] = set()
        for table in self.tables:
            if table.path == document.relative_path:
                table_lines.update(range(table.line, table.line + len(table.raw_rows)))

        index = 0
        while index < len(document.lines):
            line_number = index + 1
            raw_line = document.lines[index]
            stripped = raw_line.strip()
            if (
                line_number in self.fenced_lines[document.relative_path]
                or line_number in table_lines
                or not stripped
                or ATX_HEADING_RE.match(raw_line)
                or HORIZONTAL_RULE_RE.match(raw_line)
                or LIST_ITEM_RE.match(raw_line)
                or stripped.startswith(("#", ">", "![", "<img", "[^", ":::"))

            ):
                index += 1
                continue
            if REFERENCE_DEF_RE.match(raw_line):
                index += 1
                continue

            paragraph_lines = [raw_line]
            index += 1
            while index < len(document.lines):
                next_line_number = index + 1
                next_raw = document.lines[index]
                next_stripped = next_raw.strip()
                if (
                    next_line_number in self.fenced_lines[document.relative_path]
                    or next_line_number in table_lines
                    or not next_stripped
                    or ATX_HEADING_RE.match(next_raw)
                    or HORIZONTAL_RULE_RE.match(next_raw)
                    or LIST_ITEM_RE.match(next_raw)
                    or next_stripped.startswith(("#", ">", "![", "<img", "[^", ":::"))
                    or REFERENCE_DEF_RE.match(next_raw)
                ):
                    break
                paragraph_lines.append(next_raw)
                index += 1
            normalized = normalize_inline_text(" ".join(paragraph_lines))
            if normalized:
                self.paragraphs.append((document.relative_path, line_number, normalized))

    def check_duplicate_blocks(self) -> None:
        allowed_paragraphs = {
            normalize_inline_text("开始之前, 先全面查看一下当前仓库状态:"),
        }
        allowed_tables: set[str] = set()

        paragraph_groups: dict[str, list[tuple[str, int]]] = defaultdict(list)
        for path, line, paragraph in self.paragraphs:
            if len(paragraph) >= 24:
                paragraph_groups[paragraph].append((path, line))
        for paragraph, locations in paragraph_groups.items():
            if len(locations) < 2 or paragraph in allowed_paragraphs:
                continue
            location_text = ", ".join(f"{path}:{line}" for path, line in locations)
            self.error(
                "duplicate-content",
                f"重复段落 ({location_text}): {paragraph[:180]}",
                locations[-1][0],
                locations[-1][1],
            )

        table_groups: dict[str, list[TableBlock]] = defaultdict(list)
        for table in self.tables:
            table_groups[table.signature].append(table)
        for signature, tables in table_groups.items():
            if len(tables) < 2 or signature in allowed_tables:
                continue
            location_text = ", ".join(f"{table.path}:{table.line}" for table in tables)
            self.error(
                "duplicate-content",
                f"重复表格 ({location_text}): {signature[:180]}",
                tables[-1].path,
                tables[-1].line,
            )

    def check_source_count_documentation(self) -> None:
        source_texts: list[str] = []
        for relative_path in ("README.md", "CHANGELOG.md"):
            document = self.documents.get(relative_path)
            if document is not None:
                source_texts.append(document.text)
                continue
            path = self.repo / relative_path
            if not path.is_file():
                continue
            try:
                source_texts.append(path.read_text(encoding="utf-8-sig"))
            except (OSError, UnicodeDecodeError) as exc:
                self.error(
                    "source-count-docs",
                    f"无法读取 {relative_path}: {exc}",
                    relative_path,
                )
        if not source_texts:
            self.error(
                "source-count-docs",
                "README.md 与 CHANGELOG.md 均不存在，无法核对源计数",
                "README.md/CHANGELOG.md",
            )
            return
        text = "\n".join(source_texts)
        checks = (
            (
                "logical_textboxes",
                r"110",
                r"文本框|text\s*box",
            ),
            (
                "logical_tables",
                r"100",
                r"表格|table",
            ),
            (
                "image_occurrences",
                r"129",
                r"图片|图像|image\s+occurrence",
            ),
            (
                "unique_pngs",
                r"127",
                r"唯一|unique",
            ),
            (
                "diagrams",
                r"8",
                r"图示|示意图|diagram|visio",
            ),
        )
        for key, number_pattern, label_pattern in checks:
            number = EXPECTED_SOURCE_COUNTS[key]
            if not re.search(rf"(?im)^.*(?:{number_pattern}).*(?:{label_pattern}).*$", text) and not re.search(
                rf"(?im)^.*(?:{label_pattern}).*(?:{number_pattern}).*$", text
            ):
                self.error(
                    "source-count-docs",
                    f"README.md/CHANGELOG.md 未记录源计数 {key}={number}",
                    "README.md/CHANGELOG.md",
                )
        # A unique-PNG line must mention PNG as well as the number and uniqueness.
        if not re.search(r"(?is)127[^\n]*PNG|PNG[^\n]*127", text):
            self.error(
                "source-count-docs",
                "README.md/CHANGELOG.md 未明确记录 127 个唯一 PNG",
                "README.md/CHANGELOG.md",
            )

    def check_asset_directories(self) -> None:
        screenshots_dir = self.repo / "references" / "screenshots"
        diagrams_dir = self.repo / "references" / "diagrams"

        if not screenshots_dir.is_dir():
            self.error("asset-directories", "缺少 references/screenshots 目录", "references/screenshots")
            screenshot_pngs: list[Path] = []
        else:
            screenshot_pngs = sorted(path for path in screenshots_dir.iterdir() if path.is_file() and path.suffix.lower() == ".png")
            if len(screenshot_pngs) != 127:
                self.error(
                    "asset-directories",
                    f"references/screenshots 应有 127 个 PNG，实际 {len(screenshot_pngs)} 个",
                    "references/screenshots",
                )
            for path in screenshot_pngs:
                if not is_png(path):
                    self.error("asset-directories", "文件不是有效的 PNG", self.relative(path))

        if not diagrams_dir.is_dir():
            self.error("asset-directories", "缺少 references/diagrams 目录", "references/diagrams")
            diagram_pngs: list[Path] = []
            diagram_svgs: list[Path] = []
        else:
            diagram_pngs = sorted(path for path in diagrams_dir.iterdir() if path.is_file() and path.suffix.lower() == ".png")
            diagram_svgs = sorted(path for path in diagrams_dir.iterdir() if path.is_file() and path.suffix.lower() == ".svg")
            if len(diagram_pngs) != 8:
                self.error(
                    "asset-directories",
                    f"references/diagrams 应有 8 个 PNG，实际 {len(diagram_pngs)} 个",
                    "references/diagrams",
                )
            if len(diagram_svgs) != 8:
                self.error(
                    "asset-directories",
                    f"references/diagrams 应有 8 个 SVG，实际 {len(diagram_svgs)} 个",
                    "references/diagrams",
                )
            png_stems = {path.stem for path in diagram_pngs}
            svg_stems = {path.stem for path in diagram_svgs}
            if png_stems != svg_stems:
                self.error(
                    "asset-directories",
                    f"图示 PNG/SVG 文件名不匹配: 仅 PNG={sorted(png_stems - svg_stems)}, 仅 SVG={sorted(svg_stems - png_stems)}",
                    "references/diagrams",
                )
            for path in diagram_pngs:
                if not is_png(path):
                    self.error("asset-directories", "文件不是有效的 PNG", self.relative(path))
            for path in diagram_svgs:
                try:
                    ET.parse(path)
                except (ET.ParseError, OSError) as exc:
                    self.error("asset-directories", f"SVG 无法解析: {exc}", self.relative(path))

    def check_manifest(self) -> None:
        manifest_path = self.repo / "assets-manifest.csv"
        if not manifest_path.is_file():
            self.error("asset-manifest", "缺少 assets-manifest.csv", "assets-manifest.csv")
            return
        try:
            raw = manifest_path.read_bytes()
            text = raw.decode("utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            self.error("asset-manifest", f"无法读取 UTF-8 CSV: {exc}", "assets-manifest.csv")
            return

        reader = csv.DictReader(text.splitlines())
        if reader.fieldnames != MANIFEST_HEADER:
            self.error(
                "asset-manifest",
                f"CSV 表头不正确: {reader.fieldnames}",
                "assets-manifest.csv",
                1,
            )
        self.manifest_rows = [dict(row) for row in reader]
        self.manifest_counts = Counter(row.get("source_kind", "").strip() for row in self.manifest_rows)
        expected_counts = {"docx_png": 127, "visio_diagram": 8}
        for source_kind, expected_count in expected_counts.items():
            actual_count = self.manifest_counts.get(source_kind, 0)
            if actual_count != expected_count:
                self.error(
                    "asset-manifest",
                    f"source_kind={source_kind} 应有 {expected_count} 行，实际 {actual_count} 行",
                    "assets-manifest.csv",
                )
        unexpected_kinds = sorted(set(self.manifest_counts) - set(expected_counts))
        if unexpected_kinds:
            self.error(
                "asset-manifest",
                f"出现未知 source_kind: {', '.join(unexpected_kinds)}",
                "assets-manifest.csv",
            )

        seen_paths: dict[str, int] = {}
        occurrence_sums: Counter[str] = Counter()
        for line_number, row in enumerate(self.manifest_rows, 2):
            source_kind = row.get("source_kind", "").strip()
            new_path = row.get("new_path", "").strip().replace("\\", "/")
            alt_text = row.get("alt_text", "").strip()
            expected_hash = row.get("sha256", "").strip().lower()
            occurrence_text = row.get("occurrence_count", "").strip()
            if not new_path:
                self.error("asset-manifest", "new_path 为空", "assets-manifest.csv", line_number)
                continue
            if new_path in seen_paths:
                self.error(
                    "asset-manifest",
                    f"new_path 重复（首次出现在第 {seen_paths[new_path]} 行）",
                    "assets-manifest.csv",
                    line_number,
                )
            else:
                seen_paths[new_path] = line_number
            if not alt_text:
                self.error("asset-manifest", "alt_text 为空", "assets-manifest.csv", line_number)
            elif GENERIC_ALT_RE.fullmatch(alt_text):
                self.error("asset-manifest", f"alt_text 过于泛化: {alt_text}", "assets-manifest.csv", line_number)
            try:
                occurrence_count = int(occurrence_text)
                if occurrence_count < 1:
                    raise ValueError
            except ValueError:
                self.error(
                    "asset-manifest",
                    f"occurrence_count 必须是正整数: {occurrence_text!r}",
                    "assets-manifest.csv",
                    line_number,
                )
                occurrence_count = 0
            occurrence_sums[source_kind] += occurrence_count

            relative_path = Path(new_path)
            if relative_path.is_absolute() or ".." in relative_path.parts:
                self.error("asset-manifest", f"new_path 不安全: {new_path}", "assets-manifest.csv", line_number)
                continue
            if source_kind == "docx_png" and not new_path.startswith("references/screenshots/"):
                self.error("asset-manifest", "docx_png 路径必须位于 references/screenshots/", "assets-manifest.csv", line_number)
            if source_kind == "visio_diagram" and not new_path.startswith("references/diagrams/"):
                self.error("asset-manifest", "visio_diagram 路径必须位于 references/diagrams/", "assets-manifest.csv", line_number)
            if relative_path.suffix.lower() != ".png":
                self.error("asset-manifest", f"new_path 必须是 .png: {new_path}", "assets-manifest.csv", line_number)

            target = self.repo / relative_path
            if not target.is_file():
                self.error("asset-manifest", f"清单引用的文件不存在: {new_path}", "assets-manifest.csv", line_number)
            else:
                if not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
                    self.error("asset-manifest", "sha256 格式不正确", "assets-manifest.csv", line_number)
                else:
                    actual_hash = sha256_file(target)
                    if actual_hash != expected_hash:
                        self.error(
                            "asset-manifest",
                            f"SHA-256 不匹配: 期望 {expected_hash}，实际 {actual_hash}",
                            "assets-manifest.csv",
                            line_number,
                        )
            actual_references = self.image_references.get(new_path, 0)
            if source_kind == "docx_png":
                if actual_references != occurrence_count:
                    self.error(
                        "asset-manifest",
                        f"Markdown 引用数不一致: 清单 {occurrence_count}，实际 {actual_references}",
                        "assets-manifest.csv",
                        line_number,
                    )
            elif source_kind == "visio_diagram" and actual_references < 1:
                self.error(
                    "asset-manifest",
                    "Markdown 未引用该 Visio 图示",
                    "assets-manifest.csv",
                    line_number,
                )
            if source_kind == "visio_diagram":
                svg_path = target.with_suffix(".svg")
                if not svg_path.is_file():
                    self.error(
                        "asset-manifest",
                        f"图示缺少匹配的 SVG: {new_path}",
                        "assets-manifest.csv",
                        line_number,
                    )

        if occurrence_sums.get("docx_png", 0) != EXPECTED_SOURCE_COUNTS["image_occurrences"]:
            self.error(
                "asset-manifest",
                f"docx_png occurrence_count 总和应为 129，实际 {occurrence_sums.get('docx_png', 0)}",
                "assets-manifest.csv",
            )
        if occurrence_sums.get("visio_diagram", 0) != EXPECTED_SOURCE_COUNTS["diagrams"]:
            self.error(
                "asset-manifest",
                f"visio_diagram occurrence_count 总和应为 8，实际 {occurrence_sums.get('visio_diagram', 0)}",
                "assets-manifest.csv",
            )
        screenshot_reference_total = sum(
            count
            for path, count in self.image_references.items()
            if path.startswith("references/screenshots/") and path.lower().endswith(".png")
        )
        if screenshot_reference_total != EXPECTED_SOURCE_COUNTS["image_occurrences"]:
            self.error(
                "asset-manifest",
                f"Markdown 截图引用总数应为 129，实际 {screenshot_reference_total}",
                "assets-manifest.csv",
            )

    def extract_intermediate_text(self, value: Any, parent_key: str = "", parent_type: str = "") -> list[str]:
        extracted: list[str] = []
        if isinstance(value, str):
            key = parent_key.casefold()
            if key in TEXT_FIELD_NAMES or parent_type.casefold() in TEXT_BLOCK_TYPES:
                extracted.append(value)
            return extracted
        if isinstance(value, list):
            for item in value:
                extracted.extend(self.extract_intermediate_text(item, parent_key, parent_type))
            return extracted
        if isinstance(value, dict):
            block_type = str(value.get("type", value.get("kind", parent_type)))
            for key, item in value.items():
                normalized_key = key.casefold()
                if normalized_key in TEXT_FIELD_NAMES and isinstance(item, (str, list)):
                    extracted.extend(self.extract_intermediate_text(item, key, block_type))
                elif normalized_key in TEXT_CONTAINER_FIELDS or isinstance(item, (dict, list)):
                    extracted.extend(self.extract_intermediate_text(item, key, block_type))
        return extracted

    def check_text_coverage(self) -> None:
        intermediate_path = self.repo / "build" / "intermediate.json"
        if not intermediate_path.is_file():
            self.skips.append("build/intermediate.json 不存在，已跳过可选文本覆盖检查。")
            return
        try:
            data = json.loads(intermediate_path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            self.error("text-coverage", f"无法解析 build/intermediate.json: {exc}", "build/intermediate.json")
            return

        candidates = self.extract_intermediate_text(data)
        normalized_candidates: list[str] = []
        seen: set[str] = set()
        for candidate in candidates:
            normalized = normalize_coverage_text(candidate)
            if len(normalized) < 12 or normalized in seen:
                continue
            if normalized.startswith(("http", "https")) or "/" in candidate and "\\" not in candidate and len(candidate) < 160:
                # Path-like values are metadata, not prose.  Keep this conservative:
                # only skip values that look like explicit file paths.
                if re.fullmatch(r"[A-Za-z0-9_./\\:-]+", candidate):
                    continue
            seen.add(normalized)
            normalized_candidates.append(normalized)
        if not normalized_candidates:
            self.error(
                "text-coverage",
                "intermediate.json 中未找到可比较的源文本字段",
                "build/intermediate.json",
            )
            return

        excluded_candidates: set[str] = set()
        exclusions_path = self.repo / "tools" / "coverage-exclusions.json"
        if exclusions_path.is_file():
            try:
                exclusions = json.loads(exclusions_path.read_text(encoding="utf-8-sig"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                self.error("text-coverage", f"无法解析 tools/coverage-exclusions.json: {exc}", "tools/coverage-exclusions.json")
                exclusions = []
            excluded_candidates = {
                normalize_coverage_text(str(item.get("normalized", "")))
                for item in exclusions
                if isinstance(item, dict)
            }
            excluded_candidates.discard("")
            normalized_candidates = [
                candidate for candidate in normalized_candidates if candidate not in excluded_candidates
            ]

        markdown_text = "\n".join(self.documents[name].text for name in CHAPTER_MARKDOWN if name in self.documents)
        markdown_normalized = normalize_coverage_text(markdown_text)
        missing = [candidate for candidate in normalized_candidates if candidate not in markdown_normalized]
        editorial_changed: list[str] = []
        unexplained = list(missing)
        editorial_path = self.repo / "build" / "editorial" / "applied-changes.json"
        if editorial_path.is_file():
            try:
                editorial_changes = json.loads(editorial_path.read_text(encoding="utf-8-sig"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                self.error("text-coverage", f"无法解析 build/editorial/applied-changes.json: {exc}", "build/editorial/applied-changes.json")
                editorial_changes = []
            before_normalized = [
                normalize_coverage_text(str(change.get("before", "")))
                for change in editorial_changes
                if isinstance(change, dict)
            ]
            before_normalized = [value for value in before_normalized if len(value) >= 12]
            if before_normalized:
                editorial_changed = [
                    candidate
                    for candidate in missing
                    if any(candidate in before or before in candidate for before in before_normalized)
                ]
                changed_set = set(editorial_changed)
                unexplained = [candidate for candidate in missing if candidate not in changed_set]

        covered = len(normalized_candidates) - len(missing)
        accounted = covered + len(editorial_changed)
        ratio = accounted / len(normalized_candidates)
        self.text_coverage = {
            "candidates": len(normalized_candidates),
            "covered": covered,
            "missing": missing,
            "excluded": len(excluded_candidates),
            "editorial_changed": editorial_changed,
            "unexplained": unexplained,
            "ratio": ratio,
        }
        if unexplained:
            self.error(
                "text-coverage",
                f"源文本覆盖率 {ratio:.2%}（{accounted}/{len(normalized_candidates)}），有 {len(unexplained)} 段既未保留也未记录为编辑修订",
                "build/intermediate.json",
            )

    def summary(self) -> tuple[int, int]:
        errors = sum(issue.severity == "ERROR" for issue in self.issues)
        warnings = sum(issue.severity == "WARNING" for issue in self.issues)
        return errors, warnings

    def report_markdown(self) -> str:
        errors, warnings = self.summary()
        status = "失败" if errors else "通过"
        generated = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
        lines = [
            "# GitLab Tutorial 验证报告",
            "",
            f"- 仓库: `{self.repo}`",
            f"- 生成时间: {generated}",
            f"- 结果: **{status}**",
            f"- 错误: **{errors}**",
            f"- 警告: **{warnings}**",
            f"- 跳过项: **{len(self.skips)}**",
            "",
            "## 期望源计数",
            "",
            "| 项目 | 期望值 |",
            "| --- | ---: |",
            f"| 逻辑文本框 | {EXPECTED_SOURCE_COUNTS['logical_textboxes']} |",
            f"| 逻辑表格 | {EXPECTED_SOURCE_COUNTS['logical_tables']} |",
            f"| 图片出现次数 | {EXPECTED_SOURCE_COUNTS['image_occurrences']} |",
            f"| 唯一 PNG | {EXPECTED_SOURCE_COUNTS['unique_pngs']} |",
            f"| 图示 | {EXPECTED_SOURCE_COUNTS['diagrams']} |",
            "",
            "## 实际检查摘要",
            "",
            "| 检查项 | 实际值 |",
            "| --- | --- |",
            f"| 可读取 Markdown | {len(self.documents)}/{len(EXPECTED_MARKDOWN)} |",
            f"| Markdown 图片出现次数 | {len(self.images)} |",
            f"| 唯一图片路径 | {len(self.image_references)} |",
            f"| 代码块 | {len(self.fenced_blocks)} |",
            f"| 表格 | {len(self.tables)} |",
            f"| 清单数据行 | {len(self.manifest_rows)} |",
            f"| docx_png 清单行 | {self.manifest_counts.get('docx_png', 0)} |",
            f"| visio_diagram 清单行 | {self.manifest_counts.get('visio_diagram', 0)} |",
        ]
        if self.text_coverage is not None:
            lines.append(
                f"| 可选文本覆盖率 | {self.text_coverage['ratio']:.2%} ({self.text_coverage['covered'] + len(self.text_coverage['editorial_changed'])}/{self.text_coverage['candidates']}) |"
            )
            lines.append(
                f"| 编辑修订覆盖 | {len(self.text_coverage['editorial_changed'])} 段 |"
            )
            lines.append(
                f"| 明确排除的元数据 | {self.text_coverage['excluded']} 段 |"
            )
        else:
            lines.append("| 可选文本覆盖率 | 未执行 |")

        lines.extend(["", "## 错误明细", ""])
        if not errors:
            lines.append("无错误。")
        else:
            grouped: dict[str, list[Issue]] = defaultdict(list)
            for issue in self.issues:
                if issue.severity == "ERROR":
                    grouped[issue.category].append(issue)
            for category in sorted(grouped):
                category_issues = grouped[category]
                lines.append(f"### {category} ({len(category_issues)})")
                lines.append("")
                for issue in category_issues:
                    message = issue.message.replace("\n", " ")
                    lines.append(f"- `{issue.location()}`: {message}")
                lines.append("")

        if warnings:
            lines.extend(["## 警告", ""])
            for issue in self.issues:
                if issue.severity == "WARNING":
                    lines.append(f"- `{issue.location()}`: {issue.message}")
            lines.append("")
        if self.skips:
            lines.extend(["## 跳过", ""])
            lines.extend(f"- {skip}" for skip in self.skips)
            lines.append("")

        lines.extend(
            [
                "## 复跑命令",
                "",
                "```bash",
                "python tools/validate_markdown.py --repo . --report build/validation-report.md",
                "```",
                "",
            ]
        )
        return "\n".join(lines)


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    script_path = Path(__file__).resolve()
    default_repo = script_path.parent.parent
    parser = argparse.ArgumentParser(description="Validate the rebuilt GitLab tutorial Markdown and assets.")
    parser.add_argument("--repo", type=Path, default=default_repo, help="gitlab-tutorial repository root")
    parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help="Markdown report path (default: <repo>/build/validation-report.md)",
    )
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    repo = args.repo.resolve()
    if not repo.is_dir():
        print(f"Repository directory does not exist: {repo}", file=sys.stderr)
        return 2
    report_path = args.report.resolve() if args.report else repo / "build" / "validation-report.md"

    validator = Validator(repo)
    validator.run()
    try:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(validator.report_markdown(), encoding="utf-8", newline="\n")
    except OSError as exc:
        print(f"Could not write report: {exc}", file=sys.stderr)
        return 2

    errors, warnings = validator.summary()
    status = "FAILED" if errors else "PASSED"
    print(f"Validation {status}: {errors} error(s), {warnings} warning(s).")
    print(f"Report: {report_path}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
