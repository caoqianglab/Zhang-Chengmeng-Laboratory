"""Fixed-target standardization, scalar multiple imputation and matched binary outcomes."""
import math
from decimal import Decimal, localcontext
import numpy as np
from scipy import stats


def _counts(a):
    if np.any(a < 0) or np.any(a > 1e9) or np.any(a % 1):
        raise ValueError("Use whole counts between zero and one billion.")


def _standardize(text):
    from methods import matrix, fmt, result, Z, _decimal

    data = matrix(text, 5, minimum=2, integer_cols=(0,1,2,3))
    _counts(data[:, :4])
    a, n, b, m, w = data.T
    if np.any(a > n) or np.any(b > m):
        raise ValueError("Events cannot exceed the corresponding group total.")
    if min(a.min(), b.min(), (n-a).min(), (m-b).min()) < 5:
        raise ValueError("Results withheld. Each group in every stratum needs at least five events and five non-events. Review the stratification plan.")
    if np.any(w <= 0) or np.any(w < 1e-100):
        raise ValueError("Use positive target weights. Rescale very small weights.")
    # Proportional decimal weights (e.g. 0.1 and 0.3 for strata of 10
    # and 30) must give exactly zero change and zero variance.
    with localcontext() as ctx:
        ctx.prec=256
        decimals=[_decimal(row[4]) for row in matrix(text,5,numeric=False,minimum=2)]
        denom=sum(decimals)
        target=np.array([float(v/denom) for v in decimals])
    p, q = a/n, b/m
    va, vb = p*(1-p)/n, q*(1-q)/m
    raw_a, raw_b = n/n.sum(), m/m.sum()
    rows = []
    # Condition on stratum totals. The same estimates enter both contrasts.
    for label, u, v in (("Observed mix",raw_a,raw_b), ("Common target",target,target),
                        ("Target minus observed",target-raw_a,target-raw_b)):
        if label=="Observed mix":
            A,N,B,M=map(lambda z:int(z.sum()),(a,n,b,m))
            av,bv=A/N,B/M
            estimate=(A*M-B*N)/(N*M)
        elif label=="Common target":
            av,bv=math.fsum(u*p),math.fsum(v*q)
            estimate=math.fsum(share*((int(y)*int(l)-int(z)*int(k))/(int(k)*int(l)))
                               for share,y,k,z,l in zip(target,a,n,b,m))
        else:
            av,bv=math.fsum(u*(p-p[0])),math.fsum(v*(q-q[0]))
            estimate=av-bv
        se = math.sqrt((u*u)@va + (v*v)@vb)
        rows.append([label]+[fmt(100*x) for x in (av,bv,estimate,se,estimate-Z*se,estimate+Z*se)])
    return result(
        "Direct standardization",
        f"{len(w)} independent strata. Group A has {int(n.sum()):,} observations and B has {int(m.sum()):,}. "
        "Observed percentages use each group’s own mix. Standardized percentages use one normalized target. "
        "Differences, standard errors and normal 95% limits are in percentage points.",
        ["Weights","A","B","A − B","SE","95% low","95% high"], rows,
        "The final row measures the change under reweighting. Its variance accounts for the reuse of the same observations. "
        "Inference conditions on fixed stratum totals and target weights. Check overlap and the relevance of the chosen target.")


def _rubin(text):
    from methods import matrix, fmt, result, Z, _decimal

    estimates, errors = matrix(text, 2, minimum=2).T
    if np.any(errors < 1e-100):
        raise ValueError("Use a positive standard error in every row. Rescale values smaller than 10⁻¹⁰⁰.")
    m = len(estimates)
    # Center recorded decimal estimates before float conversion. Otherwise
    # closely spaced imputations can spuriously have no between-set variance.
    with localcontext() as ctx:
        ctx.prec=460
        source=[_decimal(row[0]) for row in matrix(text,2,numeric=False,minimum=2)]
        if any(v.copy_abs()>10**12 for v in source):
            raise ValueError("Use estimates with magnitude at most 10¹².")
        location=sum(source)/m
        qbar=float(location)
        spread=math.hypot(*(float(v-location) for v in source))
        between=spread**2/(m-1)
        if not between and min(source)!=max(source):
            raise ValueError("Rescale the imputed estimates to preserve their between-imputation variance.")
    within = float(np.mean(errors**2))
    added = (1+1/m)*between
    total = within+added
    se = math.sqrt(total)
    fraction = added/total
    df = (m-1)/(fraction*fraction) if fraction>1e-150 else math.inf
    half = se * (float(stats.t.ppf(.975,df)) if math.isfinite(df) else Z)
    center,lower,upper=map(fmt,[qbar,qbar-half,qbar+half])
    if len({center,lower,upper})!=3:
        with localcontext() as ctx:
            ctx.prec=180
            d=Decimal(str(half))
            precision=max(6,location.adjusted()-d.adjusted()+6)
            center,lower,upper=(format(v.normalize(),f".{precision}g")
                               for v in (location,location-d,location+d))
    rows = [
        ["Pooled estimate",center],
        ["Pooled standard error",fmt(se)],
        ["95% lower limit",lower],
        ["95% upper limit",upper],
        ["Within-imputation variance W",fmt(within)],
        ["Between-imputation variance B",fmt(between)],
        ["Added variance (1 + 1/m) B",fmt(added)],
        ["Total variance T",fmt(total)],
        ["Relative variance increase",fmt(added/within)],
        ["Added variance share (%)",fmt(100*fraction)],
        ["Rubin degrees of freedom",fmt(df) if math.isfinite(df) else "∞ (normal limit)"],
        ["Monte Carlo SE of pooled estimate",fmt(math.sqrt(between/m))],
    ]
    return result(
        "Rubin pooling",
        f"{m} completed datasets. Scalar estimate {center} with a 95% interval from {lower} to {upper}. "
        "Rubin’s large-sample degrees of freedom determine the t critical value. Zero added variance gives the normal limit.",
        ["Quantity","Value"], rows,
        "Supply the same estimand on the same scale from each proper imputation. The Monte Carlo SE reflects finite imputation draws. "
        "For small complete-data samples, use a finite-sample degrees-of-freedom correction in the analysis software.")


def _mcnemar(text):
    from methods import matrix, fmt, result

    data = matrix(text,4,integer_cols=(0,1,2,3))
    if len(data)!=1:
        raise ValueError("Enter one row containing the four paired counts.")
    _counts(data)
    nn, ny, yn, yy = map(int,data[0])
    n = nn+ny+yn+yy
    if not n:
        raise ValueError("At least one complete pair is required.")
    discordant = ny+yn
    if discordant:
        test=stats.binomtest(ny,discordant,.5,alternative="two-sided")
        p=fmt(test.pvalue) if test.pvalue>=1e-300 else "<1e-300"
        limits=test.proportion_ci(confidence_level=.95,method="exact")
        direction=fmt(100*ny/discordant)
        lo,hi=fmt(100*limits.low),fmt(100*limits.high)
    else:
        p="1"
        direction=lo=hi="No discordance"
    return result(
        "Paired binary change",
        f"Exact two-sided McNemar test on {discordant:,} discordant pairs out of {n:,} complete pairs. "
        "The null assigns probability 0.5 to each discordant direction.",
        ["Quantity","Value"],
        [["Complete pairs",n],
         ["Initial yes (%)",fmt(100*(yn+yy)/n)],
         ["Follow-up yes (%)",fmt(100*(ny+yy)/n)],
         ["Follow-up minus initial (pp)",fmt(100*(ny-yn)/n)],
         ["No to yes",ny],
         ["Yes to no",yn],
         ["Discordance (%)",fmt(100*discordant/n)],
         ["No to yes among discordant (%)",direction],
         ["Directional 95% lower (%)",lo],
         ["Directional 95% upper (%)",hi],
         ["Exact two-sided p",p]],
        "The Clopper–Pearson interval describes the no-to-yes share among discordant pairs. "
        "With no discordant pairs the shift is zero, the directional share is undefined and p is set to one. "
        "Review small counts before sharing. Use one independent pair per person.")


def handle(action,d):
    if not isinstance(d,dict):
        raise ValueError("Provide a data table.")
    fn={"standardize":_standardize,"rubin":_rubin,"mcnemar":_mcnemar}.get(action)
    if not fn:
        raise ValueError("Unknown analysis.")
    return fn(d.get("text",""))

