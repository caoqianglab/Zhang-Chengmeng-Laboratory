"""Item-level agreement for ordinal instruments and nominal coding exercises."""
from collections import Counter
from decimal import Decimal, InvalidOperation
import numpy as np
from methods import matrix, result, fmt

_DRAWS = 1000
_SEED = 28413


def _integer(value, message):
    if not isinstance(value,(str,int,float)) or isinstance(value,bool) or '_' in str(value) or len(str(value))>128:
        raise ValueError(message)
    try:
        x = Decimal(str(value).strip())
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(message) from None
    if not x.is_finite() or not -10000 <= x <= 10000 or x != x.to_integral_value():
        raise ValueError(message)
    return int(x)


def _bootstrap(n, estimate, width):
    """Each draw samples entire rating vectors together, with replacement."""
    rng = np.random.default_rng(_SEED)
    draws = []
    for _ in range(_DRAWS):
        value = estimate(rng.integers(n, size=n))
        if value is not None:
            draws.append(value)
    if len(draws) < .9 * _DRAWS:
        return len(draws), [('Unstable', 'Unstable')] * width
    quantiles = np.quantile(draws, [.025, .975], axis=0).T
    return len(draws), [(fmt(low), fmt(high)) for low, high in quantiles]


def _interval_note(count):
    note = (f'Item bootstrap, seed {_SEED}. {count}/{_DRAWS} valid draws. '
            'Percentile 95% intervals resample whole items and keep raters fixed.')
    if count < _DRAWS:
        note += ' Draws with zero expected disagreement are undefined.'
    if count < .9 * _DRAWS:
        note += ' Fewer than 90% valid draws. Interval withheld.'
    return note


def _weighted(a, b, width):
    """Distance-based kappa. Include empty rating levels on the declared scale."""
    n = len(a)
    gap = np.abs(a - b)
    # A gap of size d crosses exactly d cutpoints. Compute the sum over
    # all n² independent combinations of the two observed rating margins.
    ca = np.bincount(a, minlength=width + 1).cumsum()[:-1]
    cb = np.bincount(b, minlength=width + 1).cumsum()[:-1]
    absolute = int(np.sum(ca*(n-cb) + cb*(n-ca)))
    if not absolute:
        return None
    square = n*int(np.sum(a*a + b*b)) - 2*int(a.sum())*int(b.sum())
    obs = (int(gap.sum())/(n*width), int(np.sum(gap*gap))/(n*width**2))
    exp = (absolute/(n*n*width), square/(n*n*width**2))
    return tuple((1-o/e, o, e) for o, e in zip(obs, exp))


def _ordinal(d):
    err = 'Set two integer scale endpoints between −10,000 and 10,000.'
    lo = _integer(d.get('min_score'), err)
    hi = _integer(d.get('max_score'), err)
    width = hi - lo
    if not 1 <= width <= 100:
        raise ValueError('Use ascending endpoints spanning 1 to 100 steps.')
    raw = matrix(d.get('text'), cols=2, numeric=False, minimum=5)
    err = 'Use two complete integer ratings per item within the declared scale. Omit headers.'
    x = np.array([[_integer(v, err) for v in row] for row in raw], dtype=np.int64)
    if (x < lo).any() or (x > hi).any():
        raise ValueError(err)
    a, b = (x-lo).T
    base = _weighted(a, b, width)
    if base is None:
        raise ValueError('One shared constant score. Expected disagreement is zero and κ is undefined.')

    def estimate(idx):
        values = _weighted(a[idx], b[idx], width)
        return None if values is None else (values[0][0], values[1][0])

    good, limits = _bootstrap(len(a), estimate, 2)
    table = [[label, fmt(k), *ci, fmt(observed), fmt(expected)]
             for label, (k, observed, expected), ci in zip(('Linear', 'Quadratic'), base, limits)]
    caution = ('Use common ordered instrument scores with equally spaced steps. Never rank identity '
               'labels. Independent items are required. Disagreements use the score gap divided by '
               'the scale span or its square.')
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        caution += ' At least one rater used a constant score. Inspect variation before interpretation.'
    return result('Ordinal agreement · weighted Cohen’s κ',
                  f'{len(a)} paired items on {lo} to {hi}. Exact agreement {np.mean(a == b):.1%}. '
                  + _interval_note(good),
                  ['Weights', 'κ', '95% low', '95% high', 'Observed disagreement', 'Expected disagreement'],
                  table, caution)


def _nominal(d):
    raw = matrix(d.get('text'), numeric=False, minimum=5)
    coders = len(raw[0])
    raw = [row for row in raw if any(row)]
    if not 2 <= coders <= 60 or coders * len(raw) > 500000:
        raise ValueError('Use 2 to 60 coder columns and at most 500,000 cells.')
    # Item mismatch contributions count ordered unlike pairs divided by m−1.
    # Retaining every pairable rating exactly once also supplies the chance margins.
    ids, values, items, losses = {}, [], [], []
    networks = []
    for row in raw:
        active = {i for i, label in enumerate(row) if label}
        m = len(active)
        if m < 2:
            continue
        others = []
        for existing in networks:
            if active & existing:
                active |= existing
            else:
                others.append(existing)
        networks = others + [active]
        counts = Counter(label for label in row if label)
        for label, n in counts.items():
            values.extend([ids.setdefault(label, len(ids))] * n)
            items.extend([len(losses)] * n)
        losses.append((m*m - sum(c*c for c in counts.values()))/(m-1))
    n = len(losses)
    if n < 5:
        raise ValueError('Provide five or more items each rated by at least two coders. Leave missing ratings blank.')
    if len(ids) < 2:
        raise ValueError('One category across pairable ratings. Expected disagreement is zero and α is undefined.')
    losses = np.asarray(losses, dtype=float)
    values = np.asarray(values, dtype=np.int64)
    items = np.asarray(items, dtype=np.int64)

    def components(weights):
        pooled = np.bincount(values, weights=weights[items])
        total = int(pooled.sum())
        unequal = total*total - int(np.sum(pooled*pooled))
        if not unequal:
            return None
        obs = float(np.sum(losses * weights)) / total
        exp = unequal/(total*(total-1))
        return 1 - obs/exp, obs, exp

    alpha, observed, expected = components(np.ones(n, dtype=np.int64))

    def estimate(idx):
        value = components(np.bincount(idx, minlength=n))
        return None if value is None else (value[0],)

    good, limits = _bootstrap(n, estimate, 1)
    effective = sum(map(len, networks))
    caution = ('One nominal judgment per coder per item. Blanks indicate missing ratings. '
               'Only ratings with a partner enter either disagreement calculation. '
               'Assess independent sampling of items and patterns of coder availability.')
    if len(networks) > 1:
        caution += ' Some groups of coders have no overlapping items. Examine the coding design.'
    if effective < coders:
        caution += ' Some coder columns have no pairable ratings.'
    return result('Multi-rater agreement · nominal Krippendorff’s α',
                  f'{n} items with at least two ratings. Omitted {len(raw)-n} singleton rows. '
                  f'{effective} contributing coders across {coders} columns. '
                  f'{len(values)} pairable ratings. ' + _interval_note(good),
                  ['Metric', 'α', '95% low', '95% high', 'Observed disagreement', 'Expected disagreement'],
                  [['Nominal', fmt(alpha), *limits[0], fmt(observed), fmt(expected)]], caution)


def handle(action, d):
    if not isinstance(d, dict):
        raise ValueError('Provide a table of ratings.')
    if action == 'ordinal':
        return _ordinal(d)
    if action == 'multi_rater':
        return _nominal(d)
    raise ValueError('Unknown agreement analysis.')

