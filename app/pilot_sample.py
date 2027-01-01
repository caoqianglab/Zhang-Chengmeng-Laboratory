"""Draw from a named finite set of fictional profiles, never a population estimator."""
import random
from collections import Counter, defaultdict, deque
from fractions import Fraction

_ORIGINAL = ('group', 'ageBand', 'region', 'setting', 'support', 'experience')
FIELDS = _ORIGINAL + ('family', 'finances', 'education', 'relationship')
METHODS = ('random', 'manual', 'census', 'systematic', 'proportional', 'equal',
           'quota', 'neyman', 'pps', 'replacement', 'weightedWR', 'cluster',
           'twoStage', 'variation', 'bernoulli', 'snowball', 'convenience')
_DERIVED_SIZE = ('manual', 'census', 'quota', 'cluster', 'twoStage', 'bernoulli')


def band(row):
    return '18-24' if row['age'] <= 24 else '25-34' if row['age'] <= 34 else '35+'


def strata(row, field):
    return band(row) if field == 'ageBand' else row[field]


def sample(rows, d, zh=False):
    def check(ok, en='Check the sampling settings.', cn='请核对抽样设置。'):
        if not ok:
            raise ValueError(cn if zh else en)
    check(isinstance(d, dict))
    method, field = d.get('method', 'random'), d.get('field', 'group')
    seed, n = d.get('seed', 2027), d.get('n', 8)
    check(method in METHODS and field in FIELDS)
    check(type(seed) is int and 0 <= seed <= 2**32-1,
          'The seed must be an integer from 0 to 4294967295.', '随机种子须为 0 至 4294967295 的整数。')
    # A hidden target from the previous method must never block or label the new selection.
    if method not in _DERIVED_SIZE:
        check(type(n) is int and 1 <= n <= 200,
              'Enter a whole number of draws from 1 to 200.', '抽取数须为 1 至 200 的整数。')
    rng = random.Random(seed)
    filters = d.get('filters', {})
    check(isinstance(filters, dict) and all(k in FIELDS and isinstance(v, list) and all(isinstance(x,str) for x in v) and
          set(v) <= {strata(r, k) for r in rows} for k, v in filters.items()))
    filters = {k: list(dict.fromkeys(v)) for k, v in filters.items() if v}
    frame = {r['id']: r for r in rows if all(not v or strata(r, k) in v for k, v in filters.items())}
    keys = list(frame)
    check(keys, 'No profiles match the filters.', '没有符合筛选条件的角色。')
    groups = defaultdict(list)
    for k in keys:
        groups[strata(frame[k], field)].append(k)
    # Translated labels must never change RNG consumption. For the new biographical
    # fields order strata by their first eligible permanent ID in either edition.
    levels = sorted(groups) if field in _ORIGINAL else sorted(groups, key=lambda g: min(groups[g]))
    params = d.get('params', {})
    check(isinstance(params, dict))
    ids = d.get('ids', [])
    def valid_ids(xs, pool=frame):
        return (isinstance(xs, list) and len(xs) <= len(pool) and all(isinstance(k, str) and k in pool for k in xs)
                and len(set(xs)) == len(xs))
    insufficient = ('The requested size exceeds the eligible pool.', '抽取人数超过符合条件的角色数。')
    if method in ('random', 'convenience', 'systematic', 'pps', 'equal', 'proportional', 'neyman', 'variation'):
        check(n <= len(keys), *insufficient)
    config = dict(method=method, field=field, seed=seed, n=n, filters=filters)
    def weights(names, integer=False):
        check(set(params) == set(names),
              'Supply one value for every eligible group or ID. Remove any other entries.',
              '请为所有符合条件的组或编号各填写一个值，并移除多余项。')
        if integer:
            check(all(type(w) is int and 0 <= w <= 200 for w in params.values()) and any(params.values()),
                  'Quotas must be whole numbers from 0 to 200, with at least one positive quota.',
                  '配额须为 0 至 200 的整数，至少一组大于零。')
        else:
            check(all(type(w) in (float, int) and (w == 0 or 1e-6 <= w <= 1e6)
                      for w in params.values()) and any(params.values()),
                  'Use zero or a value from 0.000001 to 1000000. At least one must be positive.',
                  '请填写 0 或 0.000001 至 1000000 之间的值，至少一项大于零。')
        config['params'] = dict(params)
        return config['params']

    def positive_capacity(capacity):
        check(n <= capacity,
              f'Only {capacity} eligible profiles have positive weight. Reduce the target or adjust weights.',
              f'符合条件且权重大于零的角色共 {capacity} 人，请减少抽取数或调整权重。')

    if method == 'census':
        drawn = keys
    elif method == 'manual':
        check(valid_ids(ids) and ids, 'Choose eligible profile IDs once each.', '请勾选符合条件的角色，不可重复。')
        config['ids'] = list(ids)
        drawn = list(ids)
    elif method == 'random':
        drawn = rng.sample(keys, n)
    elif method == 'convenience':
        drawn = keys[:n]
    elif method == 'systematic':
        order = d.get('order', 'id')
        check(order in ('id', 'age'))
        config['order'] = order
        ordered = sorted(keys, key=lambda k: (frame[k][order], k))
        start = rng.randrange(len(keys))
        drawn = [ordered[(start + i * len(keys)) // n] for i in range(n)]
    elif method in ('equal', 'proportional', 'quota', 'neyman'):
        if method == 'quota':
            alloc = weights(levels, True)
            for k in levels:
                check(alloc[k] <= len(groups[k]),
                      f'Quota for {k} exceeds the eligible count of {len(groups[k])}.',
                      f'分组 {k} 的配额超过可用人数 {len(groups[k])}。')
        else:
            sd = weights(levels) if method == 'neyman' else dict.fromkeys(levels, 1)
            # Exact decimal weights keep mathematically equal remainders tied for the seeded draw.
            w = {k: (1 if method == 'equal' else len(groups[k]) * Fraction(str(sd[k]))) for k in levels}
            positive_capacity(sum(len(groups[k]) for k in levels if w[k]))
            alloc = dict.fromkeys(levels, 0)
            # Cap at frame capacity, then allocate by largest fractional remainder.
            remaining = n
            while remaining:
                active = [k for k in levels if w[k] and alloc[k] < len(groups[k])]
                total = sum(w[k] for k in active)
                ideal = {k: Fraction(remaining*w[k], total) for k in active}
                full = [k for k in active if ideal[k] >= len(groups[k])]
                if full:
                    for k in full:
                        alloc[k] = len(groups[k])
                        remaining -= alloc[k]
                else:
                    rng.shuffle(active)
                    for k in active:
                        alloc[k] = int(ideal[k])
                        remaining -= alloc[k]
                    for k in sorted(active, key=lambda k: ideal[k]-alloc[k], reverse=True)[:remaining]:
                        alloc[k] += 1
                    break
        drawn = [k for level in levels for k in rng.sample(groups[level], alloc[level])]
        rng.shuffle(drawn)
    elif method in ('pps', 'weightedWR', 'replacement'):
        if method == 'replacement':
            w = [1]*len(keys)
        elif set(params) == set(keys):
            weights(keys)
            w = [params[k] for k in keys]
        else:
            weights(levels)
            w = [params[strata(frame[k], field)] for k in keys]
        if method == 'pps':
            positive_capacity(sum(1 for v in w if v > 0))
            drawn = []
            for _ in range(n):
                i = rng.choices(range(len(keys)), weights=w)[0]
                drawn.append(keys[i])
                w[i] = 0
        else:
            drawn = rng.choices(keys, weights=w, k=n)
    elif method in ('cluster', 'twoStage'):
        c, per = d.get('clusters', 1), d.get('per', 2)
        check(type(c) is int and 1 <= c <= len(levels), 'Check the number of clusters.', '簇数超出范围。')
        config['clusters'] = c
        chosen = rng.sample(levels, c)
        if method == 'twoStage':
            check(type(per) is int and 1 <= per <= 200)
            config['per'] = per
            drawn = [k for g in chosen for k in rng.sample(groups[g], min(per, len(groups[g])))]
        else:
            drawn = [k for g in chosen for k in groups[g]]
    elif method == 'bernoulli':
        p = d.get('probability', .5)
        check(type(p) in (int, float) and 0 < p <= 1)
        config['probability'] = p
        drawn = [k for k in keys if rng.random() < p]
    elif method == 'snowball':
        check(valid_ids(ids) and 1 <= len(ids) <= n,
              'Select distinct eligible starting profiles, up to the target size.',
              '请选择符合条件的起始角色，各不重复且人数不超过目标数。')
        # Keep the original graph for replay. Filters remove vertices, including paths through them.
        panel = {r['id'] for r in rows}
        check(len(params) <= len(panel) and all(k in panel and valid_ids(v, panel) for k, v in params.items()),
              'Use known IDs and a list of distinct referrals per ID.',
              '转介图须使用角色库中已有的编号，每个编号的转介列表内不可重复。')
        config.update(ids=list(ids), params={k: list(v) for k, v in params.items()})
        drawn, queue, seen = [], deque(ids), set(ids)
        while queue and len(drawn) < n:
            k = queue.popleft()
            drawn.append(k)
            neighbors = [x for x in params.get(k, []) if x in frame and x not in seen]
            rng.shuffle(neighbors)
            queue.extend(neighbors)
            seen.update(neighbors)
    else:  # sequential maximum variation (farthest first)
        rng.shuffle(keys)
        drawn = [keys.pop()]
        distances = dict.fromkeys(keys, len(_ORIGINAL))
        while len(drawn) < n:
            last = frame[drawn[-1]]
            for k in keys:
                distances[k] = min(distances[k], sum(strata(last, f) != strata(frame[k], f) for f in _ORIGINAL))
            drawn.append(max(keys, key=distances.get))
            keys.remove(drawn[-1])
    if method in _DERIVED_SIZE:
        config['n'] = len(drawn)
    unique = list(dict.fromkeys(drawn))
    return dict(config=config, eligible=len(frame), available={k:len(groups[k]) for k in levels},
                ids=unique, draws=drawn, multiplicity=dict(Counter(drawn)),
                counts=dict(Counter(strata(frame[k], field) for k in unique)))
