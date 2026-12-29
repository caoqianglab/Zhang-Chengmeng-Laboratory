"""Survey inference for independent clusters, paired outcomes and ordered contexts."""
import math
from decimal import Decimal, localcontext

import numpy as np
from scipy import stats
from scipy.special import expit, log_expit

from methods import Z, _decimal, fmt, matrix, result


def _count(x):
    a = _decimal(x)
    if not 0 <= a <= 1_000_000_000 or a != a.to_integral_value():
        raise ValueError("Use whole counts from zero to one billion.")
    return int(a)


def _one_row(text, size):
    rows = matrix(text, size, numeric=False)
    if len(rows) != 1:
        raise ValueError("Enter one row for this calculation.")
    return rows[0]


def _groups(rows):
    if any(y < 5 or n-y < 5 for y, n in rows):
        raise ValueError("Each row needs at least five events and five non-events.")
    return rows


def _wilson(y, n, z=Z):
    centre = (y + z*z/2)/(n + z*z)
    span = z*math.sqrt(y*(n-y)/n + z*z/4)/(n + z*z)
    return centre-span, centre+span


def _prob(x):
    return fmt(x) if x >= 1e-300 else "<1e-300"


def _cluster(rows):
    k = len(rows)
    n, y = sum(t for _, t in rows), sum(e for e, _ in rows)
    p = y/n
    # Centre in integer arithmetic to avoid spurious between-cluster variation.
    v = k/(k-1)*sum((e*n-t*y)**2 for e, t in rows)/n**4
    se = math.sqrt(v)
    effect = v*n**3/(y*(n-y))
    if v:
        delta = stats.t.ppf(.975, k-1)*se*n**2/(y*(n-y))
        logit = math.log(y/(n-y))
        limits = [fmt(expit(logit-delta)), fmt(expit(logit+delta))]
        note = "The design effect compares the variance with an independent binomial sample of the same size."
    else:
        limits = ["—", "—"]
        note = "Every cluster has the same observed rate. Between-cluster variation is zero and the interval is withheld."
    return result("Cluster-adjusted event proportion",
                  "Ratio of total events to total people. The cluster sandwich variance uses a G/(G − 1) correction. "
                  "The 95% limits use a logit transformation and Student t with G − 1 degrees of freedom.",
                  ["Clusters", "Total", "Events", "Proportion", "Robust SE", "95% low", "95% high", "Design effect"],
                  [[k, n, y, fmt(p), fmt(se), *limits, fmt(effect)]],
                  note + " Use independent clusters with equal selection probabilities. "
                  "Few clusters or dominant cluster sizes make the approximation fragile.")


def _paired(text):
    a, b, c, d = map(_count, _one_row(text, 4))
    if min(a,b,c,d) < 5:
        raise ValueError("Require five or more complete pairs in each response cell.")
    n = a+b+c+d
    baseline, follow = c+d, b+d
    change = (b-c)/n
    se = math.sqrt(((b+c)*n-(b-c)**2)/(n*n*(n-1)))
    half = stats.t.ppf(.975, n-1)*se
    # Multinomial delta method for the Pearson correlation of two binary indicators.
    phi = (a*d-b*c)/math.sqrt((a+b)*(c+d)*(a+c)*(b+d))
    sx, sy = math.sqrt(baseline*(n-baseline)), math.sqrt(follow*(n-follow))
    variance = 0.
    for count, i, j in [(a,0,0),(b,0,1),(c,1,0),(d,1,1)]:
        x = (i*n-baseline)/sx
        y = (j*n-follow)/sy
        variance += count*(x*y - phi*(x*x + y*y)/2)**2/n**2
    width = Z*math.sqrt(variance)/(1-phi*phi)
    centre = math.atanh(phi)
    def row(label, estimate, lo, hi):
        return [label, fmt(estimate), fmt(lo), fmt(hi)]
    return result("Paired binary change and correlation",
                  f"{n:,} independent complete pairs. Baseline and follow-up proportions have Wilson limits. "
                  "The change interval uses the paired score difference and Student t. "
                  "The correlation interval uses a multinomial delta variance on the Fisher z scale.",
                  ["Measure", "Estimate", "95% low", "95% high"],
                  [row("Baseline", baseline/n, *_wilson(baseline,n)),
                   row("Follow-up", follow/n, *_wilson(follow,n)),
                   row("Change in proportion", change, max(-1., change-half), min(1., change+half)),
                   row("Within-pair φ", phi, math.tanh(centre-width), math.tanh(centre+width))],
                  "Change is follow-up minus baseline. Use the same event definition at both times. "
                  "The correlation quantifies association within a pair, not agreement or stability of group membership.")


def _trend(rows):
    n = sum(t for _, t in rows)
    y = sum(e for e, _ in rows)
    if any(t*min(y,n-y)<5*n for _,t in rows):
        raise ValueError("An expected cell is below five. Check the strata before using a normal trend test.")
    s = sum(j*t for j,(_,t) in enumerate(rows,1))
    sy = sum(j*e for j,(e,_) in enumerate(rows,1))
    s2 = sum(j*j*t for j,(_,t) in enumerate(rows,1))
    # Conditional score variance under the multivariate hypergeometric null.
    u = sy*n-y*s
    ss = s2*n-s*s
    z = u/math.sqrt(y*(n-y)*ss/(n-1))
    slope = u/ss
    se = math.sqrt(math.fsum((j*n-s)**2*e*(t-e)/(t-1)
                            for j,(e,t) in enumerate(rows,1)))/ss
    return result("Cochran–Armitage trend",
                  f"{len(rows)} ordered groups and {n:,} observations. Scores run from 1 to {len(rows)} in input order. "
                  "The two-sided test uses a fixed-margin variance without continuity correction.",
                  ["Measure", "Estimate", "95% low", "95% high", "Two-sided p"],
                  [["Trend z", fmt(z), "—", "—", _prob(2*stats.norm.sf(abs(z)))],
                   ["Trend χ² (1 df)", fmt(z*z), "—", "—", "—"],
                   ["Change per step (pp)", fmt(100*slope), fmt(100*(slope-Z*se)), fmt(100*(slope+Z*se)), "—"]],
                  "The descriptive slope uses group-size weights and independent group variances. "
                  "A trend test can miss a non-monotone pattern. Use a justified order such as increasing travel time. "
                  "Never rank identities.")


def _equity(rows):
    n = sum(t for _, t in rows)
    total_events = sum(e for e, _ in rows)
    cumulative = 0
    mids = []
    for _,t in rows:
        mids.append((2*cumulative+t-n)/(2*n))
        cumulative += t
    x = np.column_stack([np.ones(len(rows)), mids])
    event, total = np.asarray(rows, dtype=float).T
    other = total-event
    start = math.log(total_events/(n-total_events))
    b = np.array([start,0.])
    def dev(beta):
        eta = x@beta
        return -float(event@log_expit(eta)+other@log_expit(-eta))
    for _ in range(100):
        eta = x@b
        pos, neg = expit(eta), expit(-eta)
        info = x.T @ ((total*pos*neg)[:,None]*x)
        if not np.isfinite(info).all() or np.linalg.cond(info) > 1e12:
            raise ValueError("The rank gradient is poorly identified. Check the stratum sizes.")
        residual = event*neg-other*pos
        step = np.linalg.solve(info,x.T@residual)
        if np.max(np.abs(step)) < 1e-11:
            break
        old = dev(b)
        for _ in range(45):
            proposal = b+step
            if dev(proposal) <= old+1e-13*(1+old):
                break
            step /= 2
        else:
            raise ValueError("The rank model could not find a stable step.")
        b = proposal
    else:
        raise ValueError("The rank model did not converge.")
    ends=np.array([[1.,-.5],[1.,.5]])
    low,high=ends@b
    if max(abs(low),abs(high))>30:
        raise ValueError("Extreme extrapolation at the rank boundaries. Check the grouping and sample sizes.")
    p0,p1=expit(low),expit(high)
    q0,q1=expit(-low),expit(-high)
    covariance=np.linalg.inv(info)
    def se(grad):
        return math.sqrt(max(0.,float(grad@covariance@grad)))
    diff=(p1-p0 if low+high<=0 else q0-q1)
    sd=se(p1*q1*ends[1]-p0*q0*ends[0])
    log_ratio=log_expit(high)-log_expit(low)
    sr=se(q1*ends[1]-q0*ends[0])
    if abs(log_ratio)+Z*sr>700:
        raise ValueError("The relative gradient interval exceeds the reportable range.")
    def boundary(label,k,eta):
        half=Z*se(ends[k])
        return [label,fmt(expit(eta)),fmt(expit(eta-half)),fmt(expit(eta+half))]
    return result("Slope and relative indices of inequality",
                  f"{len(rows)} groups, {n:,} observations. A grouped binomial logit model uses each group's "
                  "midpoint in the cumulative sample distribution. Intervals condition on group sizes.",
                  ["Measure","Estimate","95% low","95% high"],
                  [boundary("At rank 0",0,low),boundary("At rank 1",1,high),
                   ["SII (pp)",fmt(100*diff),fmt(100*(diff-Z*sd)),fmt(100*(diff+Z*sd))],
                   ["RII",fmt(math.exp(log_ratio)),fmt(math.exp(log_ratio-Z*sr)),fmt(math.exp(log_ratio+Z*sr))]],
                  "Rank 1 follows the final row. SII is the fitted high-minus-low difference in percentage points. "
                  "RII divides the two fitted probabilities. Both boundaries are extrapolated. "
                  "Use ordered contextual factors only. Never rank identities.")


def _equivalence(text):
    fields = _one_row(text,5)
    a,n,b,m = map(_count, fields[:4])
    _groups([(a,n),(b,m)])
    margin = _decimal(fields[4])
    if not Decimal(0)<margin<Decimal(1):
        raise ValueError("Specify an absolute equivalence margin strictly between 0 and 1.")
    # Compute Wilson distances directly. Subtracting nearly equal proportions
    # around 1 can otherwise change the decision when the event is recoded.
    with localcontext() as ctx:
        ctx.prec = 40
        # Preserve the 1.6.0 Windows/SciPy one-sided 95% critical value.
        # Re-evaluating this quantile in a native math library can change
        # the last printed decimal and hence a strict boundary comparison.
        z = Decimal("1.6448536269514722")
        def distances(y, total):
            denom = total + z*z
            centre_shift = z*z*(total-2*y)/(2*total*denom)
            half = z*(Decimal(y*(total-y))/total + z*z/4).sqrt()/denom
            return half-centre_shift, half+centre_shift
        la, ua = distances(a,n)
        lb, ub = distances(b,m)
        diff = Decimal(a*m-b*n)/(n*m)
        lo = diff-(la*la+ub*ub).sqrt()
        hi = diff+(ua*ua+lb*lb).sqrt()
        ctx.prec = 17
        lo,hi = +lo,+hi
    # Show enough precision for a close decision. Equality at either bound fails.
    lower,upper = lo.copy_negate()<margin, hi<margin
    return result("Equivalence of independent proportions",
                  "A minus B. The Newcombe hybrid Wilson interval has 90% two-sided coverage. "
                  "Each bound is a one-sided 95% limit. Equivalence requires both strict comparisons.",
                  ["Difference", "90% low", "90% high", "Margin", "Low > −margin", "High < margin", "Equivalent"],
                  [[fmt(diff),str(lo),str(hi),str(margin),"Yes" if lower else "No","Yes" if upper else "No",
                    "Yes" if lower and upper else "Not established"]],
                  "All values are fractions. Choose the margin before seeing results. "
                  "Failure to establish equivalence does not demonstrate a difference.")


def handle(action,d):
    if not isinstance(d,dict):
        raise ValueError("Supply a table.")
    text=d.get("text","")
    if action=="paired_rates":
        return _paired(text)
    if action=="agreement_limits":
        return _equivalence(text)
    if action not in ("trend","equity_index","clustered"):
        raise ValueError("Unknown survey procedure.")
    rows=matrix(text,2,minimum=5 if action=="clustered" else 3,numeric=False)
    if action!="clustered" and len(rows)>100:
        raise ValueError("Use at most 100 prespecified groups.")
    data=_groups([tuple(map(_count,r)) for r in rows])
    return {"clustered":_cluster,"trend":_trend,"equity_index":_equity}[action](data)
