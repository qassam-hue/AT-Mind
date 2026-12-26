"""Parsers for engineering/code files -> structured text representation."""
from __future__ import annotations

import re
from pathlib import Path


def parse_logisim_circ(path: str | Path) -> dict:
    """Logisim .circ is XML. Extract components, labels, I/O."""
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    # Count common components
    components = re.findall(r'<comp\s+name="([^"]+)"', text)
    labels = re.findall(r'<comp\s+name="Label"[^>]*label="([^"]+)"', text)
    inputs = re.findall(r'name="Pin"[^>]*?/?>', text)
    return {
        "kind": "logisim_circ",
        "component_count": len(components),
        "components": sorted(set(components)),
        "labels": labels,
        "raw_length": len(text),
        "summary": f"Logisim circuit: {len(components)} components, labels: {', '.join(labels[:20])}",
    }


def parse_ltspice_asc(path: str | Path) -> dict:
    """LTspice .asc is text: components, values, directives."""
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    components = []
    directives = []
    has_gnd = False
    for line in lines:
        line = line.strip()
        if line.startswith("SYMBOL"):
            components.append(line)
        elif line.startswith("!") or line.startswith("."):
            directives.append(line)
        if "gnd" in line.lower() or line.startswith("SYMBOL gnd"):
            has_gnd = True
    return {
        "kind": "ltspice_asc",
        "component_lines": len(components),
        "directives": directives,
        "has_ground": has_gnd,
        "line_count": len(lines),
        "summary": f"LTspice netlist: {len(components)} symbols, {len(directives)} directives, ground={'yes' if has_gnd else 'NO'}",
    }


def parse_dxf(path: str | Path) -> dict:
    """DXF is text: layers, entities, dimensions."""
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    layers = set(re.findall(r"\nLAYER\n[^\n]*\n([^\n]+)", text))
    # Count entity types roughly
    entity_count = text.count("\n  0\n")
    dimensions = text.count("DIMENSION")
    texts = re.findall(r"\n  1\n([^\n]+)", text)
    return {
        "kind": "dxf",
        "layer_count": len(layers),
        "layers": sorted(layers)[:30],
        "entity_count": entity_count,
        "dimension_count": dimensions,
        "text_samples": texts[:20],
        "summary": f"DXF: {len(layers)} layers, ~{entity_count} entities, {dimensions} dimensions",
    }


def parse_code(path: str | Path) -> dict:
    """Basic code stats (not a full review)."""
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    comment_lines = sum(1 for l in lines if l.strip().startswith(("#", "//", "/*", "*")))
    funcs = re.findall(r"\b(def|function|void|int|float|double|public|private)\s+\w+\s*\(", text)
    return {
        "kind": "code",
        "language": Path(path).suffix.lstrip("."),
        "line_count": len(lines),
        "comment_lines": comment_lines,
        "comment_ratio": round(comment_lines / max(len(lines), 1), 2),
        "function_count": len(funcs),
        "summary": f"Code ({Path(path).suffix}): {len(lines)} lines, {comment_lines} comments, {len(funcs)} functions",
    }


def parse_attachment(path: str | Path) -> dict:
    p = Path(path)
    ext = p.suffix.lower()
    if ext == ".circ":
        return parse_logisim_circ(p)
    if ext == ".asc":
        return parse_ltspice_asc(p)
    if ext == ".dxf":
        return parse_dxf(p)
    if ext in {".py", ".cpp", ".cc", ".c", ".cs", ".java", ".js", ".ts"}:
        return parse_code(p)
    return {"kind": "unknown", "filename": p.name, "summary": f"Unsupported/unknown file: {p.name}"}
