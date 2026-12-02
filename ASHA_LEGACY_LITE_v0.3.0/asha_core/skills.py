# -*- coding: utf-8 -*-
"""Safe built-in skills for ASHA. No shell, eval, or arbitrary plugin execution."""
from __future__ import print_function

import ast
import csv
import io
import json
import math
import operator
import os
import re
import statistics

_ALLOWED_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow
}
_ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
MAX_FILE_BYTES = 256 * 1024


def safe_calculate(expression):
    expression = (expression or "").strip()
    if not expression or len(expression) > 160:
        raise ValueError("عبارت خالی یا بیش از حد طولانی است.")
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError):
        raise ValueError("ساختار محاسبه معتبر نیست.")

    def checked(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("فقط عدد مجاز است.")
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("عدد نامتناهی یا نامعتبر مجاز نیست.")
        if abs(value) > 10 ** 15:
            raise ValueError("عدد بیش از محدوده مجاز است.")
        return value

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if hasattr(ast, "Constant") and isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                return checked(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("توان بزرگ مجاز نیست.")
            try:
                result = _ALLOWED_BINOPS[type(node.op)](left, right)
            except (ArithmeticError, OverflowError) as exc:
                raise ValueError("محاسبه قابل انجام نیست: {}".format(exc))
            return checked(result)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
            return checked(_ALLOWED_UNARY[type(node.op)](visit(node.operand)))
        raise ValueError("عبارت شامل عملگر یا ساختار غیرمجاز است.")

    return visit(tree)


def safe_workspace_path(workspace, name):
    name = (name or "").strip().strip('"')
    if not name or os.path.isabs(name):
        raise ValueError("مسیر مطلق یا خالی مجاز نیست.")
    if "\x00" in name or ":" in name:
        raise ValueError("نام فایل نامعتبر است.")
    portable_parts = name.replace("\\", "/").split("/")
    if any(part in ("..", "") for part in portable_parts):
        raise ValueError("مسیر دارای مؤلفه غیرمجاز است.")
    name = os.path.join(*portable_parts)
    root = os.path.realpath(workspace)
    target = os.path.realpath(os.path.join(root, name))
    try:
        common = os.path.commonpath([root, target])
    except (AttributeError, ValueError):
        raise ValueError("مسیر قابل اعتبارسنجی نیست.")
    if os.path.normcase(common) != os.path.normcase(root) or target == root:
        raise ValueError("دسترسی خارج از workspace مجاز نیست.")
    ext = os.path.splitext(target)[1].lower()
    if ext not in (".txt", ".md", ".csv", ".log", ".json"):
        raise ValueError("پسوند فایل پشتیبانی نمی‌شود.")
    return target


def read_text_file(workspace, name):
    path = safe_workspace_path(workspace, name)
    if not os.path.isfile(path):
        raise ValueError("فایل پیدا نشد.")
    size = os.path.getsize(path)
    if size > MAX_FILE_BYTES:
        raise ValueError("حداکثر اندازه فایل ۲۵۶ کیلوبایت است.")
    with open(path, "r", encoding="utf-8-sig") as handle:
        return handle.read()


def write_text_file(workspace, name, content):
    path = safe_workspace_path(workspace, name)
    if len(content.encode("utf-8")) > MAX_FILE_BYTES:
        raise ValueError("خروجی بیش از ۲۵۶ کیلوبایت است.")
    parent = os.path.dirname(path)
    if not os.path.isdir(parent):
        os.makedirs(parent)
    if os.path.exists(path) and os.path.islink(path):
        raise ValueError("نوشتن روی symbolic link مجاز نیست.")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(content)
    return path


def word_count(text):
    words = re.findall(r"\S+", text or "")
    chars = len(text or "")
    return {"words": len(words), "characters": chars, "lines": len((text or "").splitlines())}


def extractive_summary(text, max_sentences=5):
    """Simple extractive summary; not model-generated semantic summarization."""
    text = (text or "").strip()
    if not text:
        return "متنی برای خلاصه‌سازی وجود ندارد."
    sentences = re.split(r"(?<=[.!?؟])\s+|\n+", text)
    sentences = [s.strip() for s in sentences if s.strip()]
    if len(sentences) <= max_sentences:
        return "\n".join(sentences)
    # Deterministic spread avoids pretending to understand semantics.
    indexes = []
    for i in range(max_sentences):
        idx = int(round(i * (len(sentences) - 1) / max(1, max_sentences - 1)))
        if idx not in indexes:
            indexes.append(idx)
    return "\n".join(sentences[i] for i in indexes)


def analyze_csv_text(text, max_rows=5000):
    reader = csv.reader(io.StringIO(text))
    rows = []
    for idx, row in enumerate(reader):
        if idx >= max_rows:
            raise ValueError("تعداد ردیف‌ها از سقف مجاز بیشتر است.")
        rows.append(row)
    if not rows:
        return {"rows": 0, "columns": 0, "headers": [], "numeric_columns": []}
    headers = rows[0]
    numeric = []
    for col_index, name in enumerate(headers):
        vals = []
        for row in rows[1:]:
            if col_index < len(row):
                try:
                    vals.append(float(row[col_index].replace(",", "")))
                except (ValueError, AttributeError):
                    pass
        if vals and len(vals) >= max(1, int((len(rows) - 1) * 0.7)):
            numeric.append({
                "column": name or "column_{}".format(col_index + 1),
                "count": len(vals),
                "sum": round(sum(vals), 6),
                "mean": round(statistics.mean(vals), 6),
                "min": min(vals),
                "max": max(vals)
            })
    return {"rows": max(0, len(rows) - 1), "columns": len(headers), "headers": headers, "numeric_columns": numeric}


def validate_json_text(text):
    try:
        value = json.loads(text)
    except ValueError as exc:
        raise ValueError("JSON نامعتبر: {}".format(exc))
    return {"valid": True, "top_level_type": type(value).__name__}


def builtin_skill_descriptors():
    return [
        ("calculator", "ماشین‌حساب امن", "محاسبات عددی با AST محدود و بدون اجرای کد"),
        ("memory", "حافظه محلی", "ذخیره و بازیابی با رضایت صریح کاربر"),
        ("workspace", "مدیریت فایل", "خواندن و نوشتن فایل‌های متنی در فضای کاری"),
        ("text_tools", "ابزارهای متن", "شمارش واژه و خلاصه‌سازی استخراجی"),
        ("csv_analysis", "تحلیل CSV", "آمار توصیفی ستون‌های عددی"),
        ("json_tools", "ابزار JSON", "اعتبارسنجی فایل‌های JSON"),
        ("document_tools", "پردازش اسناد", "خواندن Word و Excel؛ PDF متنی با افزونه اختیاری؛ ساخت DOCX و XLSX")
    ]
