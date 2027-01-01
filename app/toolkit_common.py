"""Typed, local analysis controls shared by the methods catalogue."""
from decimal import Decimal
from functools import wraps
import re

from methods import _decimal


def controls(options, raw, zh=False):
    """Validate exact choice codes and unrounded numeric bounds before casting."""
    if raw is None:
        raw = {}
    if not isinstance(raw, dict) or set(raw).difference(o[0] for o in options):
        raise ValueError("请重新选择本项分析的参数。" if zh else "Check the options for this method.")
    result = {}
    for key, en, cn, default, choices in options:
        value = raw.get(key, default)
        if isinstance(choices, list):
            if not isinstance(value, str) or value not in [item[0] for item in choices]:
                raise ValueError(f"请检查“{cn}”的选项。" if zh else f"Choose a valid setting for {en}.")
            result[key] = value
        else:
            low, high = choices
            try:
                num = _decimal(value)
                valid = Decimal(str(low)) <= num <= Decimal(str(high))
            except (TypeError, ValueError, ArithmeticError):
                valid = False
            if not valid:
                raise ValueError(f"“{cn}”须为 {low} 至 {high} 的数值。" if zh else
                                 f"{en} must be a number from {low} to {high}.")
            result[key] = float(num)
    return result


def registry(tools):
    """Register paired descriptions with one implementation in both languages."""
    def register(key, level, en, zh, desc, desc_zh, hint, hint_zh, sample, keywords='', *, options=()):
        def decorate(fn):
            if key in tools or not re.fullmatch(r'[a-z][a-z0-9_]+', key) or level not in (1, 2, 3):
                raise ValueError(f'Invalid registration for {key}')
            if len({o[0] for o in options}) != len(options):
                raise ValueError(f'Duplicate field in {key}')
            controls(options, {})
            @wraps(fn)
            def calculate(x, zh=False, opts=None):
                parsed = controls(options, opts, zh)
                return fn(x, zh, parsed) if options else fn(x, zh)
            calculate.options = options
            tools[key] = (level, en, zh, desc, desc_zh, hint, hint_zh, sample, keywords, calculate)
            return calculate
        return decorate
    return register
