import math
from typing import Dict, Any, Optional
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)


def _build_local_dict(angle_mode: str = "RAD") -> Dict[str, Any]:
    mode = (angle_mode or "RAD").upper()
    x, y, z, t = sp.symbols("x y z t")

    if mode == "DEG":
        sin_fn = lambda v: sp.sin(v * sp.pi / 180)
        cos_fn = lambda v: sp.cos(v * sp.pi / 180)
        tan_fn = lambda v: sp.tan(v * sp.pi / 180)
        asin_fn = lambda v: sp.asin(v) * 180 / sp.pi
        acos_fn = lambda v: sp.acos(v) * 180 / sp.pi
        atan_fn = lambda v: sp.atan(v) * 180 / sp.pi
    else:
        sin_fn, cos_fn, tan_fn = sp.sin, sp.cos, sp.tan
        asin_fn, acos_fn, atan_fn = sp.asin, sp.acos, sp.atan

    return {
        "x": x,
        "y": y,
        "z": z,
        "t": t,
        "pi": sp.pi,
        "e": sp.E,
        "i": sp.I,
        "sqrt": sp.sqrt,
        "cbrt": sp.cbrt,
        "abs": sp.Abs,
        "ln": sp.log,
        "log": lambda v, base=10: sp.log(v, base),
        "exp": sp.exp,
        "factorial": sp.factorial,
        "sin": sin_fn,
        "cos": cos_fn,
        "tan": tan_fn,
        "asin": asin_fn,
        "acos": acos_fn,
        "atan": atan_fn,
        "sinh": sp.sinh,
        "cosh": sp.cosh,
        "tanh": sp.tanh,
    }


def evaluate_scientific(
    expression: str,
    operation: str = "EVAL",
    variable: str = "x",
    angle_mode: str = "RAD",
    lower_bound: Optional[str] = None,
    upper_bound: Optional[str] = None,
    limit_point: Optional[str] = None,
    order: int = 1,
) -> Dict[str, Any]:
    op = (operation or "EVAL").upper()
    local_dict = _build_local_dict(angle_mode)
    sym_var = sp.Symbol(variable or "x")
    local_dict[sym_var.name] = sym_var

    expr = parse_expr(expression, local_dict=local_dict, transformations=TRANSFORMATIONS)

    if op == "EVAL":
        simplified = sp.simplify(expr)
        numeric = None
        if not simplified.free_symbols:
            numeric = float(sp.N(simplified, 15))
        return {
            "operation": op,
            "angle_mode": angle_mode.upper(),
            "exact": str(simplified),
            "numeric": numeric,
            "latex": sp.latex(simplified),
        }

    if op == "DERIVATIVE":
        deriv = sp.diff(expr, sym_var, max(1, int(order)))
        simplified = sp.simplify(deriv)
        return {
            "operation": op,
            "variable": sym_var.name,
            "order": max(1, int(order)),
            "exact": str(simplified),
            "latex": sp.latex(simplified),
        }

    if op == "INTEGRAL":
        if lower_bound is not None and upper_bound is not None and str(lower_bound).strip() != "" and str(upper_bound).strip() != "":
            a = parse_expr(str(lower_bound), local_dict=local_dict, transformations=TRANSFORMATIONS)
            b = parse_expr(str(upper_bound), local_dict=local_dict, transformations=TRANSFORMATIONS)
            integral_res = sp.integrate(expr, (sym_var, a, b))
            simplified = sp.simplify(integral_res)
            numeric = float(sp.N(simplified, 15)) if not simplified.free_symbols else None
            return {
                "operation": "DEFINITE_INTEGRAL",
                "variable": sym_var.name,
                "bounds": [str(a), str(b)],
                "exact": str(simplified),
                "numeric": numeric,
                "latex": sp.latex(simplified),
            }
        indef = sp.integrate(expr, sym_var)
        return {
            "operation": "INDEFINITE_INTEGRAL",
            "variable": sym_var.name,
            "exact": f"{sp.simplify(indef)} + C",
            "latex": f"{sp.latex(sp.simplify(indef))} + C",
        }

    if op == "LIMIT":
        pt_str = str(limit_point) if limit_point is not None and str(limit_point).strip() != "" else "0"
        pt = parse_expr(pt_str, local_dict=local_dict, transformations=TRANSFORMATIONS)
        lim = sp.limit(expr, sym_var, pt)
        numeric = float(sp.N(lim, 15)) if not lim.free_symbols and lim.is_finite else None
        return {
            "operation": op,
            "variable": sym_var.name,
            "approaches": str(pt),
            "exact": str(lim),
            "numeric": numeric,
            "latex": sp.latex(lim),
        }

    if op == "SOLVE":
        roots = sp.solve(expr, sym_var)
        return {
            "operation": op,
            "variable": sym_var.name,
            "solutions": [str(r) for r in roots],
            "latex": sp.latex(roots),
        }

    raise ValueError(f"Unsupported calculator operation: {operation}")
