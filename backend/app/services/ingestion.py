"""PDF ingestion: extract text + render pages to images."""
from __future__ import annotations

import hashlib
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf as fitz  # PyMuPDF


def _clean_text(text: str) -> str:
    """Normalize Arabic presentation forms (ﻟﻘﻄﺔ → لقطة) for readable evidence."""
    return unicodedata.normalize("NFKC", text)


@dataclass
class PageEvidence:
    page: int
    text: str
    image_path: str
    width: int
    height: int


@dataclass
class EvidencePack:
    submission_id: str
    pages: list[PageEvidence] = field(default_factory=list)
    attachments: list[dict] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


def file_hash(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def ingest_pdf(pdf_path: str | Path, out_dir: str | Path, dpi: int = 200) -> EvidencePack:
    """Extract text and render pages to images."""
    pdf_path = Path(pdf_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pages_dir = out_dir / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(str(pdf_path))
    pack = EvidencePack(submission_id=pdf_path.stem)
    total_text = 0
    scanned_pages = 0

    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)

    for i, page in enumerate(doc):
        text = _clean_text(page.get_text("text") or "")
        total_text += len(text.strip())
        if len(text.strip()) < 50:
            scanned_pages += 1

        pix = page.get_pixmap(matrix=mat)
        img_path = pages_dir / f"p{i + 1}.png"
        pix.save(str(img_path))

        pack.pages.append(
            PageEvidence(
                page=i + 1,
                text=text.strip(),
                image_path=str(img_path),
                width=pix.width,
                height=pix.height,
            )
        )

    pack.metadata = {
        "page_count": len(doc),
        "scanned": scanned_pages > (len(doc) / 2),
        "scanned_pages": scanned_pages,
        "total_text_chars": total_text,
        "file_hash": file_hash(pdf_path),
    }
    doc.close()
    return pack


def pack_to_dict(pack: EvidencePack) -> dict:
    return {
        "submission_id": pack.submission_id,
        "pages": [
            {
                "page": p.page,
                "text": p.text,
                "image_path": p.image_path,
                "width": p.width,
                "height": p.height,
            }
            for p in pack.pages
        ],
        "attachments": pack.attachments,
        "metadata": pack.metadata,
    }
