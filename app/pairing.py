"""Feasible ranges for two nonexclusive survey reports on a common base.

The first item (U) is a reported unmet need or barrier. The second (R)
records contact. Both can be true. The order of events is unspecified.
All constraints are computed as rationals before converting to percentages.
"""
import csv
import io
import math
import re
from fractions import Fraction as Q
from statistics import NormalDist

LABELS = {
    "u": "Barrier among paired answers",
    "r": "Contact among paired answers",
    "h": "Both among paired answers",
    "without": "Barrier without contact among paired answers",
    "overlap": "Contact among barrier reports",
    "either": "Barrier among those reporting either event",
    "alone": "Barrier without contact among those reporting either event",
    "shared": "Both among those reporting either event",
}
ZERO, ONE = Q(0), Q(1)


def feasible(u, r, h=(ZERO, ONE)):
    """Closed projection on the simplex. Entries may be exact or bounded."""
    (a, b), (c, d), (e, f) = u, r, h
    if not all(0 <= l <= v <= 1 for l, v in (u, r, h)):
        raise ValueError("Use valid lower and upper limits on a common base.")
    low, high = max(e, a + c - 1, ZERO), min(f, b, d)
    if low > high:
        raise ValueError("The two margins and overlap cannot come from the same table. Check the base and printed precision.")
    u0, r0 = max(a, low), max(c, low)
    u1 = min(b, 1 - max(ZERO, c - high))
    r1 = min(d, 1 - max(ZERO, a - high))
    # At fixed h choose the smallest u and largest compatible r, or vice versa.
    # Both resulting endpoint functions are non-decreasing in h.
    r_at_low = min(d, 1 - u0 + low)
    r_at_high = max(c, high)
    u_at_low = min(b, 1 - r0 + low)
    u_at_high = max(a, high)
    valid_union = u0 or r0
    result = {
        "u": (u0, u1), "r": (r0, r1), "h": (low, high),
        "without": (max(ZERO, a - high), min(b - low, 1 - c)),
        "overlap": (low / u_at_low, high / max(a, high)) if u0 else None,
        "either": (u0 / (u0 + r_at_low - low), u1 / (u1 + r_at_high - high)) if u0 or r0 else None,
        "alone": ((u_at_high-high) / (u_at_high+r1-high),
                  (u_at_low-low) / (u_at_low+r0-low)) if valid_union else None,
        "shared": (low / min(ONE, b+d-low),
                   high / (u_at_high+r_at_high-high)) if valid_union else None,
    }
    for value in result.values():
        if value is not None and not (0 <= value[0] <= value[1] <= 1):
            raise ValueError("Check the supplied percentage ranges.")
    return result


def field(v, title, length=180):
    if not isinstance(v, str) or not v.strip() or len(v)>length or re.search(r'[\x00-\x1f\x7f]',v):
        raise ValueError(f"Enter {title} in a single line of up to {length} characters.")
    return v.strip()


def decimal(v, places=None):
    s = str(v).strip()
    if not re.fullmatch(r'(?:[0-9]{1,3}(?:\.[0-9]{1,14})?|\.[0-9]{1,14})', s):
        raise ValueError("Enter unsigned percentages on the 0 to 100 scale, up to 14 decimals.")
    p = Q(s) / 100
    if p > ONE:
        raise ValueError("Each percentage must be between 0 and 100.")
    if places is None:
        return p, p
    if (p*100*10**places).denominator != 1:
        raise ValueError("The number of decimals exceeds the selected reporting precision.")
    half = Q(1, 200 * 10**places)
    return max(ZERO, p-half), min(ONE, p+half)


def _count(s):
    if not re.fullmatch(r"[0-9]{1,10}", str(s).strip()):
        raise ValueError("Enter whole nonnegative counts with up to ten digits.")
    return int(s)


def check_base(data):
    """Check cardinalities for two subsets of the same response file."""
    u, r, common = (_count(data.get(k)) for k in ("validU","validR","pairedN"))
    if not min(u,r,common) or common > min(u,r):
        raise ValueError("Check the three denominators. The common base must be positive and cannot exceed either item base.")
    if u != common or r != common:
        raise ValueError("The valid-answer sets differ. Recalculate both margins on the common records before comparing them.")
    return common


def paired_margin(bounds, retained):
    """Project an item fraction onto paired records with at least this weight share.

    The marginal proportion is t*x + (1-t)*z, with x the paired proportion
    and z the proportion on the item-specific remainder. The largest set
    occurs at the smallest admissible t. These are continuous weighted limits.
    """
    a, b = bounds
    if not ZERO <= a <= b <= ONE or not ZERO < retained <= ONE:
        raise ValueError("Use a positive retained weight floor, at most 100 percent, for each item.")
    return max(ZERO, ONE-(ONE-a)/retained), min(ONE, b/retained)


def overlap_priority(a, b):
    """Residual width in percentage points given one exact overlap and exact margins."""
    if a is None or b is None:
        return None
    wa, wb = a[1]-a[0], b[1]-b[0]
    if not (wa or wb):
        return None
    return {"choice": "A" if wa > wb else "B" if wb > wa else "tie",
            "start": float(100*(wa+wb)), "after_a": float(100*wb), "after_b": float(100*wa)}


def rounded_widths(raw_u, raw_r, places):
    """Largest remaining widths across all rounded replies, using two bins.

    A common decimal reporting grid is essential. For overlap bins strictly
    below the smaller displayed margin the possible widths increase weakly
    up to its predecessor. A bin above that margin can at most share its
    upper endpoint under the closed tie convention. See Paired-reports.md.
    """
    if type(places) != int or places not in (0, 1, 2, 3, 4):
        raise ValueError("Choose the common reporting precision.")
    u, r = decimal(raw_u, places), decimal(raw_r, places)
    start = feasible(u, r)
    step = Q(1, 100 * 10**places)
    centre = min(decimal(raw_u)[0], decimal(raw_r)[0])
    targets = ("h", "without", "overlap", "either", "alone", "shared")
    answer = {k: ZERO for k in targets if start[k] is not None}
    for value in (centre, centre - step):
        if value < 0:
            continue
        lo, hi = max(ZERO, value - step/2), min(ONE, value + step/2)
        if hi < start["h"][0] or lo > start["h"][1]:
            continue
        after = feasible(u, r, (lo, hi))
        for k in answer:
            left, right = after[k]
            answer[k] = max(answer[k], right - left)
    return answer


def rounded_priority(key, a, b, residual):
    """Minimise the largest remaining width for either approved request."""
    if a is None or b is None or not all(key in entry for entry in residual):
        return None
    wa, wb = a[1]-a[0], b[1]-b[0]
    xa, xb = residual[0][key], residual[1][key]
    if not (ZERO <= xa <= wa and ZERO <= xb <= wb):
        raise ArithmeticError("Check the reporting precision of the margins.")
    if not (wa or wb):
        return None
    aa, ab = wb+xa, wa+xb
    return {"choice": "A" if aa < ab else "B" if aa > ab else "tie",
            "start": float(100*(wa+wb)), "after_a": float(100*aa),
            "after_b": float(100*ab), "worst_case": True,
            "guaranteed": float(100*(wa+wb-min(aa, ab)))}


def parse_group(data, mode, precision, coverage=False):
    if not isinstance(data, dict):
        raise ValueError("Check the group entries.")
    joint = str(data.get("h", "")).strip() != ""
    if coverage:
        if mode != "percent" or joint:
            raise ValueError("Use separate item percentages without a joint percentage when bases differ.")
        values = [paired_margin(decimal(data.get(k), precision), decimal(data.get(floor))[0])
                  for k, floor in (("u", "minU"), ("r", "minR"))]
    elif mode == "counts":
        n, u, r = (_count(data.get(k)) for k in ("n","u","r"))
        if n<1 or max(u,r)>n:
            raise ValueError("A margin cannot exceed the number of paired answers.")
        if min(u,r,n-u,n-r)<5:
            raise ValueError("This count summary requires at least five reports on each side of each margin.")
        if joint:
            h = _count(data["h"])
            if min(h,u-h,r-h,n-u-r+h)<5:
                raise ValueError("Check the counts. A joint summary requires at least five in each of its four cells.")
        values = [(Q(v,n),)*2 for v in (u,r)]
        if joint:
            values.append((Q(h,n),)*2)
    else:
        values = [decimal(data.get(k),precision) for k in (("u","r","h") if joint else ("u","r"))]
    return feasible(*values), feasible(*values[:2]), joint


def difference(a,b):
    if a is None or b is None:
        return None
    return a[0]-b[1], a[1]-b[0]


def as_range(bounds):
    if bounds is None:
        return None
    lo,hi=bounds
    sign="positive" if lo>0 else "negative" if hi<0 else "tie" if lo==hi==0 else "unresolved"
    return {"lo":float(100*lo),"hi":float(100*hi),"width":float(100*(hi-lo)),
            "point":lo==hi,"sign":sign}


def sdr(text, count):
    """Read one full estimate and 80 corresponding sets of person-weighted percentages."""
    if not isinstance(text,str) or len(text)>60000:
        raise ValueError("Supply one summary CSV with 81 data rows.")
    fields=["replicate","u_a","r_a","h_a"]+(["u_b","r_b","h_b"] if count==2 else [])
    try:
        rows=list(csv.reader(io.StringIO(text.lstrip("\ufeff").strip()), strict=True))
    except csv.Error as exc:
        raise ValueError("Check CSV quoting.") from exc
    if len(rows)!=82 or [s.strip().lower() for s in rows[0]]!=fields:
        raise ValueError("Supply the displayed header and exactly 81 records, numbered 0 through 80.")
    series=[]
    for i,row in enumerate(rows[1:]):
        if len(row)!=len(fields) or row[0].strip()!=str(i):
            raise ValueError("Include each replicate in order, with 0 first. Check every column.")
        groups=[]
        for j in range(count):
            v=[decimal(x) for x in row[3*j+1:3*j+4]]
            values=feasible(*v)
            groups.append(values)
        series.append(groups)
    root=[{"u":rows[1][3*j+1],"r":rows[1][3*j+2],"h":rows[1][3*j+3]} for j in range(count)]
    def assess(vec):
        if any(x is None for x in vec):
            return None
        full=vec[0][0]
        se=math.sqrt(math.fsum(float(100*(x[0]-full))**2 for x in vec[1:])/20)
        delta=NormalDist().inv_cdf(.975)*se
        return {"se":se,"lower":float(100*full)-delta,"upper":float(100*full)+delta}
    metrics=[]
    for j in range(count):
        metrics.append({key:assess([z[j][key] for z in series]) for key in LABELS})
    if count==2:
        metrics.append({key:assess([difference(z[0][key],z[1][key]) for z in series]) for key in LABELS})
    return root,metrics


def handle(data):
    if not isinstance(data,dict):
        raise ValueError("Supply a pair of items.")
    policy=data.get("base","joint")
    if policy=="retained":
        if data.get("retained") is not True or data.get("mode")!="percent":
            raise ValueError("Confirm shared survey weights, period and verified lower limits on retained weight.")
    elif data.get("paired") is not True:
        raise ValueError("Confirm both questions used the same valid respondents, reference period and weights within each group.")
    if data.get("cleared") is not True:
        raise ValueError("Check that the aggregate inputs and their combinations are cleared for analysis.")
    mode=data.get("mode")
    if mode not in ("counts","percent","sdr"):
        raise ValueError("Select a table type.")
    context={key:field(data.get(key),desc) for key,desc in [
        ("population","who is included"),("period","the reference period"),("barrier","the barrier item"),
        ("contact","the contact item"),("source","the source and table location")]}
    context["weighting"]=("Unweighted counts" if mode=="counts" else "HPS person weights, with 80 SDR replicates"
                         if mode=="sdr" else field(data.get("weighting"),"the published weighting basis"))
    groups=data.get("groups")
    if not isinstance(groups,list) or len(groups) not in (1,2) or not all(isinstance(x,dict) for x in groups):
        raise ValueError("Use one or two groups.")
    labels=[field(g.get("label"),"a group label",80) for g in groups]
    if len(set(l.casefold()for l in labels))!=len(labels):
        raise ValueError("Use distinct group labels, in the respondents’ own terms where available.")
    if len(groups)==2 and data.get("distinct") is not True:
        raise ValueError("For the difference, confirm the groups do not overlap. Otherwise run the groups separately.")
    if policy not in ("joint","separate","retained"):
        raise ValueError("Specify a joint tabulation or supply the three eligibility counts.")
    if policy=="separate":
        for g in groups:
            common=check_base(g)
            if mode=="counts" and _count(g.get("n"))!=common:
                raise ValueError("The paired total must agree with the eligibility check.")
    precision=None
    variance=None
    if mode=="percent":
        precision=data.get("precision")
        if precision=="exact":
            precision=None
        elif type(precision)!=int or precision not in (0,1,2,3,4):
            raise ValueError("Indicate the reporting precision for all percentages.")
    elif mode=="sdr":
        groups,variance=sdr(data.get("csv"),len(groups))
    parsed=[parse_group(g,mode,precision,policy=="retained") for g in groups]
    series=[v[0] for v in parsed]
    margins=[v[1] for v in parsed]
    cards=[]
    for i,label in enumerate(labels):
        limits=None
        if policy=="retained":
            limits={k:str(groups[i][k]).strip() for k in ("minU","minR")}
        inputs={key:str(groups[i][key]).strip() for key in ("u","r")}
        if mode=="counts":
            inputs["n"]=str(groups[i]["n"]).strip()
        if parsed[i][2]:
            inputs["h"]=str(groups[i]["h"]).strip()
        cards.append({"label":label,"joint":parsed[i][2],"limits":limits,"inputs":inputs,
                      "range":{k:as_range(series[i][k])for k in LABELS},
                      "margins":{k:as_range(margins[i][k])for k in LABELS},
                      "sampling":variance[i] if variance else None})
    comparisons=None
    if len(labels)==2:
        comparisons={}
        residual = None
        if precision is not None and policy != "retained":
            residual = [rounded_widths(g["u"],g["r"],precision) for g in groups]
        for key in LABELS:
            a,b=series[0][key],series[1][key]
            ma,mb=margins[0][key],margins[1][key]
            plan = None
            if residual is not None:
                plan = rounded_priority(key,ma,mb,residual)
            elif policy!="retained":
                plan = overlap_priority(ma,mb)
            comparisons[key]={"range":as_range(difference(a,b)),"margins":as_range(difference(ma,mb)),
                "first":as_range(difference(a,mb)) if parsed[0][2] else None,
                "second":as_range(difference(ma,b)) if parsed[1][2] else None,
                "priority":plan,
                "sampling":variance[2][key] if variance else None}
    return {"context":context,"base":policy,"metrics":LABELS,"mode":mode,"precision":precision,"groups":cards,
            "comparisons":comparisons}
