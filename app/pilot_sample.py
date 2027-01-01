"""Draw from a named finite set of fictional profiles, never a population estimator."""
import math
import random
from collections import Counter, defaultdict

FIELDS = ('group', 'ageBand', 'region', 'setting', 'support', 'experience')
METHODS = ('random', 'manual', 'census', 'systematic', 'proportional', 'equal',
           'quota', 'neyman', 'pps', 'replacement', 'weightedWR', 'cluster',
           'twoStage', 'variation', 'bernoulli', 'snowball', 'convenience')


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
    check(type(seed) is int and 0 <= seed <= 2**32-1 and type(n) is int and 1 <= n <= 200)
    rng = random.Random(seed)
    filters = d.get('filters', {})
    check(isinstance(filters, dict) and all(k in FIELDS and isinstance(v, list) and all(isinstance(x,str) for x in v) and
          set(v) <= {strata(r, k) for r in rows} for k, v in filters.items()))
    frame = {r['id']: r for r in rows if all(not v or strata(r, k) in v for k, v in filters.items())}
    keys = list(frame)
    check(keys, 'No profiles match the filters.', '没有符合筛选条件的角色。')
    groups = defaultdict(list)
    for k in keys:
        groups[strata(frame[k], field)].append(k)
    levels = sorted(groups)
    params = d.get('params', {})
    check(isinstance(params, dict))
    ids = d.get('ids', [])
    def valid_ids(xs):
        return (isinstance(xs, list) and len(xs) <= len(keys) and all(isinstance(k, str) and k in frame for k in xs)
                and len(set(xs)) == len(xs))
    insufficient = ('The requested size exceeds the eligible pool.', '抽取人数超过符合条件的角色数。')
    if method in ('random', 'convenience', 'systematic', 'pps', 'equal', 'proportional', 'neyman', 'variation', 'snowball'):
        check(n <= len(keys), *insufficient)
    config = dict(method=method, field=field, seed=seed, n=n, filters=filters)
    def weights(names, integer=False):
        check(set(params) == set(names) and all(type(w) in ((int,) if integer else (float, int))
              and 0 <= w <= (200 if integer else 1e6) and (w == 0 or w >= 1e-6) for w in params.values()) and sum(params.values()) > 0,
              'Supply a non-negative value for each eligible group or profile, with at least one positive value.',
              '请为每个符合条件的组或角色填写非负数，至少一项大于零。')
        config['params'] = params
        return params
    if method == 'census':
        drawn = keys
    elif method == 'manual':
        check(valid_ids(ids) and ids, 'Choose eligible profile IDs once each.', '请勾选符合条件的角色，不可重复。')
        drawn = config['ids'] = ids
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
            check(all(alloc[k] <= len(groups[k]) for k in levels), *insufficient)
        else:
            sd = weights(levels) if method == 'neyman' else dict.fromkeys(levels, 1)
            w = {k: (1 if method == 'equal' else len(groups[k]) * sd[k]) for k in levels}
            check(n <= sum(len(groups[k]) for k in levels if w[k]), *insufficient)
            alloc = dict.fromkeys(levels, 0)
            # Cap at frame capacity, then allocate by largest fractional remainder.
            remaining = n
            while remaining:
                active = [k for k in levels if w[k] and alloc[k] < len(groups[k])]
                total = sum(w[k] for k in active)
                ideal = {k: remaining*w[k]/total for k in active}
                full = [k for k in active if ideal[k] >= len(groups[k])]
                if full:
                    for k in full:
                        alloc[k] = len(groups[k])
                        remaining -= alloc[k]
                else:
                    rng.shuffle(active)
                    for k in active:
                        alloc[k] = math.floor(ideal[k])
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
            check(sum(1 for v in w if v > 0) >= n, *insufficient)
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
        check(valid_ids(ids) and 1 <= len(ids) <= n and len(params) <= len(keys) and
              all(k in frame and valid_ids(v) for k, v in params.items()),
              'Choose starting profiles and supply a fictional referral graph.', '请勾选起始角色，提供虚构的转介关系表。')
        config.update(ids=ids, params=params)
        drawn, queue = [], list(ids)
        while queue and len(drawn) < n:
            k = queue.pop(0)
            drawn.append(k)
            neighbors = [x for x in params.get(k, []) if x not in drawn and x not in queue]
            rng.shuffle(neighbors)
            queue.extend(neighbors)
    else:  # sequential maximum variation (farthest first)
        rng.shuffle(keys)
        drawn = [keys.pop()]
        distances = dict.fromkeys(keys, len(FIELDS))
        while len(drawn) < n:
            last = frame[drawn[-1]]
            for k in keys:
                distances[k] = min(distances[k], sum(strata(last, f) != strata(frame[k], f) for f in FIELDS))
            drawn.append(max(keys, key=distances.get))
            keys.remove(drawn[-1])
    unique = list(dict.fromkeys(drawn))
    return dict(config=config, eligible=len(frame), available={k:len(groups[k]) for k in levels},
                ids=unique, draws=drawn, multiplicity=dict(Counter(drawn)),
                counts=dict(Counter(strata(frame[k], field) for k in unique)))
