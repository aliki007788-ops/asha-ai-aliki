# -*- coding: utf-8 -*-
"""Lightweight document tools for ASHA Legacy Lite.

DOCX/XLSX support uses only Python's standard library. PDF text extraction is
optional and requires pypdf to be installed separately. No OCR is performed.
"""
from __future__ import print_function

import json
import math
import os
import posixpath
import re
import shutil
import zipfile
import xml.etree.ElementTree as ET

MAX_IMPORT_BYTES = 12 * 1024 * 1024
MAX_ARCHIVE_UNCOMPRESSED = 32 * 1024 * 1024
MAX_XML_BYTES = 12 * 1024 * 1024
MAX_SHEET_CELLS = 50000
MAX_PDF_PAGES = 80

TEXT_EXTENSIONS = (".txt", ".md", ".csv", ".json", ".log")
DOCUMENT_EXTENSIONS = TEXT_EXTENSIONS + (".docx", ".xlsx", ".pdf")

_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_X_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
_CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"


def _check_zip_size(archive):
    total = 0
    for info in archive.infolist():
        if info.file_size < 0:
            raise ValueError("اندازه عضو فشرده‌سازی نامعتبر است.")
        total += info.file_size
        if total > MAX_ARCHIVE_UNCOMPRESSED:
            raise ValueError("حجم بازشده سند از سقف ۳۲ مگابایت بیشتر است.")


def _read_zip_member(archive, name, limit=MAX_XML_BYTES):
    try:
        info = archive.getinfo(name)
    except KeyError:
        raise ValueError("ساختار سند ناقص است: {}".format(name))
    if info.file_size > limit:
        raise ValueError("بخش سند بیش از اندازه مجاز است.")
    data = archive.read(name)
    if len(data) > limit:
        raise ValueError("بخش سند بیش از اندازه مجاز است.")
    return data


def _safe_xml(data):
    upper = data.upper()
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
        raise ValueError("DTD و تعریف entity در XML سند پذیرفته نیست.")
    return ET.fromstring(data)


def _validate_xml_text(value):
    value = str(value)
    for char in value:
        code = ord(char)
        if (code < 32 and char not in ("\t", "\n", "\r")) or 0xD800 <= code <= 0xDFFF:
            raise ValueError("متن شامل نویسه‌ای است که در XML سند مجاز نیست.")
    return value


def _safe_workspace_name(name):
    name = (name or "").strip().strip('"').replace("\\", "/")
    if not name or name.startswith("/") or "\x00" in name or ":" in name:
        raise ValueError("نام فایل نامعتبر است.")
    parts = name.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError("مسیر فایل مجاز نیست.")
    if any(part.endswith((".", " ")) for part in parts):
        raise ValueError("نام فایل با نقطه یا فاصله پایانی مجاز نیست.")
    return name


def workspace_file_path(workspace, name, allowed_extensions=DOCUMENT_EXTENSIONS):
    safe_name = _safe_workspace_name(name)
    ext = os.path.splitext(safe_name)[1].lower()
    if ext not in allowed_extensions:
        raise ValueError("نوع فایل پشتیبانی نمی‌شود.")
    root = os.path.realpath(workspace)
    target = os.path.realpath(os.path.join(root, *safe_name.split("/")))
    try:
        common = os.path.commonpath([root, target])
    except (AttributeError, ValueError):
        raise ValueError("مسیر فایل قابل بررسی نیست.")
    if os.path.normcase(common) != os.path.normcase(root) or target == root:
        raise ValueError("دسترسی خارج از فضای کاری مجاز نیست.")
    return target


def import_user_file(source_path, workspace, max_bytes=MAX_IMPORT_BYTES):
    """Copy an explicitly selected user file into workspace after validation."""
    if not source_path:
        raise ValueError("فایلی انتخاب نشده است.")
    source = os.path.abspath(source_path)
    if not os.path.isfile(source) or os.path.islink(source):
        raise ValueError("مسیر انتخاب‌شده یک فایل معمولی نیست.")
    ext = os.path.splitext(source)[1].lower()
    if ext not in DOCUMENT_EXTENSIONS:
        raise ValueError("فقط TXT، MD، CSV، JSON، LOG، DOCX، XLSX و PDF پذیرفته می‌شود.")
    size = os.path.getsize(source)
    if size <= 0 or size > max_bytes:
        raise ValueError("اندازه فایل باید بین ۱ بایت تا ۱۲ مگابایت باشد.")
    name = os.path.basename(source)
    target = workspace_file_path(workspace, name)
    if os.path.exists(target):
        raise ValueError("فایلی با این نام در فضای کاری وجود دارد؛ ابتدا نام آن را تغییر دهید.")
    parent = os.path.dirname(target)
    if not os.path.isdir(parent):
        os.makedirs(parent)
    shutil.copyfile(source, target)
    if os.path.getsize(target) != size:
        try:
            os.remove(target)
        except OSError:
            pass
        raise IOError("تطبیق اندازه فایل پس از کپی ناموفق بود.")
    return name


def read_docx(path, max_chars=500000):
    if os.path.getsize(path) > MAX_IMPORT_BYTES:
        raise ValueError("فایل DOCX بیش از ۱۲ مگابایت است.")
    try:
        with zipfile.ZipFile(path, "r") as archive:
            _check_zip_size(archive)
            raw = _read_zip_member(archive, "word/document.xml")
    except zipfile.BadZipFile:
        raise ValueError("فایل DOCX معتبر نیست.")
    try:
        root = _safe_xml(raw)
    except ET.ParseError:
        raise ValueError("ساختار XML فایل DOCX خراب است.")
    paragraphs = []
    for paragraph in root.findall(".//{%s}p" % _W_NS):
        chunks = []
        for node in paragraph.iter():
            if node.tag == "{%s}t" % _W_NS and node.text:
                chunks.append(node.text)
            elif node.tag == "{%s}tab" % _W_NS:
                chunks.append("\t")
            elif node.tag == "{%s}br" % _W_NS:
                chunks.append("\n")
        value = "".join(chunks).strip()
        if value:
            paragraphs.append(value)
        if sum(len(x) for x in paragraphs) > max_chars:
            raise ValueError("متن استخراج‌شده از سقف مجاز بیشتر است.")
    return "\n".join(paragraphs)


def write_docx(path, text, title="گزارش آشا"):
    """Create a minimal, standards-based DOCX using only zipfile + XML."""
    text = _validate_xml_text((text or "").replace("\r\n", "\n").replace("\r", "\n"))
    if len(text) > 500000:
        raise ValueError("متن خروجی بیش از حد طولانی است.")
    paragraphs = []
    for line in text.split("\n"):
        p = ET.Element("{%s}p" % _W_NS)
        r = ET.SubElement(p, "{%s}r" % _W_NS)
        t = ET.SubElement(r, "{%s}t" % _W_NS)
        if line.startswith(" ") or line.endswith(" "):
            t.set("{%s}space" % "http://www.w3.org/XML/1998/namespace", "preserve")
        t.text = line
        paragraphs.append(p)
    body = ET.Element("{%s}body" % _W_NS)
    for p in paragraphs:
        body.append(p)
    sect = ET.SubElement(body, "{%s}sectPr" % _W_NS)
    ET.SubElement(sect, "{%s}pgSz" % _W_NS, {"{%s}w" % _W_NS: "11906", "{%s}h" % _W_NS: "16838"})
    ET.SubElement(sect, "{%s}pgMar" % _W_NS, {
        "{%s}top" % _W_NS: "1440", "{%s}right" % _W_NS: "1440",
        "{%s}bottom" % _W_NS: "1440", "{%s}left" % _W_NS: "1440"})
    document = ET.Element("{%s}document" % _W_NS)
    document.append(body)
    document_xml = ET.tostring(document, encoding="utf-8", xml_declaration=True)

    content_types = ET.Element("{%s}Types" % _CT_NS)
    ET.SubElement(content_types, "{%s}Default" % _CT_NS, {"Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml"})
    ET.SubElement(content_types, "{%s}Default" % _CT_NS, {"Extension": "xml", "ContentType": "application/xml"})
    ET.SubElement(content_types, "{%s}Override" % _CT_NS, {"PartName": "/word/document.xml", "ContentType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"})
    content_types_xml = ET.tostring(content_types, encoding="utf-8", xml_declaration=True)

    rels = ET.Element("{%s}Relationships" % _PKG_REL_NS)
    ET.SubElement(rels, "{%s}Relationship" % _PKG_REL_NS, {
        "Id": "rId1", "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument",
        "Target": "word/document.xml"})
    rels_xml = ET.tostring(rels, encoding="utf-8", xml_declaration=True)

    parent = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(parent):
        os.makedirs(parent)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types_xml)
        archive.writestr("_rels/.rels", rels_xml)
        archive.writestr("word/document.xml", document_xml)
    return path


def _column_number(cell_ref):
    match = re.match(r"^([A-Z]+)", (cell_ref or "").upper())
    if not match:
        return 0
    value = 0
    for char in match.group(1):
        value = value * 26 + (ord(char) - 64)
    return value - 1


def read_xlsx(path, sheet_index=0, max_cells=MAX_SHEET_CELLS):
    if os.path.getsize(path) > MAX_IMPORT_BYTES:
        raise ValueError("فایل XLSX بیش از ۱۲ مگابایت است.")
    try:
        archive = zipfile.ZipFile(path, "r")
    except zipfile.BadZipFile:
        raise ValueError("فایل XLSX معتبر نیست.")
    with archive:
        _check_zip_size(archive)
        wb_raw = _read_zip_member(archive, "xl/workbook.xml", 1024 * 1024)
        rel_raw = _read_zip_member(archive, "xl/_rels/workbook.xml.rels", 1024 * 1024)
        workbook = _safe_xml(wb_raw)
        relationships = _safe_xml(rel_raw)
        sheets = workbook.findall(".//{%s}sheet" % _X_NS)
        if sheet_index < 0 or sheet_index >= len(sheets):
            raise ValueError("شماره برگه وجود ندارد.")
        relation_id = sheets[sheet_index].attrib.get("{%s}id" % _R_NS)
        targets = {}
        for rel in relationships.findall("{%s}Relationship" % _PKG_REL_NS):
            targets[rel.attrib.get("Id")] = rel.attrib.get("Target")
        target = targets.get(relation_id)
        if not target:
            raise ValueError("پیوند برگه در XLSX پیدا نشد.")
        if target.startswith("/"):
            sheet_path = target.lstrip("/")
        else:
            sheet_path = posixpath.normpath(posixpath.join("xl", target))
        if not sheet_path.startswith("xl/worksheets/") or ".." in sheet_path.split("/"):
            raise ValueError("مسیر برگه XLSX نامعتبر است.")
        shared = []
        if "xl/sharedStrings.xml" in archive.namelist():
            shared_root = _safe_xml(_read_zip_member(archive, "xl/sharedStrings.xml", 8 * 1024 * 1024))
            for item in shared_root.findall("{%s}si" % _X_NS):
                shared.append("".join((node.text or "") for node in item.iter("{%s}t" % _X_NS)))
        sheet = _safe_xml(_read_zip_member(archive, sheet_path))
        result = []
        cell_count = 0
        for row_node in sheet.findall(".//{%s}sheetData/{%s}row" % (_X_NS, _X_NS)):
            row_map = {}
            for cell in row_node.findall("{%s}c" % _X_NS):
                cell_count += 1
                if cell_count > max_cells:
                    raise ValueError("تعداد خانه‌ها از سقف ۵۰ هزار بیشتر است.")
                ref = cell.attrib.get("r", "")
                col = _column_number(ref)
                if col < 0 or col > 500:
                    raise ValueError("شماره ستون غیرمجاز است.")
                cell_type = cell.attrib.get("t", "n")
                value_node = cell.find("{%s}v" % _X_NS)
                value = value_node.text if value_node is not None and value_node.text is not None else ""
                if cell_type == "s" and value:
                    try:
                        value = shared[int(value)]
                    except (ValueError, IndexError):
                        raise ValueError("ارجاع shared string نامعتبر است.")
                elif cell_type == "inlineStr":
                    inline = cell.find("{%s}is" % _X_NS)
                    value = "".join((x.text or "") for x in inline.iter("{%s}t" % _X_NS)) if inline is not None else ""
                elif cell_type == "b":
                    value = "TRUE" if value == "1" else "FALSE"
                row_map[col] = value
            if row_map:
                width = max(row_map) + 1
                result.append([row_map.get(i, "") for i in range(width)])
        return {"sheet": sheets[sheet_index].attrib.get("name", "Sheet1"), "rows": result, "cells": cell_count}


def write_xlsx(path, rows, sheet_name="Data"):
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError("داده باید فهرست حداکثر ۱۰ هزار ردیف باشد.")
    if not re.match(r"^[^\[\]:*?/\\]{1,31}$", sheet_name or ""):
        raise ValueError("نام برگه XLSX نامعتبر است.")
    normalized = []
    cell_count = 0
    for row in rows:
        if not isinstance(row, (list, tuple)):
            raise ValueError("هر ردیف باید یک آرایه باشد.")
        out_row = []
        for value in row:
            cell_count += 1
            if cell_count > MAX_SHEET_CELLS:
                raise ValueError("تعداد خانه‌ها از سقف ۵۰ هزار بیشتر است.")
            if value is None:
                value = ""
            if isinstance(value, (dict, list, tuple)):
                value = json.dumps(value, ensure_ascii=False)
            if isinstance(value, str):
                value = _validate_xml_text(value)
                if len(value) > 32000:
                    raise ValueError("متن یک خانه بیش از حد طولانی است.")
            out_row.append(value)
        normalized.append(out_row)

    def col_name(number):
        result = ""
        number += 1
        while number:
            number, rem = divmod(number - 1, 26)
            result = chr(65 + rem) + result
        return result

    sheet_data = ET.Element("{%s}worksheet" % _X_NS)
    data_node = ET.SubElement(sheet_data, "{%s}sheetData" % _X_NS)
    for r_index, row in enumerate(normalized, 1):
        row_node = ET.SubElement(data_node, "{%s}row" % _X_NS, {"r": str(r_index)})
        for c_index, value in enumerate(row):
            if isinstance(value, bool):
                cell = ET.SubElement(row_node, "{%s}c" % _X_NS, {"r": "{}{}".format(col_name(c_index), r_index), "t": "b"})
                ET.SubElement(cell, "{%s}v" % _X_NS).text = "1" if value else "0"
            elif isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value)):
                cell = ET.SubElement(row_node, "{%s}c" % _X_NS, {"r": "{}{}".format(col_name(c_index), r_index)})
                ET.SubElement(cell, "{%s}v" % _X_NS).text = str(value)
            else:
                cell = ET.SubElement(row_node, "{%s}c" % _X_NS, {"r": "{}{}".format(col_name(c_index), r_index), "t": "inlineStr"})
                inline = ET.SubElement(cell, "{%s}is" % _X_NS)
                text_node = ET.SubElement(inline, "{%s}t" % _X_NS)
                text_value = str(value)
                if text_value.startswith(" ") or text_value.endswith(" "):
                    text_node.set("{%s}space" % "http://www.w3.org/XML/1998/namespace", "preserve")
                text_node.text = text_value
    sheet_xml = ET.tostring(sheet_data, encoding="utf-8", xml_declaration=True)

    workbook = ET.Element("{%s}workbook" % _X_NS)
    sheets_node = ET.SubElement(workbook, "{%s}sheets" % _X_NS)
    ET.SubElement(sheets_node, "{%s}sheet" % _X_NS, {
        "name": sheet_name, "sheetId": "1", "{%s}id" % _R_NS: "rId1"})
    workbook_xml = ET.tostring(workbook, encoding="utf-8", xml_declaration=True)

    workbook_rels = ET.Element("{%s}Relationships" % _PKG_REL_NS)
    ET.SubElement(workbook_rels, "{%s}Relationship" % _PKG_REL_NS, {
        "Id": "rId1", "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet",
        "Target": "worksheets/sheet1.xml"})
    workbook_rels_xml = ET.tostring(workbook_rels, encoding="utf-8", xml_declaration=True)

    root_rels = ET.Element("{%s}Relationships" % _PKG_REL_NS)
    ET.SubElement(root_rels, "{%s}Relationship" % _PKG_REL_NS, {
        "Id": "rId1", "Type": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument",
        "Target": "xl/workbook.xml"})
    root_rels_xml = ET.tostring(root_rels, encoding="utf-8", xml_declaration=True)

    content_types = ET.Element("{%s}Types" % _CT_NS)
    ET.SubElement(content_types, "{%s}Default" % _CT_NS, {"Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml"})
    ET.SubElement(content_types, "{%s}Default" % _CT_NS, {"Extension": "xml", "ContentType": "application/xml"})
    ET.SubElement(content_types, "{%s}Override" % _CT_NS, {"PartName": "/xl/workbook.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"})
    ET.SubElement(content_types, "{%s}Override" % _CT_NS, {"PartName": "/xl/worksheets/sheet1.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"})
    content_types_xml = ET.tostring(content_types, encoding="utf-8", xml_declaration=True)

    parent = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(parent):
        os.makedirs(parent)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types_xml)
        archive.writestr("_rels/.rels", root_rels_xml)
        archive.writestr("xl/workbook.xml", workbook_xml)
        archive.writestr("xl/_rels/workbook.xml.rels", workbook_rels_xml)
        archive.writestr("xl/worksheets/sheet1.xml", sheet_xml)
    return path


def read_pdf(path, max_pages=MAX_PDF_PAGES):
    if os.path.getsize(path) > MAX_IMPORT_BYTES:
        raise ValueError("فایل PDF بیش از ۱۲ مگابایت است.")
    try:
        from pypdf import PdfReader
    except ImportError:
        raise RuntimeError("برای خواندن PDF باید افزونه اختیاری pypdf نصب شود؛ این نسخه OCR ندارد.")
    reader = PdfReader(path, strict=False)
    if getattr(reader, "is_encrypted", False):
        try:
            unlocked = reader.decrypt("")
        except Exception:
            unlocked = 0
        if not unlocked:
            raise ValueError("PDF رمزگذاری شده است و رمز آن ارائه نشده است.")
    if len(reader.pages) > max_pages:
        raise ValueError("تعداد صفحات PDF از سقف ۸۰ صفحه بیشتر است.")
    pages = []
    for index, page in enumerate(reader.pages):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        pages.append({"page": index + 1, "text": text[:20000]})
    return pages


def read_document(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in TEXT_EXTENSIONS:
        if os.path.getsize(path) > MAX_IMPORT_BYTES:
            raise ValueError("فایل بیش از ۱۲ مگابایت است.")
        with open(path, "r", encoding="utf-8-sig") as handle:
            return {"type": ext[1:], "text": handle.read()}
    if ext == ".docx":
        return {"type": "docx", "text": read_docx(path)}
    if ext == ".xlsx":
        result = read_xlsx(path)
        return {"type": "xlsx", "sheet": result["sheet"], "rows": result["rows"], "cells": result["cells"]}
    if ext == ".pdf":
        pages = read_pdf(path)
        return {"type": "pdf", "pages": pages}
    raise ValueError("نوع سند پشتیبانی نمی‌شود.")


def document_to_text(document):
    if document.get("type") == "pdf":
        return "\n\n".join("[صفحه {}]\n{}".format(x["page"], x["text"]) for x in document.get("pages", []))
    if document.get("type") == "xlsx":
        rows = document.get("rows", [])
        return "\n".join(" | ".join(str(v) for v in row) for row in rows)
    return document.get("text", "")
