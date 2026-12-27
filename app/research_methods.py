"""Study-level synthesis and measurement tools. All inputs stay local."""
from decimal import Decimal, localcontext
import math
import numpy as np
from scipy import stats, optimize

from methods import matrix, _decimal, result, fmt, Z


def _p(value):
    if value < 1e-300:
        return '<1e-300'
    display = fmt(value)
    return repr(float(value)) if display == '0.05' else display


def _limits(a):
    if np.any((a != 0) & (np.abs(a) < 1e-90)):
        raise ValueError('Rescale measurements smaller than 10⁻⁹⁰ before analysis.')


def _translated(text, cols, indices, minimum, maximum):
    """Subtract exact decimal reference values before floating-point conversion."""
    a = matrix(text, cols, minimum=minimum)
    if len(a) > maximum:
        raise ValueError(f'Use at most {maximum:,} rows for this method.')
    _limits(a)
    rows = matrix(text, cols, numeric=False, minimum=minimum)
    ref = []
    with localcontext() as ctx:
        ctx.prec = 160
        for j in indices:
            x = _decimal(rows[0][j])
            ref.append(x)
            for i, r in enumerate(rows):
                v = _decimal(r[j]) - x
                if v and v.adjusted() < -90:
                    raise ValueError('Rescale small differences before analysis.')
                a[i, j] = float(v)
    return a, ref


def _regression(text):
    a, ref = _translated(text, 3, [0, 2], 10, 5000)
    y, se, x = a.T
    if np.any(se <= 0):
        raise ValueError('Each study needs a positive sampling standard error.')
    k = len(a)
    df = k - 2
    x0 = math.fsum(x) / k
    u = x - x0
    span = max(abs(u))
    if not span:
        raise ValueError('The moderator needs at least two distinct values.')
    u = u / span
    scale = max(np.max(abs(y)), np.max(se))
    if np.min(se) < scale * 1e-11:
        raise ValueError('The sampling errors differ too much from the effect scale for stable fitting.')
    y = y / scale
    variances = np.square(se / scale)

    def fit(v):
        # Weighted centering avoids a nearly singular normal-equations inverse.
        w = 1 / (variances + v)
        sw = np.sum(w)
        centre = (w @ u) / sw
        delta = u - centre
        ss = (w * delta) @ delta
        mean = (w @ y) / sw
        slope = (w * delta) @ (y - mean) / ss
        resid = (y - mean) - slope * delta
        q = (w * resid) @ resid
        # Twice the restricted negative log likelihood up to constants.
        likelihood = np.log(variances + v).sum() + math.log(sw) + math.log(ss) + q
        return likelihood, mean - slope * centre, slope, q, 1/sw + centre**2/ss, 1/ss

    fixed = fit(0.)
    # Search all detected interior minima and the zero-variance boundary.
    grid = np.linspace(math.log(float(min(variances))) - 18, math.log(8.), 160)
    def objective(logv):
        return fit(math.exp(logv))[0]
    vals = [objective(t) for t in grid]
    opt = (fixed[0], 0.)
    for j in range(1, len(grid)-1):
        if vals[j] <= vals[j-1] and vals[j] < vals[j+1]:
            fitted = optimize.minimize_scalar(objective, bounds=(grid[j-1],grid[j+1]),
                                              method='bounded', options={'xatol': 1e-11})
            if fitted.success and fitted.fun < opt[0] - 1e-11:
                opt = (fitted.fun, math.exp(fitted.x))
    tau2 = opt[1] * scale**2
    _, intercept, slope, q, var_a, var_b = fit(opt[1])
    inflation = max(1., q/df)
    critical = stats.t.ppf(.975, df)
    rows = []
    with localcontext() as ctx:
        ctx.prec = 160
        location = float(ref[1] + Decimal(str(x0)))
        target = float(ref[0] + Decimal(str(intercept*scale)))
    for name, estimate, error in (
        ('Effect at mean moderator', target, math.sqrt(inflation * var_a)*scale),
        ('Moderator slope', slope*scale/span, math.sqrt(inflation * var_b)*scale/span)
    ):
        p = 2*stats.t.sf(abs(estimate/error), df)
        rows.append([name,fmt(estimate),fmt(error),fmt(estimate-critical*error),
                     fmt(estimate+critical*error),_p(p)])
    return result('Random-effects meta-regression',
                  f'{k} studies. REML residual τ² = {fmt(tau2)}. Moderator mean = {fmt(location)}. '
                  f'Modified Knapp–Hartung factor = {fmt(inflation)}, t with {df} df. '
                  f'Residual Q at τ² = 0 is {fmt(fixed[3])} (p = {_p(stats.chi2.sf(fixed[3],df))}).',
                  ['Term','Estimate','SE','Lower 95%','Upper 95%','Two-sided p'], rows,
                  'Each row represents one independent study on a common effect scale. '
                  'The slope describes a one-unit contrast across studies. Study-level associations '
                  'cannot identify individual effects. Check influential studies and overlapping samples.',
                  metrics=dict(tau2=float(tau2),df=df,inflation=float(inflation),
                               slope=float(slope*scale/span),q=float(fixed[3])))


def _prediction(text):
    a = matrix(text, 4, integer_cols=(3,))
    if len(a) > 500:
        raise ValueError('Use at most 500 scenarios.')
    _limits(a)
    rows = []
    for i, (mu, se, tau, k) in enumerate(a,1):
        if se <= 0 or tau < 0 or k < 3:
            raise ValueError('Use a positive log-scale SE, nonnegative τ and at least three independent studies.')
        mean = stats.t.ppf(.975, k-1)*se
        pred = stats.t.ppf(.975, k-2)*math.hypot(tau,se)
        if abs(mu) + max(mean,pred) > 700:
            raise ValueError('The interval exceeds the ratio scale. Check the natural log, SE, τ and study count.')
        values = [mu,mu-mean,mu+mean,mu-pred,mu+pred]
        rows.append([i,int(k),fmt(tau),*[fmt(math.exp(t)) for t in values]])
    return result('Prediction intervals for ratios',
                  'Pooled natural log ratios and standard errors transformed back to ratios. '
                  'The mean uses t with k − 1 df. The predicted true effect uses t with k − 2 df and √(SE² + τ²).',
                  ['Scenario','Studies','τ','Ratio','Mean low','Mean high','PI low','PI high'],rows,
                  'Both intervals are 95%. Enter τ as a log-scale standard deviation. The prediction '
                  'interval concerns a comparable new setting. It excludes the sampling error of a new estimate. '
                  'With few studies, treat the interval as a sensitivity calculation.')


def _paired(text):
    a = matrix(text, 7, integer_cols=(0,))
    if len(a) != 1:
        raise ValueError('Use one row of summary statistics for a single paired sample.')
    _limits(a)
    n, _, s1, _, s2, _, margin = a[0]
    raw = matrix(text, 7, numeric=False)[0]
    with localcontext() as ctx:
        ctx.prec = 160
        corr = _decimal(raw[5])
        if n < 5 or min(s1,s2,margin) <= 0 or abs(corr) > 1:
            raise ValueError('Use at least five pairs, positive SDs and margin, and a correlation from −1 to 1.')
        delta = _decimal(raw[3]) - _decimal(raw[1])
        bound = _decimal(raw[6])
        gap = _decimal(raw[2]) - _decimal(raw[4])
        sd = math.hypot(float(gap),math.sqrt(float(2*(1-corr)*_decimal(raw[2])*_decimal(raw[4]))))
        if sd < 1e-90:
            raise ValueError('The paired difference has zero or negligible variation. Check the SDs and correlation.')
        se = sd/math.sqrt(n)
        left = float(delta+bound)/se
        right = float(bound-delta)/se
        tcrit = stats.t.ppf(.95,n-1)
        half = Decimal(str(tcrit*se))
        lo, hi = delta-half, delta+half
        def endpoint(value):
            # Keep a close interval and its prespecified margin distinguishable.
            if abs(Decimal(fmt(value))) == Decimal(fmt(margin)):
                return str(value)
            return fmt(value)
    change = float(delta)
    lower = stats.t.sf(left,n-1)
    upper = stats.t.sf(right,n-1)
    decision = 'Equivalence supported' if lo > bound.copy_negate() and hi < bound else 'Equivalence not established'
    return result('Paired equivalence test',
                  f'{int(n)} complete pairs. SD of change = {fmt(sd)}. Limits ±{bound}. '
                  f'{decision} by two one-sided t tests at α = 0.05.',
                  ['Contrast','Change','SE','Lower 90%','Upper 90%','Lower test p','Upper test p'],
                  [['After − before',fmt(change),fmt(se),endpoint(lo),endpoint(hi),_p(lower),_p(upper)]],
                  'Use means, sample SDs and correlation from the same people. Prespecify the acceptable '
                  'change in original units. Both one-sided tests must pass. Inspect the distribution '
                  'of paired differences before relying on the t approximation.')


def _icc_values(cube, offsets):
    """Target-by-rater matrices with fixed column offsets removed."""
    _, n, k = cube.shape
    persons = cube.mean(axis=2,keepdims=True)
    raters = cube.mean(axis=1,keepdims=True)
    grand = persons.mean(axis=1,keepdims=True)
    msr = k * np.square(persons-grand).sum(axis=(1,2))/(n-1)
    # Column offsets affect absolute agreement but cancel from both the
    # target and residual contrasts. Restore them only for the rater term.
    rater_means = raters + offsets
    msc = n * np.square(rater_means-rater_means.mean(axis=2,keepdims=True)).sum(axis=(1,2))/(k-1)
    mse = np.square(cube-persons-raters+grand).sum(axis=(1,2))/((n-1)*(k-1))
    error = (msc-mse)/n
    denom = np.stack([msr+(k-1)*mse+k*error,msr+(k-1)*mse,msr+error,msr],axis=1)
    valid = denom > 1e-13*np.maximum(msr,mse)[:,None]
    # A resample of identical profiles has no information about target
    # variability, even when the raters have distinct means.
    valid &= np.any(cube != cube[:, :1, :], axis=(1,2))[:,None]
    return np.divide((msr-mse)[:,None],denom,out=np.full_like(denom,np.nan),where=valid)


def _icc(text):
    raw = matrix(text, minimum=10)
    n,k = raw.shape
    if not 2 <= k <= 12 or n > 5000:
        raise ValueError('Supply 10–5,000 independent rows and 2–12 numeric rater columns.')
    _limits(raw)
    rows = matrix(text,numeric=False)
    with localcontext() as ctx:
        ctx.prec = 160
        anchors = list(map(_decimal,rows[0]))
        offsets = np.array([float(c-anchors[0]) for c in anchors])
        x = np.array([[float(_decimal(c)-base) for c,base in zip(row,anchors)] for row in rows])
    scale = np.max(abs(x))
    if not scale:
        raise ValueError('Every target has the same ratings. Between-target variation is required.')
    if scale < 1e-90:
        raise ValueError('Rescale the within-rater differences before comparing targets.')
    x /= scale
    offsets /= scale
    values = _icc_values(x[None,:,:], offsets)[0]
    rng = np.random.default_rng(11703)
    boot = np.vstack([_icc_values(x[rng.integers(0,n,size=(20,n))],offsets) for _ in range(100)])
    out = []
    for j,label in enumerate(('ICC(A,1)','ICC(C,1)','ICC(A,k)','ICC(C,k)')):
        valid = boot[np.isfinite(boot[:,j]),j]
        interval = ['—','—']
        if len(valid) >= 1800 and np.isfinite(values[j]):
            interval = [fmt(z) for z in np.quantile(valid,[.025,.975])]
        estimate = fmt(values[j]) if np.isfinite(values[j]) else '—'
        out.append([label,estimate,*interval,len(valid)])
    return result('Two-way intraclass correlation',
                  f'{n} targets rated by the same {k} raters. A denotes absolute agreement and C consistency. '
                  '1 denotes a single rating and k the mean across raters. Intervals use 2,000 whole-row bootstrap draws.',
                  ['Form','ICC','Lower 95%','Upper 95%','Valid draws'],out,
                  'Rater columns stay fixed during resampling. Report the intended rater population and '
                  'whether decisions use one rating or their mean. Negative estimates are retained. '
                  'A dash indicates an undefined estimate or fewer than 1,800 valid draws.')


def _auc(text):
    a = matrix(text, 2, minimum=10, integer_cols=(0,))
    if not np.isin(a[:,0],[0,1]).all():
        raise ValueError('Code the event as 0 or 1. Use a continuous measurement as the second column.')
    y = a[:,0].astype(bool)
    m = int(y.sum())
    n = len(y)-m
    if min(m,n)<5:
        raise ValueError('Include at least five events and five non-events.')
    # Rank original decimals to keep ties exact even with a large common offset.
    rows = matrix(text,2,numeric=False)
    scores = [_decimal(row[1]) for row in rows]
    ranks = {v:j for j,v in enumerate(sorted(set(scores)))}
    if len(ranks)<2:
        raise ValueError('The score is constant. Use a measurement with at least two distinct values.')
    code = np.array([ranks[s] for s in scores])
    pos = np.sort(code[y])
    neg = np.sort(code[~y])
    def midrank(sorted_values, targets):
        return (np.searchsorted(sorted_values,targets,'left') +
                np.searchsorted(sorted_values,targets,'right'))/(2*len(sorted_values))
    v1 = midrank(neg,pos)
    v0 = 1-midrank(pos,neg)
    auc = float(v1.mean())
    se = math.sqrt(v1.var(ddof=1)/m + v0.var(ddof=1)/n)
    limits = ['—','—'] if se==0 else [fmt(max(0.,auc-Z*se)),fmt(min(1.,auc+Z*se))]
    out = [['AUC',fmt(auc),fmt(se),*limits]]
    tp = np.r_[0,np.cumsum(np.bincount(pos,minlength=len(ranks))[::-1])]
    fp = np.r_[0,np.cumsum(np.bincount(neg,minlength=len(ranks))[::-1])]
    for percent in (0,5,10,20,50,100):
        out.append([f'TPR at FPR ≤ {percent}%',fmt(max(tp[100*fp<=percent*n])/m),'—','—','—'])
    return result('ROC discrimination',
                  f'{m} events and {n} non-events. Higher scores indicate the event. Pairwise ranking gives '
                  'half credit for ties. DeLong variance with a normal interval clipped to [0, 1].',
                  ['Measure','Estimate','SE','Lower 95%','Upper 95%'],out,
                  'Each ROC row gives the largest observed true-positive rate under the false-positive '
                  'rate cap, without splitting ties. ROC points are descriptive. A zero estimated variance '
                  'leaves the interval undefined. Use independent observations and held-out scores. Do not '
                  'predict personal identities or infer clinical decisions from this summary.')


def handle(action,d):
    methods = dict(meta_regression=_regression,prediction_interval=_prediction,
                   paired_tost=_paired,reliability_icc=_icc,auc=_auc)
    if not isinstance(d,dict) or action not in methods:
        raise ValueError('Choose a supported method and supply a data table.')
    return methods[action](d.get('text',''))

