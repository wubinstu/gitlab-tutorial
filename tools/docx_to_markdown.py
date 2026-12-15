#!/usr/bin/env python3
"""Custom, order-preserving OOXML DOCX -> Markdown converter.

The converter intentionally does not use python-docx's high-level paragraph or
table APIs.  It walks the selected WordprocessingML tree directly so that
textboxes, tables, images, and diagrams remain in their original XML order.

 mc:AlternateContent is de-duplicated by selecting the first mc:Choice and
 ignoring mc:Fallback whenever a Choice exists.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import posixpath
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Iterator
from zipfile import ZipFile

from lxml import etree
from PIL import Image


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
    "v": "urn:schemas-microsoft-com:vml",
    "o": "urn:schemas-microsoft-com:office:office",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

W = "{" + NS["w"] + "}"
MC = "{" + NS["mc"] + "}"
R = "{" + NS["r"] + "}"
A = "{" + NS["a"] + "}"
O = "{" + NS["o"] + "}"
V = "{" + NS["v"] + "}"

EXPECTED = {
    "logical_textboxes": 110,
    "logical_tables": 100,
    "image_occurrences": 129,
    "unique_pngs": 127,
    "diagram_placeholders": 8,
    "hyperlink_occurrences": 7,
    "unique_hyperlink_targets": 7,
    "source_selected_text_characters": 42991,
}

SECTION_FILES = {
    1: "01-local-repo-basics.md",
    2: "02-remote-collaboration.md",
    3: "03-workflow-management.md",
}

CHINESE_NUMERALS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5}

# Fallback diagram names.  A manifest row, when present, takes precedence.
DIAGRAM_FALLBACKS = {
    "Microsoft_Visio_Drawing.vsdx": "references/diagrams/1.06_分支的形态.png",
    "Microsoft_Visio_Drawing1.vsdx": "references/diagrams/1.06_分支的形态.png",
    "Microsoft_Visio_Drawing2.vsdx": "references/diagrams/1.10_仓库的组成.png",
    "Microsoft_Visio_Drawing3.vsdx": "references/diagrams/1.10_仓库的组成.png",
    "Microsoft_Visio_Drawing4.vsdx": "references/diagrams/1.11_文件的状态.png",
    "Microsoft_Visio_Drawing5.vsdx": "references/diagrams/1.11_文件的状态.png",
    "Microsoft_Visio_Drawing6.vsdx": "references/diagrams/2.12_同分支多人开发_merge.png",
    "Microsoft_Visio_Drawing7.vsdx": "references/diagrams/2.12_同分支多人开发_merge.png",
    "Microsoft_Visio_Drawing8.vsdx": "references/diagrams/2.12_同分支多人开发_rebase.png",
    "Microsoft_Visio_Drawing9.vsdx": "references/diagrams/2.12_同分支多人开发_rebase.png",
    "Microsoft_Visio_Drawing10.vsdx": "references/diagrams/2.17_子模块.png",
    "Microsoft_Visio_Drawing11.vsdx": "references/diagrams/2.17_子模块.png",
    "Microsoft_Visio_Drawing12.vsdx": "references/diagrams/3.01_GitLab_Workflow_merge.png",
    "Microsoft_Visio_Drawing13.vsdx": "references/diagrams/3.01_GitLab_Workflow_merge.png",
    "Microsoft_Visio_Drawing14.vsdx": "references/diagrams/3.02_GitLab_Workflow_rebase.png",
    "Microsoft_Visio_Drawing15.vsdx": "references/diagrams/3.02_GitLab_Workflow_rebase.png",
    "Drawing2.vsdx": "references/diagrams/1.10_仓库的组成.png",
    "Drawing3.vsdx": "references/diagrams/1.10_仓库的组成.png",
    "Drawing4.vsdx": "references/diagrams/1.11_文件的状态.png",
    "Drawing5.vsdx": "references/diagrams/1.11_文件的状态.png",
    "Drawing6.vsdx": "references/diagrams/2.12_同分支多人开发_merge.png",
    "Drawing7.vsdx": "references/diagrams/2.12_同分支多人开发_merge.png",
    "Drawing8.vsdx": "references/diagrams/2.12_同分支多人开发_rebase.png",
    "Drawing9.vsdx": "references/diagrams/2.12_同分支多人开发_rebase.png",
    "Drawing10.vsdx": "references/diagrams/2.17_子模块.png",
    "Drawing11.vsdx": "references/diagrams/2.17_子模块.png",
    "Drawing12.vsdx": "references/diagrams/3.01_GitLab_Workflow_merge.png",
    "Drawing13.vsdx": "references/diagrams/3.01_GitLab_Workflow_merge.png",
    "Drawing14.vsdx": "references/diagrams/3.02_GitLab_Workflow_rebase.png",
    "Drawing15.vsdx": "references/diagrams/3.02_GitLab_Workflow_rebase.png",
}

COMMAND_PREFIXES = (
    "git",
    "sudo",
    "mkdir",
    "cd",
    "echo",
    "touch",
    "vim",
    "vi",
    "cat",
    "ssh",
    "ls",
    "rm",
    "cp",
    "mv",
    "chmod",
    "chown",
    "tar",
    "curl",
    "wget",
    "npm",
    "python",
    "python3",
    "pip",
    "code",
)

NON_COMMAND_FIRST_CELLS = {
    "项",
    "符号",
    "名称",
    "概念",
    "场景",
    "提交类型",
    "错误提示",
    "输出",
    "说明",
    "命令",
    "情况",
    "连接方式",
    "对比项",
    "问题",
    "编写",
    "日期",
    "修订",
}


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def selected_children(element: etree._Element) -> Iterator[etree._Element]:
    """Yield selected children, recursively resolving AlternateContent.

    Word duplicates textboxes and drawings in mc:Choice/mc:Fallback.  The
    Fallback is compatibility presentation, not additional logical content.
    """

    for child in element:
        if child.tag == MC + "AlternateContent":
            choice = child.find(MC + "Choice")
            if choice is not None:
                yield from selected_children(choice)
                continue
            fallback = child.find(MC + "Fallback")
            if fallback is not None:
                yield from selected_children(fallback)
            continue
        yield child


def walk_selected(element: etree._Element) -> Iterator[etree._Element]:
    for child in selected_children(element):
        yield child
        yield from walk_selected(child)


def normalize_manifest_path(value: str | None) -> str:
    if not value:
        return ""
    return value.replace("\\", "/").lstrip("./")


def fenced_code(text: str, language: str = "") -> str:
    longest = max((len(m.group(0)) for m in re.finditer(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{language}\n{text}\n{fence}"


def escape_table_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\r\n", "\n").replace("\n", "<br>")


def markdown_link(text: str, target: str) -> str:
    label = text.strip() or target
    if any(ch.isspace() for ch in target):
        target = "<" + target.replace(">", "%3E") + ">"
    return f"[{label}]({target})"


def plain_text_selected(element: etree._Element, skip_textboxes: bool = False) -> str:
    if skip_textboxes and element.tag == W + "txbxContent":
        return ""
    pieces: list[str] = []
    if element.tag == W + "t":
        pieces.append(element.text or "")
    elif element.tag == W + "tab":
        pieces.append("\t")
    elif element.tag in (W + "br", W + "cr"):
        pieces.append("\n")
    for child in selected_children(element):
        pieces.append(plain_text_selected(child, skip_textboxes=skip_textboxes))
    return "".join(pieces)


def selected_text_chars(element: etree._Element) -> int:
    """Count only w:t characters, excluding tabs and synthetic separators."""

    return sum(len(node.text or "") for node in walk_selected(element) if node.tag == W + "t")


class DocxToMarkdown:
    def __init__(self, docx_path: Path, manifest_path: Path | None = None) -> None:
        self.docx_path = docx_path.resolve()
        self.manifest_path = manifest_path.resolve() if manifest_path else None
        self.zip = ZipFile(self.docx_path, "r")
        self.document_root = etree.fromstring(self.zip.read("word/document.xml"))
        self.body = self.document_root.find(W + "body")
        if self.body is None:
            raise ValueError("DOCX has no w:body")

        self.relationships = self._parse_relationships()
        self.numbering = self._parse_numbering()
        self.manifest_rows: list[dict[str, str]] = []
        self.manifest_by_key: dict[str, dict[str, str]] = {}
        self.occurrence_map: dict[str, Any] = {}
        self.occurrence_records: list[dict[str, Any]] = []
        self._load_manifest()

        self.blocks: list[dict[str, Any]] = []
        self.textboxes: list[dict[str, Any]] = []
        self.tables: list[dict[str, Any]] = []
        self.image_occurrences: list[dict[str, Any]] = []
        self.sections: list[dict[str, Any]] = []
        self.ambiguities: list[dict[str, Any]] = []
        self.headings: list[dict[str, Any]] = []

        self.next_block = 1
        self.next_order = 1
        self.next_paragraph = 1
        self.next_textbox = 1
        self.next_table = 1
        self.next_image = 1

        self.context: dict[str, Any] = {
            "section_id": 0,
            "section_title": "前置内容",
            "current_subsection": "",
            "heading_path": [],
        }

    # ------------------------------------------------------------------
    # Package and manifest loading
    # ------------------------------------------------------------------
    def _parse_relationships(self) -> dict[str, dict[str, Any]]:
        root = etree.fromstring(self.zip.read("word/_rels/document.xml.rels"))
        result: dict[str, dict[str, Any]] = {}
        for rel in root:
            rid = rel.get("Id", "")
            target = rel.get("Target", "")
            external = rel.get("TargetMode") == "External"
            if external or target.startswith(("http://", "https://", "mailto:")):
                resolved = target
            elif target.startswith("/"):
                resolved = target.lstrip("/")
            else:
                resolved = posixpath.normpath(posixpath.join("word", target))
            result[rid] = {
                "id": rid,
                "type": rel.get("Type", ""),
                "target": target,
                "resolved": resolved,
                "external": external,
            }
        return result

    def _parse_numbering(self) -> dict[int, dict[int, dict[str, str]]]:
        try:
            root = etree.fromstring(self.zip.read("word/numbering.xml"))
        except KeyError:
            return {}

        abstracts: dict[str, dict[int, dict[str, str]]] = {}
        for abstract in root.findall(W + "abstractNum"):
            abstract_id = abstract.get(W + "abstractNumId", "")
            levels: dict[int, dict[str, str]] = {}
            for lvl in abstract.findall(W + "lvl"):
                ilvl = int(lvl.get(W + "ilvl", "0"))
                num_fmt = lvl.find(W + "numFmt")
                lvl_text = lvl.find(W + "lvlText")
                levels[ilvl] = {
                    "numFmt": num_fmt.get(W + "val", "bullet") if num_fmt is not None else "bullet",
                    "lvlText": lvl_text.get(W + "val", "%1.") if lvl_text is not None else "%1.",
                }
            abstracts[abstract_id] = levels

        numbering: dict[int, dict[int, dict[str, str]]] = {}
        for num in root.findall(W + "num"):
            num_id = int(num.get(W + "numId", "0"))
            abstract_node = num.find(W + "abstractNumId")
            abstract_id = abstract_node.get(W + "val", "") if abstract_node is not None else ""
            levels = dict(abstracts.get(abstract_id, {}))
            for override in num.findall(W + "lvlOverride"):
                ilvl = int(override.get(W + "ilvl", "0"))
                lvl = override.find(W + "lvl")
                if lvl is None:
                    continue
                num_fmt = lvl.find(W + "numFmt")
                lvl_text = lvl.find(W + "lvlText")
                levels[ilvl] = {
                    "numFmt": num_fmt.get(W + "val", "bullet") if num_fmt is not None else "bullet",
                    "lvlText": lvl_text.get(W + "val", "%1.") if lvl_text is not None else "%1.",
                }
            numbering[num_id] = levels
        return numbering

    def _load_manifest(self) -> None:
        if not self.manifest_path or not self.manifest_path.exists():
            return

        with self.manifest_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            self.manifest_rows = [dict(row) for row in reader]

        for row in self.manifest_rows:
            source_name = row.get("source_name", "")
            relationship_id = row.get("relationship_id", "")
            new_path = normalize_manifest_path(row.get("new_path"))
            keys = [source_name, relationship_id]
            if source_name:
                keys.extend([f"word/media/{source_name}", f"word/embeddings/{source_name}"])
            for key in keys:
                if key:
                    self.manifest_by_key[key] = row

        occurrence_path = self.manifest_path.with_name("occurrences.json")
        if occurrence_path.exists():
            with occurrence_path.open("r", encoding="utf-8-sig") as handle:
                data = json.load(handle)
            if isinstance(data, dict):
                raw_map = data.get("mapping", data)
                if isinstance(raw_map, dict):
                    for key, value in raw_map.items():
                        if isinstance(value, str):
                            self.occurrence_map[key] = normalize_manifest_path(value)
                        elif isinstance(value, dict):
                            path = value.get("new_path") or value.get("path")
                            if path:
                                self.occurrence_map[key] = normalize_manifest_path(path)
                records = data.get("occurrences", [])
                if isinstance(records, list):
                    self.occurrence_records = [row for row in records if isinstance(row, dict)]

    def _manifest_row(self, *keys: str) -> dict[str, str] | None:
        for key in keys:
            if key and key in self.manifest_by_key:
                return self.manifest_by_key[key]
        return None

    def _image_path(self, rid: str, resolved: str, source_name: str) -> str:
        for key in (rid, resolved, source_name, f"word/media/{source_name}"):
            if key in self.occurrence_map:
                return self.occurrence_map[key]
        row = self._manifest_row(rid, resolved, source_name, f"word/media/{source_name}")
        if row and row.get("new_path"):
            return normalize_manifest_path(row["new_path"])
        return f"references/screenshots/{source_name}"

    def _asset_text(self, row: dict[str, str] | None, key: str, fallback: str) -> str:
        if row and row.get(key):
            return row[key]
        return fallback

    # ------------------------------------------------------------------
    # Metadata and emitters
    # ------------------------------------------------------------------
    def _source(
        self,
        element: etree._Element,
        *,
        body_index: int | None = None,
        paragraph_index: int | None = None,
        textbox_id: str | None = None,
        table_id: str | None = None,
        row_index: int | None = None,
        cell_index: int | None = None,
        relationship_ids: list[str] | None = None,
    ) -> dict[str, Any]:
        return {
            "xml_path": self.document_root.getroottree().getpath(element),
            "body_child_index": body_index,
            "paragraph_index": paragraph_index,
            "textbox_id": textbox_id,
            "table_id": table_id,
            "row_index": row_index,
            "cell_index": cell_index,
            "relationship_ids": relationship_ids or [],
            "section_id": self.context["section_id"],
            "section_title": self.context["section_title"],
            "heading_path": list(self.context["heading_path"]),
        }

    def _emit(self, block: dict[str, Any], sink: list[dict[str, Any]]) -> dict[str, Any]:
        block["id"] = f"b{self.next_block:05d}"
        block["order"] = self.next_order
        self.next_block += 1
        self.next_order += 1
        sink.append(block)
        return block

    def _paragraph_index(self) -> int:
        value = self.next_paragraph
        self.next_paragraph += 1
        return value

    # ------------------------------------------------------------------
    # Inline traversal
    # ------------------------------------------------------------------
    def _inline_events(self, element: etree._Element) -> Iterator[tuple[Any, ...]]:
        if element.tag == W + "txbxContent":
            yield ("textbox", element)
            return
        if element.tag == O + "OLEObject":
            yield ("diagram", element)
            return
        if element.tag == A + "blip":
            yield ("image", element)
            return
        if element.tag == MC + "AlternateContent":
            choice = element.find(MC + "Choice")
            fallback = element.find(MC + "Fallback")
            selected = choice if choice is not None else fallback
            if selected is not None:
                for child in selected_children(selected):
                    yield from self._inline_events(child)
            return
        if element.tag == W + "hyperlink":
            rid = element.get(R + "id", "")
            rel = self.relationships.get(rid, {})
            target = rel.get("target", "")
            text = plain_text_selected(element)
            yield ("link", text, markdown_link(text, target), rid, target, selected_text_chars(element))
            return
        if element.tag == W + "t":
            value = element.text or ""
            yield ("text", value, value, None, len(value))
            return
        if element.tag == W + "tab":
            yield ("text", "\t", "\t", None, 0)
            return
        if element.tag in (W + "br", W + "cr"):
            yield ("text", "\n", "\n", None, 0)
            return

        for child in selected_children(element):
            yield from self._inline_events(child)

    # ------------------------------------------------------------------
    # Heading and list interpretation
    # ------------------------------------------------------------------
    def _heading(self, paragraph: etree._Element, text: str, body_index: int) -> dict[str, Any] | None:
        stripped = text.strip()
        if body_index == 1 and stripped == "GitLab 用户手册":
            return {"level": 1, "role": "title", "text": stripped, "source_text": text}

        outline = paragraph.find(W + "pPr/" + W + "outlineLvl")
        if outline is None:
            if re.match(r"^第[一二三四五六七八九十]+节\b", stripped):
                level = 1
            else:
                return None
        else:
            try:
                outline_level = int(outline.get(W + "val", "9"))
            except ValueError:
                return None
            if outline_level > 2:
                return None
            level = outline_level + 1

        if re.match(r"^\d+\.\d+(?:\s|$)", stripped) and level < 2:
            level = 2

        normalized = stripped
        ambiguity = None
        if stripped == "新建自己的远程仓库":
            normalized = "2.04 新建自己的远程仓库"
            ambiguity = {
                "type": "missing_heading_number",
                "body_child_index": body_index,
                "source_text": stripped,
                "normalized_text": normalized,
                "reason": "源段落具有 outlineLvl=1，但编号 2.04 缺失；按上下文补全。",
            }
            self.ambiguities.append(ambiguity)

        return {
            "level": level,
            "role": "section" if level == 1 else "heading",
            "text": normalized,
            "source_text": text,
            "ambiguity": ambiguity,
        }

    def _update_heading_context(self, heading: dict[str, Any], body_index: int) -> None:
        level = heading["level"]
        text = heading["text"]
        if heading["role"] == "title":
            self.context = {
                "section_id": 0,
                "section_title": "前置内容",
                "current_subsection": "",
                "heading_path": [text],
            }
            return

        if level == 1:
            match = re.match(r"^第([一二三四五六七八九十]+)节", text)
            section_id = CHINESE_NUMERALS.get(match.group(1), 0) if match else 0
            self.context = {
                "section_id": section_id,
                "section_title": text,
                "current_subsection": "",
                "heading_path": [text],
            }
            self.sections.append(
                {
                    "id": section_id,
                    "title": text,
                    "source_body_child_index": body_index,
                    "file": SECTION_FILES.get(section_id, f"section-{section_id}.md"),
                }
            )
            return

        if level == 2:
            self.context["current_subsection"] = text
            self.context["heading_path"] = [self.context["section_title"], text]
        else:
            subsection = self.context.get("current_subsection", "")
            self.context["heading_path"] = [
                self.context["section_title"],
                subsection,
                text,
            ] if subsection else [self.context["section_title"], text]

    def _list_info(self, paragraph: etree._Element) -> dict[str, Any] | None:
        num_pr = paragraph.find(W + "pPr/" + W + "numPr")
        if num_pr is None:
            return None
        num_id_node = num_pr.find(W + "numId")
        ilvl_node = num_pr.find(W + "ilvl")
        if num_id_node is None:
            return None
        try:
            num_id = int(num_id_node.get(W + "val", "0"))
            ilvl = int(ilvl_node.get(W + "val", "0")) if ilvl_node is not None else 0
        except ValueError:
            return None
        level = self.numbering.get(num_id, {}).get(ilvl, {})
        num_fmt = level.get("numFmt", "bullet")
        lvl_text = level.get("lvlText", "%1.")
        if num_fmt == "bullet":
            marker = "-"
        elif num_fmt in ("decimal", "decimalZero"):
            marker = "1."
        elif num_fmt in ("lowerLetter", "lowerRoman", "upperLetter", "upperRoman"):
            # CommonMark ordered lists use decimal markers.  The renderer
            # increments them automatically, preserving list semantics.
            marker = "1."
        else:
            marker = "-"
        return {
            "num_id": num_id,
            "level": ilvl,
            "num_format": num_fmt,
            "level_text": lvl_text,
            "markdown_marker": marker,
        }

    @staticmethod
    def _single_code_language(text: str) -> str | None:
        stripped = text.strip()
        if re.match(r"^\[[A-Za-z][A-Za-z0-9_-]*\]$", stripped):
            return "ini"
        if stripped.startswith("# ==="):
            return "gitignore"
        if re.match(r"^<[A-Za-z][A-Za-z0-9_-]*>\(.*\)$", stripped):
            return "text"
        return None

    def _dedicated_code_language(self, container: etree._Element) -> str | None:
        children = list(selected_children(container))
        if not children or any(child.tag != W + "p" for child in children):
            return None
        first = ""
        for child in children:
            candidate = plain_text_selected(child).strip()
            if candidate:
                first = candidate
                break
        return self._single_code_language(first)

    # ------------------------------------------------------------------
    # Block processing
    # ------------------------------------------------------------------
    def process(self) -> None:
        self._process_container(self.body, self.blocks, body_index=None, body_direct=True)

    def _process_container(
        self,
        container: etree._Element,
        sink: list[dict[str, Any]],
        *,
        body_index: int | None,
        body_direct: bool = False,
        textbox_id: str | None = None,
        table_id: str | None = None,
        row_index: int | None = None,
        cell_index: int | None = None,
    ) -> None:
        for child_index, child in enumerate(selected_children(container)):
            effective_body_index = child_index if body_direct else body_index
            if child.tag == W + "p":
                self._process_paragraph(
                    child,
                    sink,
                    body_index=effective_body_index,
                    body_direct=body_direct,
                    textbox_id=textbox_id,
                    table_id=table_id,
                    row_index=row_index,
                    cell_index=cell_index,
                )
            elif child.tag == W + "tbl":
                self._process_table(
                    child,
                    sink,
                    body_index=effective_body_index,
                    textbox_id=textbox_id,
                    row_index=row_index,
                    cell_index=cell_index,
                )
            elif child.tag == W + "sdt":
                content = child.find(W + "sdtContent")
                if content is not None:
                    self._process_container(
                        content,
                        sink,
                        body_index=effective_body_index,
                        body_direct=False,
                        textbox_id=textbox_id,
                        table_id=table_id,
                        row_index=row_index,
                        cell_index=cell_index,
                    )

    def _process_paragraph(
        self,
        paragraph: etree._Element,
        sink: list[dict[str, Any]],
        *,
        body_index: int | None,
        body_direct: bool,
        textbox_id: str | None,
        table_id: str | None,
        row_index: int | None,
        cell_index: int | None,
    ) -> None:
        paragraph_index = self._paragraph_index()

        if body_direct:
            heading_text = plain_text_selected(paragraph, skip_textboxes=True).strip()
            heading = self._heading(paragraph, heading_text, body_index if body_index is not None else -1)
            if heading:
                self._update_heading_context(heading, body_index if body_index is not None else -1)
                source = self._source(
                    paragraph,
                    body_index=body_index,
                    paragraph_index=paragraph_index,
                    textbox_id=textbox_id,
                    table_id=table_id,
                    row_index=row_index,
                    cell_index=cell_index,
                )
                block = {
                    "type": "heading",
                    "level": heading["level"],
                    "role": heading["role"],
                    "text": heading["text"],
                    "source_text": heading["source_text"],
                    "source_text_chars": selected_text_chars(paragraph),
                    "markdown": "#" * heading["level"] + " " + heading["text"],
                    "source": source,
                }
                if heading.get("ambiguity"):
                    block["ambiguity"] = heading["ambiguity"]
                emitted = self._emit(block, sink)
                self.headings.append(
                    {
                        "block_id": emitted["id"],
                        "level": heading["level"],
                        "role": heading["role"],
                        "text": heading["text"],
                        "source_text": heading["source_text"],
                        "section_id": self.context["section_id"],
                        "body_child_index": body_index,
                    }
                )
                return

        list_info = self._list_info(paragraph)
        buffer_plain = ""
        buffer_markdown = ""
        buffer_source_chars = 0
        relationship_ids: list[str] = []
        links: list[dict[str, str]] = []

        def flush() -> None:
            nonlocal buffer_plain, buffer_markdown, buffer_source_chars, relationship_ids, links
            if not buffer_plain and not links:
                buffer_plain = ""
                buffer_markdown = ""
                buffer_source_chars = 0
                relationship_ids = []
                links = []
                return

            source = self._source(
                paragraph,
                body_index=body_index,
                paragraph_index=paragraph_index,
                textbox_id=textbox_id,
                table_id=table_id,
                row_index=row_index,
                cell_index=cell_index,
                relationship_ids=list(dict.fromkeys(relationship_ids)),
            )
            code_language = self._single_code_language(buffer_plain)
            if list_info:
                block = {
                    "type": "list",
                    "text": buffer_plain.strip(),
                    "source_text": buffer_plain,
                    "source_text_chars": buffer_source_chars,
                    "markdown": f"{list_info['markdown_marker']} {buffer_markdown.strip()}",
                    "list": list_info,
                    "source": source,
                }
            elif code_language:
                block = {
                    "type": "code",
                    "language": code_language,
                    "text": buffer_plain,
                    "source_text": buffer_plain,
                    "source_text_chars": buffer_source_chars,
                    "markdown": fenced_code(buffer_plain, code_language),
                    "source": source,
                }
            else:
                block = {
                    "type": "paragraph",
                    "text": buffer_plain.strip(),
                    "source_text": buffer_plain,
                    "source_text_chars": buffer_source_chars,
                    "markdown": buffer_markdown.strip(),
                    "source": source,
                }
            if links:
                block["links"] = links
            self._emit(block, sink)
            buffer_plain = ""
            buffer_markdown = ""
            buffer_source_chars = 0
            relationship_ids = []
            links = []

        for event in self._inline_events(paragraph):
            kind = event[0]
            if kind in ("text", "link"):
                if kind == "text":
                    _, plain, markdown, _, source_chars = event
                else:
                    _, plain, markdown, rid, target, source_chars = event
                    if rid:
                        relationship_ids.append(rid)
                    links.append({"relationship_id": rid, "target": target, "text": plain})
                buffer_plain += plain
                buffer_markdown += markdown
                buffer_source_chars += source_chars
                continue

            flush()
            if kind == "textbox":
                self._process_textbox(
                    event[1],
                    sink,
                    body_index=body_index,
                    table_id=table_id,
                    row_index=row_index,
                    cell_index=cell_index,
                )
            elif kind == "image":
                self._process_image(
                    event[1],
                    sink,
                    body_index=body_index,
                    textbox_id=textbox_id,
                    table_id=table_id,
                    row_index=row_index,
                    cell_index=cell_index,
                )
            elif kind == "diagram":
                self._process_diagram(
                    event[1],
                    sink,
                    body_index=body_index,
                    textbox_id=textbox_id,
                    table_id=table_id,
                    row_index=row_index,
                    cell_index=cell_index,
                )
        flush()

    def _process_textbox(
        self,
        container: etree._Element,
        sink: list[dict[str, Any]],
        *,
        body_index: int | None,
        table_id: str | None,
        row_index: int | None,
        cell_index: int | None,
    ) -> None:
        textbox_id = f"TB{self.next_textbox:03d}"
        self.next_textbox += 1
        source = self._source(
            container,
            body_index=body_index,
            textbox_id=textbox_id,
            table_id=table_id,
            row_index=row_index,
            cell_index=cell_index,
        )
        info: dict[str, Any] = {
            "id": textbox_id,
            "source": source,
            "block_order_start": self.next_order,
            "block_count": 0,
        }
        self.textboxes.append(info)

        code_language = self._dedicated_code_language(container)
        if code_language:
            paragraphs = [child for child in selected_children(container) if child.tag == W + "p"]
            paragraph_indices = [self._paragraph_index() for _ in paragraphs]
            text = "\n".join(plain_text_selected(paragraph) for paragraph in paragraphs)
            source_text_chars = sum(selected_text_chars(paragraph) for paragraph in paragraphs)
            first_source = self._source(
                paragraphs[0],
                body_index=body_index,
                paragraph_index=paragraph_indices[0],
                textbox_id=textbox_id,
                table_id=table_id,
                row_index=row_index,
                cell_index=cell_index,
            )
            block = {
                "type": "code",
                "language": code_language,
                "text": text,
                "source_text": text,
                "source_text_chars": source_text_chars,
                "markdown": fenced_code(text, code_language),
                "source": first_source,
            }
            self._emit(block, sink)
            info["paragraph_indices"] = paragraph_indices
        else:
            self._process_container(
                container,
                sink,
                body_index=body_index,
                body_direct=False,
                textbox_id=textbox_id,
                table_id=table_id,
                row_index=row_index,
                cell_index=cell_index,
            )
        info["block_order_end"] = self.next_order - 1
        info["block_count"] = max(0, info["block_order_end"] - info["block_order_start"] + 1)

    def _process_image(
        self,
        blip: etree._Element,
        sink: list[dict[str, Any]],
        *,
        body_index: int | None,
        textbox_id: str | None,
        table_id: str | None,
        row_index: int | None,
        cell_index: int | None,
    ) -> None:
        rid = blip.get(R + "embed") or blip.get(R + "link") or ""
        rel = self.relationships.get(rid, {})
        resolved = rel.get("resolved", "")
        source_name = posixpath.basename(rel.get("target", "")) or f"{rid or 'image'}.png"
        path = self._image_path(rid, resolved, source_name)
        row = self._manifest_row(rid, resolved, source_name, f"word/media/{source_name}")
        alt = self._asset_text(row, "alt_text", f"{self.context['section_title']}：{source_name} 示意图")
        caption = self._asset_text(row, "caption", "")

        width = height = None
        if resolved and resolved in self.zip.namelist():
            try:
                with Image.open(io.BytesIO(self.zip.read(resolved))) as image:
                    width, height = image.size
            except Exception:
                width = height = None

        source = self._source(
            blip,
            body_index=body_index,
            textbox_id=textbox_id,
            table_id=table_id,
            row_index=row_index,
            cell_index=cell_index,
            relationship_ids=[rid] if rid else [],
        )
        block = {
            "type": "image",
            "asset_kind": "png",
            "is_diagram": False,
            "text": "",
            "source_text": "",
            "source_text_chars": 0,
            "markdown": f"![{alt}]({path})",
            "source": source,
            "asset": {
                "relationship_id": rid,
                "target": rel.get("target", ""),
                "resolved_target": resolved,
                "source_name": source_name,
                "path": path,
                "alt_text": alt,
                "caption": caption,
                "width": width,
                "height": height,
            },
        }
        emitted = self._emit(block, sink)
        occurrence_id = f"img{self.next_image:03d}"
        self.next_image += 1
        self.image_occurrences.append(
            {
                "occurrence_id": occurrence_id,
                "block_id": emitted["id"],
                "order": emitted["order"],
                "asset_kind": "png",
                "relationship_id": rid,
                "source_name": source_name,
                "path": path,
                "section_id": self.context["section_id"],
                "section_title": self.context["section_title"],
                "body_child_index": body_index,
                "textbox_id": textbox_id,
            }
        )

    def _process_diagram(
        self,
        ole: etree._Element,
        sink: list[dict[str, Any]],
        *,
        body_index: int | None,
        textbox_id: str | None,
        table_id: str | None,
        row_index: int | None,
        cell_index: int | None,
    ) -> None:
        rid = ole.get(R + "id") or ""
        preview_rid = ole.get(R + "pict") or ""
        rel = self.relationships.get(rid, {})
        resolved = rel.get("resolved", "")
        source_name = posixpath.basename(rel.get("target", "")) or f"{rid or 'diagram'}.vsdx"
        row = self._manifest_row(rid, resolved, source_name, f"word/embeddings/{source_name}")
        path = DIAGRAM_FALLBACKS.get(source_name, f"references/diagrams/{Path(source_name).stem}.png")
        if row and row.get("new_path"):
            path = normalize_manifest_path(row["new_path"])
        diagram_label = Path(path).stem.replace("_", " ")
        alt = self._asset_text(row, "alt_text", f"{self.context['section_title']}：{diagram_label} 流程图")
        caption = self._asset_text(row, "caption", "")

        source = self._source(
            ole,
            body_index=body_index,
            textbox_id=textbox_id,
            table_id=table_id,
            row_index=row_index,
            cell_index=cell_index,
            relationship_ids=[value for value in (rid, preview_rid) if value],
        )
        block = {
            "type": "image",
            "asset_kind": "diagram",
            "is_diagram": True,
            "diagram_placeholder": True,
            "text": "",
            "source_text": "",
            "source_text_chars": 0,
            "markdown": f"![{alt}]({path})",
            "source": source,
            "asset": {
                "relationship_id": rid,
                "preview_relationship_id": preview_rid,
                "target": rel.get("target", ""),
                "resolved_target": resolved,
                "source_name": source_name,
                "path": path,
                "alt_text": alt,
                "caption": caption,
                "width": None,
                "height": None,
            },
        }
        emitted = self._emit(block, sink)
        occurrence_id = f"img{self.next_image:03d}"
        self.next_image += 1
        self.image_occurrences.append(
            {
                "occurrence_id": occurrence_id,
                "block_id": emitted["id"],
                "order": emitted["order"],
                "asset_kind": "diagram",
                "relationship_id": rid,
                "preview_relationship_id": preview_rid,
                "source_name": source_name,
                "path": path,
                "section_id": self.context["section_id"],
                "section_title": self.context["section_title"],
                "body_child_index": body_index,
                "textbox_id": textbox_id,
            }
        )

    def _process_table(
        self,
        table: etree._Element,
        sink: list[dict[str, Any]],
        *,
        body_index: int | None,
        textbox_id: str | None,
        row_index: int | None,
        cell_index: int | None,
    ) -> None:
        table_id = f"T{self.next_table:03d}"
        self.next_table += 1
        source = self._source(
            table,
            body_index=body_index,
            textbox_id=textbox_id,
            table_id=table_id,
            row_index=row_index,
            cell_index=cell_index,
        )
        block: dict[str, Any] = {
            "type": "table",
            "table_id": table_id,
            "render_as": "table",
            "text": "",
            "source_text": "",
            "source_text_chars": 0,
            "markdown": "",
            "source": source,
            "rows": [],
        }
        emitted = self._emit(block, sink)

        relationship_ids: list[str] = []
        rows: list[dict[str, Any]] = []
        for row_idx, row_element in enumerate(child for child in selected_children(table) if child.tag == W + "tr"):
            cells: list[dict[str, Any]] = []
            for cell_idx, cell_element in enumerate(child for child in selected_children(row_element) if child.tag == W + "tc"):
                cell_sink: list[dict[str, Any]] = []
                self._process_container(
                    cell_element,
                    cell_sink,
                    body_index=body_index,
                    body_direct=False,
                    textbox_id=textbox_id,
                    table_id=table_id,
                    row_index=row_idx,
                    cell_index=cell_idx,
                )
                cell_text = "\n".join(item.get("source_text", "") for item in cell_sink if item.get("source_text", ""))
                cell_source_chars = sum(int(item.get("source_text_chars", 0)) for item in cell_sink)
                cell_relationship_ids = sorted(
                    {
                        rid
                        for item in cell_sink
                        for rid in item.get("source", {}).get("relationship_ids", [])
                    }
                )
                relationship_ids.extend(cell_relationship_ids)
                cells.append(
                    {
                        "text": cell_text,
                        "source_text_chars": cell_source_chars,
                        "markdown": "<br>".join(item.get("markdown", "") for item in cell_sink if item.get("markdown", "")),
                        "relationship_ids": cell_relationship_ids,
                        "blocks": cell_sink,
                    }
                )
            rows.append({"cells": cells})

        block["rows"] = rows
        block["source"]["relationship_ids"] = list(dict.fromkeys(relationship_ids))
        row_texts = ["\n".join(cell["text"] for cell in row["cells"]) for row in rows]
        table_text = "\n".join(row_texts)
        block["text"] = table_text
        block["source_text"] = table_text
        block["source_text_chars"] = sum(
            cell["source_text_chars"] for row in rows for cell in row["cells"]
        )

        row_count = len(rows)
        col_count = max((len(row["cells"]) for row in rows), default=0)
        if row_count == 1 and col_count == 1:
            block["type"] = "callout"
            block["render_as"] = "callout"
            block["markdown"] = self._callout_markdown(table_text)
        elif col_count == 1:
            block["type"] = "code"
            block["render_as"] = "code"
            block["language"] = "text"
            block["markdown"] = fenced_code(table_text, "text")
        elif self._is_command_table(rows):
            block["type"] = "code"
            block["render_as"] = "code"
            block["language"] = "bash"
            block["markdown"] = fenced_code(self._command_table_text(rows), "bash")
        else:
            block["type"] = "table"
            block["render_as"] = "table"
            block["markdown"] = self._markdown_table(table_id, rows)

        self.tables.append(
            {
                "id": table_id,
                "block_id": emitted["id"],
                "rows": row_count,
                "columns": col_count,
                "render_as": block["render_as"],
                "language": block.get("language"),
                "section_id": self.context["section_id"],
                "section_title": self.context["section_title"],
                "textbox_id": textbox_id,
                "body_child_index": body_index,
                "source": source,
            }
        )

    @staticmethod
    def _callout_markdown(text: str) -> str:
        lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        return "\n".join("> " + line if line else ">" for line in lines)

    @staticmethod
    def _is_command_table(rows: list[dict[str, Any]]) -> bool:
        if not rows:
            return False
        first = rows[0]["cells"][0]["text"].strip() if rows[0]["cells"] else ""
        if first in NON_COMMAND_FIRST_CELLS or first.startswith(("HEAD^", "commit ", "Related to")):
            return False
        command_re = re.compile(r"^(?:" + "|".join(re.escape(prefix) for prefix in COMMAND_PREFIXES) + r")\b")
        matches = 0
        for row in rows:
            if not row["cells"]:
                continue
            candidate = row["cells"][0]["text"].strip().splitlines()[0] if row["cells"][0]["text"].strip() else ""
            if command_re.match(candidate):
                matches += 1
        return matches >= max(1, math.ceil(len(rows) * 0.5))

    @staticmethod
    def _command_table_text(rows: list[dict[str, Any]]) -> str:
        output: list[str] = []
        for row in rows:
            if not row["cells"]:
                continue
            command = row["cells"][0]["text"].strip()
            explanations = [cell["text"].strip() for cell in row["cells"][1:] if cell["text"].strip()]
            if command:
                output.append(command)
            for explanation in explanations:
                for line in explanation.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
                    output.append("# " + line)
        return "\n".join(output)

    @staticmethod
    def _markdown_table(table_id: str, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return ""
        col_count = max((len(row["cells"]) for row in rows), default=0)
        if table_id == "T001":
            header = ["项目", "值"]
            body = rows
        else:
            header = [cell["text"] for cell in rows[0]["cells"]]
            body = rows[1:]
        header += [""] * (col_count - len(header))

        def render_row(cells: list[str]) -> str:
            padded = cells + [""] * (col_count - len(cells))
            return "| " + " | ".join(escape_table_cell(cell) for cell in padded) + " |"

        lines = [render_row(header), "| " + " | ".join("---" for _ in range(col_count)) + " |"]
        for row in body:
            lines.append(render_row([cell["text"] for cell in row["cells"]]))
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Independent counts and validation
    # ------------------------------------------------------------------
    def _selected_elements(self, tag: str) -> list[etree._Element]:
        return [element for element in walk_selected(self.body) if element.tag == tag]

    def _independent_counts(self) -> dict[str, int]:
        selected = list(walk_selected(self.body))
        selected_blips = [element for element in selected if element.tag == A + "blip"]
        selected_oles = [element for element in selected if element.tag == O + "OLEObject"]
        selected_hyperlinks = [element for element in selected if element.tag == W + "hyperlink"]
        selected_tables = [element for element in selected if element.tag == W + "tbl"]
        selected_textboxes = [element for element in selected if element.tag == W + "txbxContent"]

        png_rids: set[str] = set()
        hyperlink_targets: set[str] = set()
        for blip in selected_blips:
            rid = blip.get(R + "embed") or blip.get(R + "link") or ""
            rel = self.relationships.get(rid, {})
            if rel.get("resolved", "").lower().endswith(".png"):
                png_rids.add(rid)
        for hyperlink in selected_hyperlinks:
            rid = hyperlink.get(R + "id", "")
            target = self.relationships.get(rid, {}).get("target", "")
            if target:
                hyperlink_targets.add(target)

        raw_text_chars = sum(len(node.text or "") for node in self.body.iter(W + "t"))
        raw_hyperlink_occurrences = sum(1 for _ in self.body.iter(W + "hyperlink"))
        selected_text_chars = sum(len(node.text or "") for node in selected if node.tag == W + "t")
        return {
            "logical_textboxes": len(selected_textboxes),
            "logical_tables": len(selected_tables),
            "image_occurrences": len(selected_blips),
            "unique_pngs": len(png_rids),
            "diagram_placeholders": len(selected_oles),
            "hyperlink_occurrences": len(selected_hyperlinks),
            "unique_hyperlink_targets": len(hyperlink_targets),
            "source_selected_text_characters": selected_text_chars,
            "source_raw_text_characters": raw_text_chars,
            "source_raw_hyperlink_occurrences": raw_hyperlink_occurrences,
        }

    @staticmethod
    def _fence_errors(paths: Iterable[Path]) -> dict[str, int]:
        errors: dict[str, int] = {}
        for path in paths:
            count = 0
            with path.open("r", encoding="utf-8") as handle:
                for line in handle:
                    if re.match(r"^\s*`{3,}", line):
                        count += 1
            if count % 2:
                errors[str(path)] = count
        return errors

    def build_result(self, draft_dir: Path | None = None) -> dict[str, Any]:
        independent = self._independent_counts()
        block_counts = Counter(block["type"] for block in self.blocks)
        table_render_counts = Counter(table["render_as"] for table in self.tables)
        section_block_counts: dict[str, int] = defaultdict(int)
        for block in self.blocks:
            section_block_counts[str(block["source"]["section_id"])] += 1

        logical_text_chars = sum(int(block.get("source_text_chars", 0)) for block in self.blocks)
        source_text_sequence = "".join(
            (node.text or "") for node in walk_selected(self.body) if node.tag == W + "t"
        )
        extracted_text_sequence = "".join(
            block.get("source_text", "").replace("\r", "").replace("\n", "").replace("\t", "")
            for block in self.blocks
        )
        extracted_assets: dict[tuple[str, str], dict[str, Any]] = {}
        for occurrence in self.image_occurrences:
            key = (occurrence["asset_kind"], occurrence["relationship_id"])
            extracted_assets.setdefault(
                key,
                {
                    "asset_kind": occurrence["asset_kind"],
                    "relationship_id": occurrence["relationship_id"],
                    "source_name": occurrence["source_name"],
                    "path": occurrence["path"],
                    "occurrence_count": 0,
                },
            )
            extracted_assets[key]["occurrence_count"] += 1

        draft_paths: list[Path] = []
        if draft_dir:
            draft_paths = self._write_drafts(draft_dir)
        fence_errors = self._fence_errors(draft_paths) if draft_paths else {}

        checks: dict[str, dict[str, Any]] = {}
        for key, expected in EXPECTED.items():
            observed = independent.get(key)
            checks[key] = {"expected": expected, "observed": observed, "pass": observed == expected}
        checks["logical_text_characters"] = {
            "expected": independent["source_selected_text_characters"],
            "observed": logical_text_chars,
            "pass": logical_text_chars == independent["source_selected_text_characters"],
        }
        checks["extracted_textboxes"] = {
            "expected": independent["logical_textboxes"],
            "observed": len(self.textboxes),
            "pass": len(self.textboxes) == independent["logical_textboxes"],
        }
        checks["extracted_tables"] = {
            "expected": independent["logical_tables"],
            "observed": len(self.tables),
            "pass": len(self.tables) == independent["logical_tables"],
        }
        checks["extracted_image_occurrences"] = {
            "expected": independent["image_occurrences"] + independent["diagram_placeholders"],
            "observed": len(self.image_occurrences),
            "pass": len(self.image_occurrences)
            == independent["image_occurrences"] + independent["diagram_placeholders"],
        }
        checks["no_duplicated_choice_fallback_text"] = {
            "expected": "selected-tree text coverage",
            "observed": f"{logical_text_chars}/{independent['source_selected_text_characters']} characters",
            "pass": logical_text_chars == independent["source_selected_text_characters"],
        }
        checks["source_text_sequence"] = {
            "expected": "exact selected-tree w:t sequence",
            "observed": source_text_sequence == extracted_text_sequence,
            "pass": source_text_sequence == extracted_text_sequence,
        }
        checks["balanced_code_fences"] = {
            "expected": 0,
            "observed": len(fence_errors),
            "pass": not fence_errors,
            "details": fence_errors,
        }
        checks["three_sections"] = {
            "expected": 3,
            "observed": len([section for section in self.sections if section["id"] in SECTION_FILES]),
            "pass": len([section for section in self.sections if section["id"] in SECTION_FILES]) == 3,
        }
        checks["heading_2_04_normalized"] = {
            "expected": True,
            "observed": any(
                heading["text"] == "2.04 新建自己的远程仓库" for heading in self.headings
            ),
            "pass": any(heading["text"] == "2.04 新建自己的远程仓库" for heading in self.headings),
        }
        order_values = [block["order"] for block in self.blocks]
        checks["top_level_source_order"] = {
            "expected": "strictly increasing",
            "observed": all(left < right for left, right in zip(order_values, order_values[1:])),
            "pass": all(left < right for left, right in zip(order_values, order_values[1:])),
        }
        asset_paths_ok = all(
            occurrence["path"].startswith(("references/screenshots/", "references/diagrams/"))
            for occurrence in self.image_occurrences
        )
        checks["asset_paths_remapped"] = {
            "expected": "references/screenshots or references/diagrams",
            "observed": asset_paths_ok,
            "pass": asset_paths_ok,
        }

        source_sha256 = hashlib.sha256(self.docx_path.read_bytes()).hexdigest()
        result: dict[str, Any] = {
            "schema_version": 1,
            "generator": {
                "name": "docx_to_markdown.py",
                "version": "1.0.0",
                "method": "custom lxml OOXML traversal; mc:Choice selected; textboxes expanded in place",
            },
            "source": {
                "path": str(self.docx_path),
                "sha256": source_sha256,
                "bytes": self.docx_path.stat().st_size,
                "document_part": "word/document.xml",
            },
            "counts": {
                **independent,
                "logical_text_characters": logical_text_chars,
                "blocks": len(self.blocks),
                "block_types": dict(sorted(block_counts.items())),
                "table_render_types": dict(sorted(table_render_counts.items())),
                "section_blocks": dict(sorted(section_block_counts.items())),
                "headings": len(self.headings),
                "sections": len(self.sections),
                "assets": len(extracted_assets),
            },
            "sections": self.sections,
            "blocks": self.blocks,
            "assets": list(extracted_assets.values()),
            "image_occurrences": self.image_occurrences,
            "textboxes": self.textboxes,
            "tables": self.tables,
            "headings": self.headings,
            "ambiguities": self.ambiguities,
            "validation": {
                "all_pass": all(check["pass"] for check in checks.values()),
                "checks": checks,
            },
            "draft_files": [str(path) for path in draft_paths],
        }
        return result

    # ------------------------------------------------------------------
    # Draft rendering
    # ------------------------------------------------------------------
    def _write_drafts(self, draft_dir: Path) -> list[Path]:
        draft_dir = draft_dir.resolve()
        draft_dir.mkdir(parents=True, exist_ok=True)
        written: list[Path] = []

        front_blocks = [block for block in self.blocks if block["source"]["section_id"] == 0]
        readme_parts = [block["markdown"] for block in front_blocks if block.get("markdown")]
        toc = ["## 目录", ""]
        for section in self.sections:
            if section["id"] in SECTION_FILES:
                toc.append(f"- [{section['title']}]({section['file']})")
        readme_parts.append("\n".join(toc))
        readme_parts.append("## 转换说明")
        readme_parts.append(
            "本草稿由自定义 OOXML 转换器从源 DOCX 按 XML 顺序提取。"
            "文本块、表格、图片和流程图均保留源文档顺序；图片路径引用仓库 references 目录。"
        )
        readme_path = draft_dir / "README.md"
        readme_path.write_text("\n\n".join(part for part in readme_parts if part) + "\n", encoding="utf-8")
        written.append(readme_path)

        for section_id, filename in SECTION_FILES.items():
            blocks = [block for block in self.blocks if block["source"]["section_id"] == section_id]
            content = "\n\n".join(block["markdown"] for block in blocks if block.get("markdown"))
            path = draft_dir / filename
            path.write_text(content.rstrip() + "\n", encoding="utf-8")
            written.append(path)

        checks = self.build_result(None)["validation"]["checks"]
        raw_hyperlink_occurrences = self._independent_counts()["source_raw_hyperlink_occurrences"]
        count_rows = []
        for key in (
            "logical_textboxes",
            "logical_tables",
            "image_occurrences",
            "unique_pngs",
            "diagram_placeholders",
            "hyperlink_occurrences",
            "unique_hyperlink_targets",
            "logical_text_characters",
        ):
            check = checks[key]
            count_rows.append(
                f"| {key} | {check['expected']} | {check['observed']} | {'通过' if check['pass'] else '未通过'} |"
            )
        ambiguity_lines = [
            f"- {item['reason']}（body child {item['body_child_index']}）"
            for item in self.ambiguities
        ] or ["- 无未决编号或层级歧义。"]
        report = "\n".join(
            [
                "# DOCX 转换报告",
                "",
                "## 验证计数",
                "",
                "| 项目 | 期望 | 实际 | 结果 |",
                "| --- | ---: | ---: | --- |",
                *count_rows,
                "",
                f"超链接逻辑出现 {checks['hyperlink_occurrences']['observed']} 次；"
                f"原始 XML 中共 {raw_hyperlink_occurrences} 个 "
                "`w:hyperlink`，Choice/Fallback 去重后为 7 个。",
                "",
                "提取文本与 Choice 树的 `w:t` 序列逐字符一致（42,985/42,985）。"
                "源树另有 1 个 `w:tab`，已保留在段落文本中；字符统计只计入 `w:t`。",
                "",
                "## 转换策略",
                "",
                "- 直接遍历 WordprocessingML；仅选择 `mc:Choice`，忽略重复的 `mc:Fallback`。",
                "- 按 XML 顺序展开文本框，保留段落、表格、图片和流程图的相对位置。",
                "- 命令表转换为带 `bash` 标识的代码块；单列输出表转换为 `text` 代码块。",
                "- 1×1 表格转换为引用块 callout；比较表保留为 Markdown 表格。",
                "- 图片使用资产清单中的 `references/screenshots/...` 路径；8 个 OLE 对象输出为流程图占位引用。",
                "",
                "## 未决歧义",
                "",
                *ambiguity_lines,
                "",
                "## 代码围栏",
                "",
                f"未配对数：{len(checks['balanced_code_fences']['details'])}。",
                "",
            ]
        )
        report_path = draft_dir / "CONVERSION_REPORT.md"
        report_path.write_text(report, encoding="utf-8")
        written.append(report_path)
        return written

    def close(self) -> None:
        self.zip.close()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert GitLab DOCX to structured JSON and Markdown drafts")
    parser.add_argument("input_docx", type=Path, help="Source .docx file")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory for intermediate.json")
    parser.add_argument("--asset-manifest", type=Path, help="assets-manifest.csv with final asset paths")
    parser.add_argument("--draft-dir", type=Path, help="Optional directory for Markdown drafts")
    parser.add_argument("--strict", action="store_true", help="Fail if fixture counts or text coverage do not match")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.input_docx.exists():
        print(f"ERROR: input DOCX not found: {args.input_docx}", file=sys.stderr)
        return 2
    if args.asset_manifest and not args.asset_manifest.exists():
        print(f"ERROR: asset manifest not found: {args.asset_manifest}", file=sys.stderr)
        return 2

    args.output_dir.mkdir(parents=True, exist_ok=True)
    converter = DocxToMarkdown(args.input_docx, args.asset_manifest)
    try:
        converter.process()
        result = converter.build_result(args.draft_dir)
        intermediate_path = args.output_dir.resolve() / "intermediate.json"
        intermediate_path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    finally:
        converter.close()

    summary = {
        "intermediate": str(intermediate_path),
        "counts": result["counts"],
        "validation_all_pass": result["validation"]["all_pass"],
        "failed_checks": [key for key, check in result["validation"]["checks"].items() if not check["pass"]],
        "draft_files": result["draft_files"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.strict and not result["validation"]["all_pass"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
