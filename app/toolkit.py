"""Dispatch fully local table analyses and retain the settings used for each estimate."""
import math
import csv
import io
import re

import numpy as np

import methods
import toolkit_stats
import toolkit_epi
import toolkit_meta
import toolkit_clinical
import toolkit_legacy
from toolkit_common import controls

FAMILIES = (toolkit_stats, toolkit_epi, toolkit_meta, toolkit_clinical)
TOOLS = {key: spec for family in FAMILIES for key, spec in family.TOOLS.items()}
if len(TOOLS) != sum(len(f.TOOLS) for f in FAMILIES):
    raise RuntimeError("Duplicate analysis id")


def project(d, zh):
    """Explicit one-based projection. Never drop observations with missing cells."""
    raw = d.get("columns")
    if not isinstance(raw, str) or not re.fullmatch(r"\s*[1-9][0-9]{0,5}(?:\s*,\s*[1-9][0-9]{0,5}){0,201}\s*", raw):
        raise ValueError("请按顺序输入 1 至 202 个列号，列号从 1 开始，以英文逗号分隔。" if zh else
                         "Enter 1 to 202 column numbers starting at 1, separated by commas.")
    order = [int(v) for v in raw.split(",")]
    rows = methods.matrix(d.get("text", ""), numeric=False)
    if len(set(order)) != len(order) or max(order) > len(rows[0]):
        raise ValueError("列号重复或超出了输入表的范围。" if zh else "Duplicate or out-of-range column number.")
    output = io.StringIO(newline='')
    writer = csv.writer(output, quoting=csv.QUOTE_ALL)
    for n, row in enumerate(rows, 1):
        cells = [row[j-1] for j in order]
        if not any(cells):
            raise ValueError(f"第 {n} 行所选字段全部为空，请核对。" if zh else
                             f"All selected cells in row {n} are blank. Check that row.")
        writer.writerow(cells)
    return {**{k:v for k,v in d.items() if k != 'columns'}, "text":output.getvalue()}, order


def settings(options, parsed, zh):
    pairs = []
    for key, en, cn, _, choices in options:
        value = parsed[key]
        if isinstance(choices, list):
            value = next(c[1+zh] for c in choices if c[0] == value)
        pairs.append(f"{cn if zh else en} = {value}")
    return (" · ".join(pairs))


def analyze(key, d, zh):
    spec = TOOLS.get(key)
    options = spec[-1].options if spec else toolkit_legacy.OPTIONS.get(key, ())
    parsed = controls(options, d.get("options"), zh)
    if not spec:
        answer = toolkit_legacy.apply(key, {k:v for k,v in d.items() if k != 'options'}, parsed, zh) if options else None
        if answer is None:
            return None
    else:
        x = methods.matrix(d.get("text", ""), protect_integers=True)
        method, columns, rows, note = spec[-1](x, zh, parsed)
        def display(v):
            if isinstance(v, str):
                if v.lower() in ("nan", "-inf", "inf", "+inf", "infinity", "-infinity"):
                    raise ArithmeticError()
                return "无法估计" if zh and v == "Undefined" else v
            if not math.isfinite(v):
                raise ArithmeticError()
            return str(v) if isinstance(v, (int, np.integer)) else methods.fmt(v)
        if not rows or not columns or any(len(r) != len(columns) for r in rows):
            raise ArithmeticError()
        answer = methods.result(spec[1+zh], method, list(columns),
                                [[display(v) for v in row] for row in rows], note)
    if options:
        answer['method'] += "  " + settings(options, parsed, zh)
    if zh:
        answer['_localized'] = True
    return answer


def handle(key, d, zh):
    try:
        with np.errstate(over='raise', divide='raise', invalid='raise', under='ignore'):
            return analyze(key, d, zh)
    except (ArithmeticError, np.linalg.LinAlgError, IndexError, RuntimeError) as exc:
        raise ValueError("当前数据或参数无法稳定估计。请检查变异、有效样本量、量纲和极端值。" if zh else
                         "No stable estimate for these inputs. Check variation, effective sample size, units and extreme values.") from exc
