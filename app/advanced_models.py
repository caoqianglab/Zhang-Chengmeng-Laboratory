"""Independent-observation models and two-sample tools for Zhang Chengmeng's Laboratory.

Inputs use the shared methods parser. The returned summaries contain no
participant-level predictions, identifiers or residuals.
"""
from __future__ import annotations

from itertools import combinations
import math
from decimal import localcontext

import numpy as np
from scipy import stats
from scipy.optimize import linprog
from scipy.special import expit, poch

from methods import Z, _decimal, fmt, matrix, result


def _prob(x):
    """Distinguish a numerically vanishing tail probability from an exact zero."""
    if not math.isfinite(x) or not 0 <= x <= 1:
        raise ValueError("The probability could not be calculated reliably. Check the inputs.")
    return fmt(x) if x >= 1e-300 else "<1e-300"


def _design(text):
    raw = matrix(text, minimum=2, integer_cols=(0,))
    n, cols = raw.shape
    p = cols - 1
    if not 1 <= p <= 12:
        raise ValueError("Use one outcome followed by 1–12 numeric predictors. The intercept is automatic.")
    y = raw[:, 0]
    if not np.all((y == 0) | (y == 1)):
        raise ValueError("Code the first column as 0 or 1. Remove headers and incomplete rows.")
    ne = int(y.sum())
    if min(ne, n - ne) < 10*p:
        raise ValueError("This tool requires at least ten events and ten non-events per predictor.")
    raw_x = raw[:, 1:]
    for j, col in enumerate(raw_x.T, 1):
        levels = np.unique(col)
        if len(levels) == 1:
            raise ValueError(f"X{j} is constant. Remove it and any manually entered intercept.")
        if len(levels) == 2:
            if any(np.count_nonzero((col == level) & (y == r)) < 5
                   for level in levels for r in (0, 1)):
                raise ValueError(f"X{j} has a sparse binary cell. At each level require at least five rows for each outcome.")
    # Moving the origin before computing moments keeps large offsets out of
    # the fit. The user-facing effects retain the recorded measurement units.
    shifted = raw_x - raw_x[0]
    spread = np.max(np.abs(shifted), axis=0)
    if np.any(spread < 1e-100):
        raise ValueError("Rescale predictors with very small numeric ranges.")
    scale = shifted.std(axis=0)
    x = np.column_stack((np.ones(n), (shifted - shifted.mean(axis=0)) / scale))
    if not np.isfinite(x).all() or np.linalg.cond(x) >= 1e6:
        raise ValueError("Predictors are redundant or nearly collinear. Remove redundant columns and check indicator coding.")
    return x, y, scale


def _check_separation(x, y, poisson):
    """Check recession directions for a full-rank canonical GLM design.

    Logistic scores must be nonnegative for events and nonpositive for
    non-events. Poisson scores must be zero for events. Under the box
    constraints any separating direction can be scaled to a feasible one.
    """
    if poisson:
        if np.linalg.matrix_rank(x[y == 1]) == x.shape[1]:
            return
        sign_design = -x[y == 0]
        equalities = x[y == 1]
        rhs = np.zeros(len(equalities))
    else:
        sign_design = (2*y[:, None]-1)*x
        equalities = rhs = None
    # Remove identical constraints for categorical designs with many repeats.
    if len(sign_design) > 1000:
        sign_design = np.unique(sign_design, axis=0)
    solution = linprog(-sign_design.mean(axis=0),
                       A_ub=-sign_design, b_ub=np.zeros(len(sign_design)),
                       A_eq=equalities, b_eq=rhs, bounds=(-1, 1), method="highs",
                       options={"time_limit": 8., "primal_feasibility_tolerance": 1e-9,
                                "dual_feasibility_tolerance": 1e-9})
    if not solution.success:
        raise ValueError("The separation check could not be completed. Inspect predictor scales and sparsity.")
    if -solution.fun > 1e-8 or np.max(sign_design @ solution.x) > 1e-6:
        if poisson:
            raise ValueError("The Poisson score has a separation direction. A finite fit is unavailable.")
        raise ValueError("Complete or quasi-complete separation detected. Review overlap or use a penalized method.")


def _fit(x, y, poisson):
    """Damped Newton iteration with stable scores and a descent check."""
    beta = np.zeros(x.shape[1])
    beta[0] = math.log(y.mean()) if poisson else math.log(y.mean()/(1-y.mean()))
    sign = 2*y - 1

    def loss(eta):
        if poisson:
            if np.max(eta) > 40:
                return math.inf
            return float(np.sum(np.exp(eta) - y*eta))
        return float(np.logaddexp(0., -sign*eta).sum())

    for iteration in range(1, 81):
        eta = x @ beta
        if poisson:
            mu = np.exp(eta)
            weights = mu
            residual = y-mu
        else:
            mu = expit(eta)
            weights = mu*expit(-eta)
            residual = sign*expit(-sign*eta)
        score = x.T @ residual
        info = x.T @ (weights[:, None]*x)
        if np.linalg.cond(info) >= 1e12:
            raise ValueError("Unstable information matrix. Inspect separation, sparse levels and redundant predictors.")
        delta = np.linalg.solve(info, score)
        if np.max(np.abs(delta)) <= 1e-10 and np.max(np.abs(score))/len(y) <= 1e-10:
            break
        before = loss(eta)
        step = 1.
        for _ in range(30):
            candidate = beta + step*delta
            if loss(x @ candidate) <= before - .0001*step*float(score @ delta) + 1e-13*(1+abs(before)):
                beta = candidate
                break
            step *= .5
        else:
            raise ValueError("Could not find a stable model update. Check overlap and predictor coding.")
    else:
        raise ValueError("The model did not converge after 80 iterations. Check for sparse predictor combinations.")
    bread = np.linalg.solve(info, np.eye(len(beta)))
    leverage = weights * np.einsum("ij,ij->i", x @ bread, x)
    if np.max(leverage) >= 1-1e-8:
        raise ValueError("An observation has unit leverage. Reconsider sparse or redundant predictors.")
    if poisson:
        # Independent-observation HC0 sandwich, one score contribution per row.
        influence = (x @ bread) * residual[:, None]
        covariance = influence.T @ influence
    else:
        covariance = bread
    if not np.all(np.isfinite(covariance)) or np.any(np.diag(covariance) <= 0):
        raise ValueError("The coefficient variance could not be estimated. Check variation within predictor levels.")
    return beta, np.sqrt(np.diag(covariance)), iteration, float(leverage.max()), mu


def _binary(text, poisson):
    x, y, scale = _design(text)
    _check_separation(x, y, poisson)
    beta, se, iterations, leverage, mu = _fit(x, y, poisson)
    rows = []
    for j, (b, error) in enumerate(zip(beta[1:]/scale, se[1:]/scale), 1):
        l, h = b - Z*error, b + Z*error
        if max(abs(l), abs(h)) > 690 or not all(math.isfinite(z) for z in (l, b, h, error)):
            raise ValueError(f"Rescale X{j} to obtain a representable ratio interval. Check near-separation.")
        rows.append([f"X{j}", fmt(b), fmt(error), fmt(math.exp(b)), fmt(math.exp(l)),
                     fmt(math.exp(h)), _prob(2*stats.norm.sf(abs(b/error)))])
    if poisson:
        title = "Modified Poisson regression"
        effect = "Prevalence ratio"
        description = "Log link with an independent-row HC0 sandwich covariance."
        note = "Ratios compare adjusted prevalences for a one-unit increase at fixed values of the remaining predictors."
        if np.any(mu > 1+1e-9):
            note += " At least one fitted mean exceeds one. Review the log-linear specification before interpreting these ratios."
    else:
        title = "Binary logistic regression"
        effect = "Odds ratio"
        description = "Logit link with inverse-information standard errors."
        note = "Ratios compare adjusted odds for a one-unit increase at fixed values of the remaining predictors."
    description += (f" {len(y):,} independent observations, {int(y.sum()):,} events and {len(scale)} predictor{'s' if len(scale)!=1 else ''}. "
                    f"Converged in {iterations} iterations. Maximum leverage {fmt(leverage)}. "
                    "Predictor order follows the input. The model includes an intercept. The table reports slopes, "
                    "two-sided Wald p-values and 95% intervals for exponentiated slopes.")
    note += (" Review outcome coding, overlap and the meaning of each unit. For a binary contrast use 0 and 1. "
             "Account for clustered observations separately.")
    return result(title, description,
                  ["Predictor", "Coefficient", "HC0 SE" if poisson else "SE", effect,
                   "95% low", "95% high", "Wald p"], rows, note)


def _welch(text):
    data = matrix(text, cols=3, minimum=2, integer_cols=(2,))
    if len(data) != 2:
        raise ValueError("Supply two rows in order, A and B, each containing mean, sample SD and sample size.")
    (ma, sa, n), (mb, sb, m) = data
    if min(n, m) < 2:
        raise ValueError("Each group needs at least two independent observations.")
    if min(sa, sb) < 1e-100:
        raise ValueError("Use positive sample standard deviations. Rescale very small values.")
    va, vb = sa**2/n, sb**2/m
    se = math.sqrt(va+vb)
    a, b = va/(va+vb), vb/(va+vb)
    df = 1/(a*a/(n-1) + b*b/(m-1))
    # A small between-group difference can disappear when means with large
    # common offsets are separately converted to floating point.
    raw = matrix(text, cols=3, numeric=False, minimum=2)
    with localcontext() as ctx:
        ctx.prec=160
        av,bv=(_decimal(row[0]) for row in raw)
        if max(abs(av),abs(bv))>10**12:
            raise ValueError("Use means with magnitude at most 10¹².")
        diff=float(av-bv)
    half = stats.t.ppf(.975,df)*se
    t_stat = diff/se
    p = _prob(2*stats.t.sf(abs(t_stat),df))
    pooled_df = n+m-2
    pooled_sd = math.sqrt(((n-1)*sa*sa+(m-1)*sb*sb)/pooled_df)
    d = diff/pooled_sd
    # Rising factorial (v-1)/2 to order 1/2 is the exact gamma ratio.
    j = float(poch((pooled_df-1)/2,.5))/math.sqrt(pooled_df/2)
    g = j*d
    return result(
        "Welch difference and Hedges g",
        f"A (n = {int(n):,}) minus B (n = {int(m):,}). Welch t = {fmt(t_stat)}, "
        f"Satterthwaite df = {fmt(df)}. The raw difference uses a two-sided 95% t interval. "
        f"The small-sample correction uses {int(pooled_df):,} pooled degrees of freedom.",
        ["Measure","Estimate","SE","95% low","95% high","Two-sided p"],
        [["Mean difference",fmt(diff),fmt(se),fmt(diff-half),fmt(diff+half),p],
         ["Hedges g",fmt(g),"","","",""],
         ["Cohen d",fmt(d),"","","",""],
         ["Correction J",fmt(j),"","","",""],
         ["Pooled SD",fmt(pooled_sd),"","","",""]],
        "Use independent groups and the same outcome units. Welch inference allows unequal variances. "
        "Hedges g uses the pooled within-group SD and an exact gamma-ratio correction. "
        "Its usual bias correction assumes a common population SD. Review small groups before sharing.")


def _rank_sum(text):
    records = matrix(text, cols=2, numeric=False, minimum=10)
    first, second = [], []
    for name, raw in records:
        if name.upper() not in ("A","B"):
            raise ValueError("Use group A or B in column one and the numeric response in column two.")
        value = _decimal(raw)
        if value.copy_abs() > 10**12:
            raise ValueError("Use values with magnitude at most 10¹².")
        (first if name.upper()=="A" else second).append(value)
    n, m = len(first), len(second)
    if min(n, m) < 5:
        raise ValueError("Use two independent samples with at least five observations per group.")
    # Order decimal values before converting to ranks to preserve close ties.
    levels = sorted(set(first+second))
    if len(levels)==1:
        raise ValueError("All responses are equal. No rank variation is available.")
    key = {v:i for i,v in enumerate(levels)}
    codes = np.array([key[v] for v in first+second],dtype=np.int64)
    ranks2 = np.rint(2*stats.rankdata(codes,method="average")).astype(np.int64)
    u = (int(ranks2[:n].sum())-n*(n+1))/2
    probability = u/(n*m)
    count = math.comb(n+m,min(n,m))
    if count <= 100000:
        # Enumerate label allocations, preserving tied responses as distinct observations.
        size = min(n,m)
        deviation = int(abs(2*u-n*m))
        expected = size*(n+m+1)
        tail = sum(abs(sum(draw)-expected) >= deviation
                   for draw in combinations(ranks2.tolist(),size))
        p = tail/count
        method = f"Exact two-sided allocation test over {count:,} assignments, including ties. Extremeness uses absolute distance from the null mean."
    else:
        test = stats.mannwhitneyu(codes[:n],codes[n:],alternative="two-sided",
                                  method="asymptotic",use_continuity=True)
        p = float(test.pvalue)
        method = "Two-sided normal approximation with tie and continuity corrections."
    ties = int(np.bincount(codes[:n],minlength=len(key)) @ np.bincount(codes[n:],minlength=len(key)))
    return result(
        "Independent rank-sum comparison",
        f"A (n = {n:,}) and B (n = {m:,}). {method}",
        ["Quantity","Value"],
        [["Mann–Whitney U for A", int(u) if u.is_integer() else f"{u:.1f}"],
         ["Two-sided p",_prob(p)],
         ["A above B, half credit for ties",fmt(probability)],
         ["Rank-biserial correlation",fmt(2*probability-1)],
         ["Tied cross-group pairs (%)",fmt(100*ties/(n*m))]],
        "The probability compares one draw from each group. A positive rank-biserial correlation favors higher values in A. "
        "The test assumes independent observations and exchangeable labels under the null. "
        "A median-shift interpretation additionally needs similarly shaped distributions.")


def handle(action,d):
    if not isinstance(d,dict):
        raise ValueError("Provide a header-free data table.")
    text=d.get("text","")
    try:
        with np.errstate(over="raise",divide="raise",invalid="raise",under="ignore"):
            if action in ("logistic","modified_poisson"):
                return _binary(text,action=="modified_poisson")
            if action=="welch":
                return _welch(text)
            if action=="rank_sum":
                return _rank_sum(text)
    except (ArithmeticError,np.linalg.LinAlgError):
        raise ValueError("The model is numerically unstable. Review predictor scales, sparse cells and overlap.") from None
    raise ValueError("Unknown analysis.")

