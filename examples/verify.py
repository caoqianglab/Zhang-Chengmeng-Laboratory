"""Independent arithmetic and deterministic construction for the synthetic walkthrough.

Run with Python 3.10+ from any folder. No application code or packages are imported.
The default check never changes files. --make-missing fills absent example CSVs only.
"""
from pathlib import Path
from statistics import mean, variance, NormalDist
from math import sqrt
import csv
import sys

ROOT = Path(__file__).resolve().parent
GROUPS = [
    ('Flexible', 'Online', 24, 1),
    ('Flexible', 'On site', 20, 0),
    ('Weekday', 'Online', 16, -1),
    ('Weekday', 'On site', 14, -2),
]


def paired():
    yield ['context', 'route', 'wellbeing_initial', 'wellbeing_week8', 'access_outcome']
    # Two balanced cycles in the complete pairs prevent a constant change score.
    delta = [-2, -1, -1, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 3]
    for j, (context, route, yes, shift) in enumerate(GROUPS):
        for i in range(36):
            initial = 4 + ((7*i + j + i//5) % 4)
            final = initial + shift + delta[(i*7 + 4*j) % 15] if i < 30 else ''
            access = 'Yes' if (11*i + 7*j) % 36 < yes else 'No'
            yield [context, route, str(initial), str(final), access]


def effects():
    yield ['study', 'estimate', 'se', 'cohort']
    for i, y in enumerate([-0.30, 0.15, 0.45, 0.60, 0.90, 1.20], start=1):
        yield [f'Synthetic {i:02d}', f'{y:.2f}', '0.30', f'Unit {i:02d}']


def excerpts():
    yield ['text', 'source']
    yield ['Evening appointments let me choose a time that worked around my shift.', 'Synthetic A']
    yield ['Finding an appointment slot was simple, but I needed a quieter place for the call.', 'Synthetic B']
    yield ['The option to type my own words helped me describe my priorities.', 'Synthetic C']
    yield ['I preferred receiving the summary in writing so I could read it at my own pace.', 'Synthetic D']


def load(name, generator):
    path = ROOT / name
    if '--make-missing' in sys.argv and not path.exists():
        with path.open('x', encoding='utf-8', newline='') as f:
            csv.writer(f, lineterminator='\n').writerows(generator())
    with path.open(encoding='utf-8-sig', newline='') as f:
        data = list(csv.reader(f))
    if data != list(generator()):
        raise ValueError(f'{name} differs from the synthetic fixture.')
    return data[1:]


def main():
    data = load('synthetic-paired.csv', paired)
    inputs = load('synthetic-effects.csv', effects)
    passages = load('synthetic-excerpts.csv', excerpts)
    print('All three fixtures reproduced.')
    for context, route, _, _ in GROUPS:
        rows = [r for r in data if r[:2] == [context, route]]
        changes = [float(r[3])-float(r[2]) for r in rows if r[3]]
        events = sum(r[4] == 'Yes' for r in rows)
        m = mean(changes)
        radius = 2.045229642132703 * sqrt(variance(changes)/len(changes))  # t(.975,29)
        print(f'{context:8} {route:8} pairs={len(changes)}  delta={m:.6f}  '
              f'95% CI [{m-radius:.6f}, {m+radius:.6f}]  access={events}/{len(rows)} ({events/len(rows):.6f})')
    changes = [float(r[3])-float(r[2]) for r in data if r[3]]
    print(f'Combined pairs={len(changes)}, change={mean(changes):.6f}, access={sum(r[4]=="Yes" for r in data)}/{len(data)}')
    y = [float(r[1]) for r in inputs]
    n = len(y)
    v = float(inputs[0][2])**2  # equal variance by construction
    q = sum((a-mean(y))**2 for a in y)/v
    tau2 = max(0., variance(y)-v)
    i2 = max(0., 1-(n-1)/q)
    fixed_rad = NormalDist().inv_cdf(.975) * sqrt(v/n)
    pm_rad = 2.570581835636314 * sqrt((v+tau2)/n)  # t(.975,5)
    print(f'Equal-SE synthesis: Q={q:.6f}, I2={i2:.6%}, tau2={tau2:.6f}')
    for name, rad in [('Common', fixed_rad), ('PM + modified KH', pm_rad)]:
        print(f'{name}: {mean(y):.6f} [{mean(y)-rad:.6f}, {mean(y)+rad:.6f}]')
    omitted = [(sum(y)-val)/(n-1) for val in y]
    print(f'Leave-one-out means: {min(omitted):.6f} to {max(omitted):.6f}')
    if len(passages) != 4:
        raise ValueError('The coding exercise requires four passages.')
    obs = 3/4
    chance = (2/4)*(1/4) + (2/4)*(3/4)
    print(f'Coding exercise: agreement={obs:.0%}, kappa={(obs-chance)/(1-chance):.3f}')


if __name__ == '__main__':
    main()

