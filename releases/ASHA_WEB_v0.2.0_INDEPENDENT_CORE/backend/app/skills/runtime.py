from __future__ import annotations

import ast
import json
import operator
from typing import Any


_ALLOWED_BINOPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow}
_ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _calc(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _calc(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
        right = _calc(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 8:
            raise ValueError("توان بیش از حد مجاز است")
        value = _ALLOWED_BINOPS[type(node.op)](_calc(node.left), right)
        if not isinstance(value, (int, float)) or abs(value) > 10**15:
            raise ValueError("خروجی بیش از محدوده مجاز است")
        return value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
        return _ALLOWED_UNARY[type(node.op)](_calc(node.operand))
    raise ValueError("عبارت شامل عملگر یا ساختار غیرمجاز است")


def calculator(expression: str) -> dict[str, Any]:
    try:
        tree = ast.parse(expression, mode="eval")
        result = _calc(tree)
    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError(f"محاسبه انجام نشد: {exc}") from exc
    return {"expression": expression, "result": result}


def text_stats(text: str) -> dict[str, Any]:
    words = [x for x in text.split() if x]
    lines = text.splitlines()
    return {"characters": len(text), "characters_without_spaces": len("".join(text.split())), "words": len(words), "lines": len(lines) if lines else (1 if text else 0)}


def json_validate(text: str) -> dict[str, Any]:
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        return {"valid": False, "error": exc.msg, "line": exc.lineno, "column": exc.colno}
    return {"valid": True, "type": type(parsed).__name__, "normalized": json.dumps(parsed, ensure_ascii=False, indent=2)}


SKILLS = {
    "calculator": {"name": "ماشین‌حساب امن", "description": "محاسبه عبارت عددی بدون eval یا اجرای کد.", "input": {"expression": "string"}, "scope": "compute:local", "status": "ready"},
    "text_stats": {"name": "تحلیل متن", "description": "شمارش نویسه، واژه و خط.", "input": {"text": "string"}, "scope": "text:analyze", "status": "ready"},
    "json_validate": {"name": "اعتبارسنج JSON", "description": "اعتبارسنجی و قالب‌بندی JSON.", "input": {"text": "string"}, "scope": "data:validate", "status": "ready"},
}


def run_skill(skill_id: str, args: dict[str, Any]) -> dict[str, Any]:
    if skill_id == "calculator":
        value = args.get("expression")
        if not isinstance(value, str) or not 1 <= len(value) <= 200:
            raise ValueError("عبارت محاسبه باید متنی و حداکثر ۲۰۰ نویسه باشد")
        return calculator(value)
    if skill_id == "text_stats":
        value = args.get("text")
        if not isinstance(value, str) or len(value) > 100_000:
            raise ValueError("متن نامعتبر یا بیش از ۱۰۰ هزار نویسه است")
        return text_stats(value)
    if skill_id == "json_validate":
        value = args.get("text")
        if not isinstance(value, str) or len(value) > 200_000:
            raise ValueError("متن JSON نامعتبر یا بیش از حد مجاز است")
        return json_validate(value)
    raise KeyError(skill_id)
