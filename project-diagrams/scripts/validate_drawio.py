#!/usr/bin/env python3
"""Validate uncompressed or compressed draw.io files with the standard library."""

from __future__ import annotations

import argparse
import base64
import sys
import urllib.parse
import zlib
from pathlib import Path
from xml.etree import ElementTree as ET


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def graph_model(diagram: ET.Element) -> ET.Element:
    for child in diagram:
        if local_name(child.tag) == "mxGraphModel":
            return child

    payload = (diagram.text or "").strip()
    if not payload:
        raise ValueError("diagram has no mxGraphModel or compressed payload")
    try:
        raw = base64.b64decode(payload)
        xml = urllib.parse.unquote(zlib.decompress(raw, -15).decode("utf-8"))
        model = ET.fromstring(xml)
    except (ValueError, zlib.error, UnicodeDecodeError, ET.ParseError) as exc:
        raise ValueError(f"cannot decode compressed diagram: {exc}") from exc
    if local_name(model.tag) != "mxGraphModel":
        raise ValueError("decoded payload is not mxGraphModel")
    return model


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        document = ET.parse(path)
    except (ET.ParseError, OSError) as exc:
        return [f"XML parse failed: {exc}"]

    root = document.getroot()
    if local_name(root.tag) != "mxfile":
        return ["root element must be mxfile"]

    diagrams = [node for node in root if local_name(node.tag) == "diagram"]
    if not diagrams:
        return ["no diagram element found"]

    for index, diagram in enumerate(diagrams, start=1):
        label = diagram.get("name") or diagram.get("id") or str(index)
        try:
            model = graph_model(diagram)
        except ValueError as exc:
            errors.append(f"diagram {label}: {exc}")
            continue

        graph_roots = [node for node in model if local_name(node.tag) == "root"]
        if len(graph_roots) != 1:
            errors.append(f"diagram {label}: expected exactly one graph root")
            continue

        cells = [node for node in graph_roots[0] if local_name(node.tag) == "mxCell"]
        ids = [cell.get("id") for cell in cells]
        if any(not cell_id for cell_id in ids):
            errors.append(f"diagram {label}: mxCell without id")
        seen: set[str] = set()
        duplicates: set[str] = set()
        for cell_id in ids:
            if not cell_id:
                continue
            if cell_id in seen:
                duplicates.add(cell_id)
            seen.add(cell_id)
        if duplicates:
            errors.append(f"diagram {label}: duplicate ids {sorted(duplicates)}")
        if "0" not in seen or "1" not in seen:
            errors.append(f"diagram {label}: base cells 0 and 1 are required")

        for cell in cells:
            cell_id = cell.get("id", "?")
            if cell.get("vertex") == "1":
                if not any(local_name(child.tag) == "mxGeometry" for child in cell):
                    errors.append(f"diagram {label}: vertex {cell_id} has no mxGeometry")
            if cell.get("edge") == "1":
                source, target = cell.get("source"), cell.get("target")
                if source and source not in seen:
                    errors.append(f"diagram {label}: edge {cell_id} source {source} is missing")
                if target and target not in seen:
                    errors.append(f"diagram {label}: edge {cell_id} target {target} is missing")
                if not any(local_name(child.tag) == "mxGeometry" for child in cell):
                    errors.append(f"diagram {label}: edge {cell_id} has no mxGeometry")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate draw.io XML structure")
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()

    failed = False
    for path in args.files:
        errors = validate(path)
        if errors:
            failed = True
            print(f"FAIL {path}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
