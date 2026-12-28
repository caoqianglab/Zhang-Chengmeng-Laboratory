"""Two denominators for a survey item with mutually exclusive response options.

Compute descriptive bounds on the reported scale. Percentages here are
aggregates, with optional censoring on receipt categories. An access need
can persist after a contact. This calculation is specific to a questionnaire
that *defines* its unmet category as wanted but not received.
"""
from fractions import Fraction as Q
from pairing import decimal, field, as_range, difference, feasible, ZERO, ONE


def receipt_limit(token, places):
    """Closed cover for arithmetic, with flags for excluded endpoints."""
    s = str(token).strip()
    if s.startswith(("<", ">")):
        x = decimal(s[1:])[0]
        if (s[0] == "<" and x == ZERO) or (s[0] == ">" and x == ONE):
            raise ValueError("An inequality must allow a percentage between 0 and 100.")
        return (ZERO, x, False, True) if s[0] == "<" else (x, ONE, True, False)
    return (*decimal(s, places), False, False)


def total_receipt(parts, places):
    rr = [receipt_limit(p, places) for p in parts]
    a = sum(x[0] for x in rr)
    b = sum(x[1] for x in rr)
    return a, b, any(x[2] for x in rr), any(x[3] for x in rr)


def partition(u, r, d):
    """Project U, D and U/D onto the closed feasible set, rejecting empty sets.

    U=unmet, R=received, D=U+R. Opposite corners of the tightened
    U and R bands satisfy the demand band. Those corners determine
    the extreme U/D values whenever D is bounded away from zero.
    Strict inequalities on receipt constrain feasibility. When a feasible
    endpoint is not attained we give an outer limit, never a strict sign.
    """
    a, b = u
    c, f, open_left, open_right = r
    l, h = d
    if not (0 <= a <= b <= 1 and 0 <= c <= f and 0 <= l <= h <= 1):
        raise ValueError("Check the percentage limits.")
    lo_r = max(c, l - b)
    hi_r = min(f, h - a)
    if lo_r > hi_r or (lo_r == hi_r and
                        ((open_left and lo_r == c) or (open_right and hi_r == f))):
        raise ValueError("No table fits these categories and total. Check the item base, rounding and origin of the total.")
    lo_u = max(a, l - f)
    hi_u = min(b, h - c)
    denominator = (max(l, a + c), min(h, b + f))
    bounds = feasible((lo_u, hi_u), (lo_r, hi_r), (ZERO, ZERO))
    # A strictly positive total may rule out (0, 0) even if either
    # category can separately equal zero.
    if denominator[0] == ZERO:
        ratio = None
    elif bounds["either"] is not None:
        ratio = bounds["either"]
    else:
        ratio = (lo_u / (lo_u + hi_r), hi_u / (hi_u + lo_r))
    return {"all": (lo_u, hi_u), "demand": denominator, "among": ratio}


def quantify(unmet, receipt, total, places):
    u = decimal(unmet, places)
    r = total_receipt(receipt, places) if receipt else (ZERO, ONE, False, False)
    d = decimal(total, places) if total else (ZERO, ONE)
    primary = partition(u, r, d)
    sensitivity = partition(u, r, (ZERO, ONE)) if total and receipt else None
    return primary, sensitivity


def compare(a, b):
    gaps = {k: difference(a[k], b[k]) for k in ("all", "among")}
    result = {k: as_range(g) for k, g in gaps.items()}
    if any(x is None for x in result.values()):
        verdict = "undefined"
    elif any(x["sign"] not in ("positive", "negative") for x in result.values()):
        verdict = "undetermined"
    else:
        verdict = "same" if result["all"]["sign"] == result["among"]["sign"] else "reversed"
    return dict(result, order=verdict)


def handle(data):
    if not isinstance(data, dict) or data.get("exclusive") is not True:
        raise ValueError("Confirm that receipt excludes membership in the reported unmet category.")
    if data.get("cleared") is not True:
        raise ValueError("Use only aggregate values cleared for this comparison.")
    places = data.get("precision")
    if places == "exact":
        places = None
    elif type(places) is not int or not 0 <= places <= 4:
        raise ValueError("Select the precision of the printed percentages.")
    ctx = {k: field(data.get(k), label) for k, label in (
        ("population", "the eligible survey group"),
        ("period", "the source period"),
        ("source", "the survey, table and page"),
        ("weighting", "the basis of the percentages"))}
    basis = data.get("basis")
    if basis not in ("total", "components", "both"):
        raise ValueError("Choose the available independent information.")
    rows = data.get("items")
    if not isinstance(rows, list) or len(rows) not in (1, 2):
        raise ValueError("Enter one or two items.")
    if len(rows) == 2 and data.get("comparable") is not True:
        raise ValueError("Confirm the eligibility rules, reference periods and weighting match for both items.")
    items, bounds, alternatives = [], [], []
    names = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Check the service entries.")
        label = field(row.get("label"), "a service label", 90)
        if label.casefold() in names:
            raise ValueError("Use distinct labels for the two survey items.")
        names.add(label.casefold())
        parts = row.get("receipt", [])
        if not isinstance(parts, list) or len(parts) > 2:
            raise ValueError("Use one combined receipt percentage or two exclusive receipt categories.")
        if (basis == "total") != (len(parts) == 0):
            raise ValueError("Include receipt information only when using the component percentages.")
        parts = [field(str(t), "each receipt percentage", 24) for t in parts]
        total = field(str(row.get("demand", "")).strip(), "the independently printed total", 24) if basis != "components" else ""
        if basis == "components" and str(row.get("demand", "")).strip():
            raise ValueError("Leave out totals that were obtained by adding the displayed components.")
        unmet = field(str(row.get("unmet", "")).strip(), "the unmet percentage", 24)
        try:
            result, sensitivity = quantify(unmet, parts, total, places)
        except ValueError as exc:
            raise ValueError(label + " — " + str(exc)) from exc
        bounds.append(result)
        if sensitivity:
            alternatives.append(sensitivity)
        show = lambda r: {k: as_range(v) for k, v in r.items()}
        items.append(dict(label=label, unmet=unmet, receipt=parts, demand=total,
                          results=show(result), components=show(sensitivity) if sensitivity else None))
    return dict(context=ctx, precision=data["precision"], basis=basis, items=items,
                comparison=compare(*bounds) if len(bounds) == 2 else None,
                components=compare(*alternatives) if len(alternatives) == 2 else None)
