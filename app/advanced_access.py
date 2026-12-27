"""Local analyses of aggregate event, service reach and response counts."""

import math
import numpy as np
from scipy import stats
from scipy.optimize import brentq
from methods import Z, fmt, matrix, result


def _counts(text, width, pair=False):
    data = matrix(text, width, minimum=2, integer_cols=range(width))
    if pair and len(data) != 2:
        raise ValueError("Use exactly two rows, group A followed by group B.")
    if np.any(data < 0) or np.any(data > 1_000_000_000):
        raise ValueError("Use whole counts between zero and one billion.")
    # Convert to Python integers before cross-products and threshold arithmetic.
    rows = data.astype(np.int64).tolist()
    if width in (2, 4):
        for row in rows:
            if any(n <= 0 or y > n for y, n in zip(row[::2], row[1::2])):
                raise ValueError("Each group needs a positive total and at most that many events.")
    return rows


def _prob(p):
    return fmt(p) if p >= 1e-300 else "<1e-300"


def _ratio(x):
    return "∞" if math.isinf(x) else fmt(x)


def _wilson(y, n):
    p = y / n
    z2 = Z * Z
    mid = (y + z2 / 2) / (n + z2)
    half = Z * math.sqrt(y * (1 - p) + z2 / 4) / (n + z2)
    return [fmt(100 * (mid - half)) if y else "0",
            fmt(100 * (mid + half)) if y < n else "100"]


def _ordering(det):
    return "A > B" if det > 0 else ("A < B" if det < 0 else "A = B")


def _conditional(a, n, c, m):
    """Conditional OR and central limits on the fixed-margin support.

    f(x + 1) / f(x) = odds * (n-x)(t-x) / ((x+1)(m-t+x+1)).
    Use a log recurrence instead of repeated noncentral hypergeometric CDFs.
    Center both the log weights and the mean equation at the observation.
    """
    t = a + c
    left, right = max(0, t - m), min(n, t)
    if right - left > 250_000:
        raise ValueError("Exact inference needs at most 250,001 possible fixed-margin tables. For larger margins use Two-group effects.")
    x = np.arange(left, right + 1, dtype=float)
    i = a - left
    k = x[:-1]
    jumps = np.log(((n - k) * (t - k)) / ((k + 1) * (m - t + k + 1)))
    delta = x - a

    def weights(log_odds):
        w = np.empty_like(x)
        w[i] = 0
        w[i+1:] = np.cumsum(jumps[i:] + log_odds)
        w[:i] = -np.cumsum(jumps[:i][::-1] + log_odds)[::-1]
        w -= w.max()
        np.exp(w, out=w)
        return w / w.sum()

    def root(f):
        # Counts <= 10^9 keep every consecutive odds multiplier in [1e-18, 1e18].
        return math.exp(brentq(lambda z: f(weights(z)), -64., 64., xtol=1e-12))

    if a == left:
        estimate, lower = 0., 0.
    else:
        lower = root(lambda w: w[i:].sum() - .025)
    if a == right:
        estimate, upper = math.inf, math.inf
    else:
        upper = root(lambda w: w[:i+1].sum() - .025)
    if left < a < right:
        estimate = root(lambda w: np.sum(w * delta))
    return [_ratio(q) for q in (estimate, lower, upper)]


def _fisher(text):
    (a, n), (c, m) = _counts(text, 2, pair=True)
    t, total = a + c, n + m
    if t in (0, total):
        raise ValueError("A comparison needs both an event and a non-event across the two groups.")
    det = a*m - c*n
    odds = _conditional(a, n, c, m)
    exact = stats.fisher_exact([[a, n-a], [c, m-c]], alternative="two-sided").pvalue
    chi = total * det**2 / (n * m * t * (total-t))
    sparse = min(n, m) * min(t, total-t) < 5*total
    return result(
        "Two-group exact comparison",
        f"Independent groups. Observed event rates {_ordering(det)}. Risk difference A − B is {fmt(100*det/(n*m))} percentage points. "
        "Wilson 95% intervals for risks and a conditional maximum-likelihood odds ratio with a central exact 95% interval.",
        ["Measure", "Estimate", "95% low", "95% high", "Two-sided p"],
        [["Risk A (%)", fmt(100*a/n), *_wilson(a, n), "—"],
         ["Risk B (%)", fmt(100*c/m), *_wilson(c, m), "—"],
         ["Difference (pp)", fmt(100*det/(n*m)), "—", "—", "—"],
         ["Conditional OR A / B", *odds, "—"],
         ["Fisher exact", "—", "—", "—", _prob(exact)],
         ["Pearson χ² (1 df)", fmt(chi), "—", "—", _prob(stats.chi2.sf(chi, 1))]],
        ("An expected cell count is below five. Prioritize the exact test. " if sparse else "") +
        "Fisher’s test sums tables at least as unlikely under fixed margins. Pearson’s test uses no continuity correction. "
        "The interval inverts equal tails, so its endpoints need not coincide with the probability-ordered test. Review small cells before release.")


def _mh(text):
    data = _counts(text, 4)
    terms = []
    for a, n, c, m in data:
        t, k = a+c, n+m
        if t in (0, k):
            continue
        b, d = n-a, m-c
        r, s, p, q = a*d/k, b*c/k, (a+d)/k, (b+c)/k
        terms.append((r, s, p*r, p*s+q*r, q*s, (a*m-c*n)/k, n*m*t*(k-t)/(k*k*(k-1))))
    if not terms:
        raise ValueError("At least one stratum needs both an event and a non-event across the two groups.")
    R, S, pr, mid, qs, score, variance = map(math.fsum, zip(*terms))
    chi = score**2 / variance
    available = bool(R and S)
    point = R/S if S else math.inf
    bounds = ["Undefined", "Undefined"]
    se = "Undefined"
    if available:
        sd = math.sqrt((pr/R**2 + mid/(R*S) + qs/S**2)/2)
        se = fmt(sd)
        bounds = [_ratio(math.exp(v)) if v < 709.78 else "Above range"
                  for v in (math.log(point)-Z*sd, math.log(point)+Z*sd)]
    return result(
        "Stratified odds comparison",
        f"{len(terms)} of {len(data)} strata contribute information. Mantel–Haenszel common event odds ratio A / B. "
        "Robins–Breslow–Greenland log-scale variance. Cochran–Mantel–Haenszel score test with one degree of freedom and no continuity correction.",
        ["Measure", "Estimate", "95% low", "95% high", "Two-sided p"],
        [["Common OR A / B", _ratio(point), *bounds, "—"],
         ["SE of log OR", se, "—", "—", "—"],
         ["CMH χ² (1 df)", fmt(chi), "—", "—", _prob(stats.chi2.sf(chi, 1))],
         ["Score", fmt(score), "—", "—", "—"],
         ["Score variance", fmt(variance), "—", "—", "—"]],
        ("" if available else "One pooled cross-product is zero. A finite log interval is undefined. ") +
        "Use independent observations and disjoint strata. Check for differing directions across strata before interpreting a common odds ratio. "
        "Strata with constant outcomes provide no information. The test and interval are asymptotic.")


def _composition(text):
    data = _counts(text, 4)
    A, N, B, M = map(sum, zip(*data))
    rows, within, mix = [], [], []
    for j, (a, n, b, m) in enumerate(data, 1):
        # Form differences as integer determinants to preserve exact ties.
        rate = 50 * (n*M + m*N) * (a*m - b*n) / (N*M*n*m)
        share = 50 * (n*M - m*N) * (a*m + b*n) / (N*M*n*m)
        gap = 100 * (a*M - b*N) / (N*M)
        within.append(rate)
        mix.append(share)
        rows.append([j, *map(fmt, (100*n/N, 100*m/M, 100*a/n, 100*b/m, rate, share, gap))])
    total = 100 * (A*M - B*N) / (N*M)
    def summed(values):
        v = math.fsum(values)
        return 0. if abs(v) < 2e-16*math.fsum(map(abs, values)) else v
    rows.insert(0, ["Overall", "100", "100", fmt(100*A/N), fmt(100*B/M),
                    fmt(summed(within)), fmt(summed(mix)), fmt(total)])
    return result(
        "Rate and composition differences",
        f"Symmetric Kitagawa decomposition of the observed A − B gap over {len(data)} shared strata. "
        "Each row gives the stratum’s contribution in percentage points. The overall row gives the group rates and total contributions.",
        ["Stratum", "A share %", "B share %", "A rate %", "B rate %", "Within (pp)", "Mix (pp)", "Gap (pp)"],
        rows,
        "The within component weights rate differences by average stratum shares. The mix component weights share differences by average rates. "
        "Use mutually exclusive and exhaustive strata defined with participants. These descriptive components carry no causal interpretation. "
        "Check for disclosive cells before sharing stratum results.")


def _cascade(text):
    counts = [r[0] for r in _counts(text, 1)]
    if counts[0] == 0:
        raise ValueError("Start with a positive eligible population.")
    losses = [u-v for u, v in zip(counts, counts[1:])]
    if min(losses) < 0:
        raise ValueError("Counts must be non-increasing. Each step must be a subset of the previous step.")
    if any(0 < v < 5 for v in counts + losses):
        raise ValueError("Pathway withheld. Every positive step count and loss must be at least five. Adjacent totals could reveal smaller counts.")
    baseline = counts[0]
    rows = [["Eligible", baseline, "—", "—", "—", "—", "100", "—"]]
    for j, (n, y, lost) in enumerate(zip(counts, counts[1:], losses), 1):
        if n:
            interval = " to ".join(_wilson(y, n))
            transition = [fmt(100*lost/n), fmt(100*y/n), interval]
        else:
            transition = ["Undefined"] * 3
        rows.append([j, y, lost, *transition, fmt(100*y/baseline), " to ".join(_wilson(y, baseline))])
    return result(
        "Service reach by step",
        "Nested counts in a single eligible cohort. Retention and loss use the preceding step as denominator. Cumulative reach uses everyone eligible. "
        "Both 95% intervals use Wilson scores.",
        ["Step", "Reached", "Loss (n)", "Loss %", "Retained %", "Step 95% CI", "Cumulative %", "Cumulative 95% CI"],
        rows,
        "Count each person once per step within the same observation window. A missed contact can reflect service barriers or personal choice. "
        "Intervals are pointwise and assume independent people. A zero denominator leaves the transition undefined. Review linked releases as well as small cells.")


def _selection(text):
    (a, n, N), (b, m, M) = _counts(text, 3, pair=True)
    if not (0 <= a <= n <= N and 0 <= b <= m <= M and min(N, M) > 0):
        raise ValueError("Each group needs events ≤ respondents ≤ eligible and a positive eligible total.")
    ma, mb = N-n, M-m
    rows = []
    def risks(y, u, z, v):
        p, q = (fmt(100*y/u) if u else "Undefined"), (fmt(100*z/v) if v else "Undefined")
        if not u or not v:
            return [p, q, "Undefined", "Undefined"]
        det = y*v - z*u
        return [p, q, fmt(100*det/(u*v)), _ordering(det)]
    rows.append(["Respondents", "—", "—", *risks(a, n, b, m)])
    def scenario(label, x, y):
        rows.append([label, x, y, *risks(a+x, N, b+y, M)])
    scenario("Lower bound", 0, mb)
    scenario("Upper bound", ma, 0)
    if ma and mb:
        scenario("No additional events", 0, 0)
        scenario("All additional events", ma, mb)

    # Integer cutoffs preserve strict direction even when displayed rates round equally.
    for target, y, u, z, v, missing, fixed in (
        ("A > B", a, N, b, M, ma, mb), ("B > A", b, M, a, N, mb, ma)):
        if not missing:
            continue
        for k in sorted({0, fixed//2, fixed}):
            threshold = max(0, (z+k)*u//v + 1 - y)
            x1, x2 = (threshold, k) if target == "A > B" else (k, threshold)
            label = "First " + target
            if threshold <= missing:
                scenario(label, x1, x2)
            else:
                rows.append([label, x1, x2, "—", "—", "—", "Unattainable"])
    lower = 100*(a*M - (b+mb)*N)/(N*M)
    upper = 100*((a+ma)*M - b*N)/(N*M)
    return result(
        "Two-group nonresponse sensitivity",
        f"Missing outcomes in A = {ma:,} and B = {mb:,}. Sharp bounds for the full eligible A − B difference are {fmt(lower)} to {fmt(upper)} percentage points. "
        "Added events refer to hypothetical positive outcomes among people without an observed outcome.",
        ["Scenario", "Added A", "Added B", "A %", "B %", "Gap (pp)", "Ordering"],
        rows,
        ( "Rows marked ‘First’ give the minimum additional events for the named strict ordering. The comparison group adds events for zero, half rounded down or all of its missing outcomes. "
         "Unattainable means the required count exceeds available missing outcomes. " if ma or mb else "All eligible outcomes were observed. ") +
        "These bounds describe uncertainty about missing binary outcomes. They are not confidence intervals. Preserve responses as supplied and never impute an identity.")


def handle(action, d):
    if not isinstance(d, dict):
        raise ValueError("Provide a table of counts.")
    tools = {"fisher": _fisher, "mh": _mh, "composition_gap": _composition,
             "cascade": _cascade, "selection": _selection}
    if not isinstance(action, str) or action not in tools:
        raise ValueError("Unknown analysis.")
    return tools[action](d.get("text", ""))

