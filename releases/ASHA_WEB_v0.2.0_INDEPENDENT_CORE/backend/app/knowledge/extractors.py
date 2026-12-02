from __future__ import annotations

import csv
import io
import json
import zipfile
from pathlib import Path

MAX_EXTRACTED_CHARS = 2_000_000
ALLOWED_EXTENSIONS = {".txt", ".md", ".csv", ".json", ".pdf", ".docx", ".xlsx"}


def _validate_office_archive(raw: bytes) -> None:
    """Reject oversized Office ZIP payloads before handing them to XML parsers."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            if len(entries) > 5000 or sum(x.file_size for x in entries) > 80 * 1024 * 1024:
                raise ValueError("ساختار فشرده سند بیش از محدوده ایمن است")
            if any(x.file_size > 30 * 1024 * 1024 for x in entries):
                raise ValueError("یکی از اجزای سند بیش از حد بزرگ است")
    except zipfile.BadZipFile as exc:
        raise ValueError("ساختار فایل Office معتبر نیست") from exc


def extract_text(filename: str, raw: bytes) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError("قالب فایل پشتیبانی نمی‌شود. مجاز: TXT, MD, CSV, JSON, PDF, DOCX, XLSX")
    if ext in {".txt", ".md"}:
        text = raw.decode("utf-8-sig", "replace")
    elif ext == ".csv":
        decoded = raw.decode("utf-8-sig", "replace")
        blocks: list[str] = []
        cell_count = 0
        char_count = 0
        for row_number, row in enumerate(csv.reader(io.StringIO(decoded)), start=1):
            cell_count += len(row)
            if row_number > 200_000 or cell_count > 500_000:
                raise ValueError("فایل CSV از سقف ۲۰۰ هزار سطر یا ۵۰۰ هزار سلول عبور کرده است")
            line = " | ".join(row)
            remaining = MAX_EXTRACTED_CHARS - char_count
            if remaining <= 0:
                break
            line = line[:remaining]
            blocks.append(line)
            char_count += len(line) + 1
        text = "\n".join(blocks)
    elif ext == ".json":
        parsed = json.loads(raw.decode("utf-8-sig"))
        text = json.dumps(parsed, ensure_ascii=False, indent=2)
    elif ext == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError("برای خواندن PDF بسته pypdf را نصب کنید") from exc
        reader = PdfReader(io.BytesIO(raw))
        if len(reader.pages) > 500:
            raise ValueError("فایل PDF بیش از ۵۰۰ صفحه دارد؛ آن را به چند بخش تقسیم کنید")
        text = "\n\n".join(page.extract_text() or "" for page in reader.pages)
    elif ext == ".docx":
        _validate_office_archive(raw)
        try:
            from docx import Document
        except ImportError as exc:
            raise ValueError("برای خواندن DOCX بسته python-docx را نصب کنید") from exc
        doc = Document(io.BytesIO(raw))
        blocks = [p.text for p in doc.paragraphs if p.text]
        for table in doc.tables:
            for row in table.rows:
                blocks.append(" | ".join(cell.text for cell in row.cells))
        text = "\n".join(blocks)
    elif ext == ".xlsx":
        _validate_office_archive(raw)
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise ValueError("برای خواندن XLSX بسته openpyxl را نصب کنید") from exc
        book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        blocks = []
        cell_count = 0
        char_count = 0
        try:
            for sheet in book.worksheets:
                header = f"[Sheet: {sheet.title}]"
                blocks.append(header)
                char_count += len(header) + 1
                for row in sheet.iter_rows(values_only=True):
                    cell_count += len(row)
                    if cell_count > 300_000:
                        raise ValueError("فایل Excel از سقف ۳۰۰ هزار سلول عبور کرده است")
                    values = [str(v) if v is not None else "" for v in row]
                    if any(values):
                        line = " | ".join(values)
                        remaining = MAX_EXTRACTED_CHARS - char_count
                        if remaining <= 0:
                            break
                        line = line[:remaining]
                        blocks.append(line)
                        char_count += len(line) + 1
                if char_count >= MAX_EXTRACTED_CHARS:
                    break
        finally:
            book.close()
        text = "\n".join(blocks)
    else:
        text = ""
    text = text.replace("\x00", "").strip()
    if not text:
        raise ValueError("از فایل متن قابل جست‌وجویی استخراج نشد")
    if len(text) > MAX_EXTRACTED_CHARS:
        text = text[:MAX_EXTRACTED_CHARS]
    return text
