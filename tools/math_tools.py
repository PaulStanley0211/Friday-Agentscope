"""Math and calculation tools for Friday."""

import math
import ast
import operator
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock


# Safe operators the evaluator is allowed to use
_SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

_SAFE_FUNCS = {
    "abs": abs, "round": round,
    "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "pi": math.pi, "e": math.e,
    "ceil": math.ceil, "floor": math.floor,
    "min": min, "max": max,
}


def _safe_eval(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name) and node.id in _SAFE_FUNCS:
        return _SAFE_FUNCS[node.id]
    if isinstance(node, ast.BinOp):
        op = type(node.op)
        if op in _SAFE_OPS:
            return _SAFE_OPS[op](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp):
        op = type(node.op)
        if op in _SAFE_OPS:
            return _SAFE_OPS[op](_safe_eval(node.operand))
    if isinstance(node, ast.Call):
        func = _safe_eval(node.func)
        args = [_safe_eval(a) for a in node.args]
        return func(*args)
    raise ValueError(f"Unsafe expression: {ast.dump(node)}")


def calculate(expression: str) -> ToolResponse:
    """Evaluate a mathematical expression safely.

    Supports basic arithmetic, percentages, powers, and common math
    functions (sqrt, log, sin, cos, tan, ceil, floor, abs, round, min, max).

    Args:
        expression (str):
            The mathematical expression to evaluate.
            Examples: "15% of 4750", "sqrt(144)", "2**10", "log(100, 10)"
    """
    try:
        # Handle "X% of Y" shorthand
        expr = expression.strip()
        if "% of" in expr.lower():
            parts = expr.lower().replace("% of", "/100 *").split("/100 *")
            pct = float(parts[0].strip())
            base_expr = parts[1].strip()
            tree = ast.parse(base_expr, mode="eval")
            base = _safe_eval(tree.body)
            result = (pct / 100) * base
        else:
            tree = ast.parse(expr, mode="eval")
            result = _safe_eval(tree.body)

        # Format nicely
        if isinstance(result, float) and result == int(result):
            formatted = str(int(result))
        else:
            formatted = f"{result:,.6g}"

        text = f"Result: {formatted}\n(Expression: {expression})"
        return ToolResponse(content=[TextBlock(type="text", text=text)])

    except Exception as exc:
        return ToolResponse(
            content=[TextBlock(type="text", text=f"Calculation error: {exc}")]
        )