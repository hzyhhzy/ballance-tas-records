"""Reproduce the two-bank comparison using only the supplied raw samples."""
from dataclasses import dataclass, replace
from itertools import pairwise
from math import atan2, hypot, isfinite, remainder, tau
from pathlib import Path
import argparse
import csv
import gzip
import json

HERE = Path(__file__).resolve().parent
MID = 343.673
WAVE = (-960, -920, -860, -803, -777, -730, -646)
COIL = (-16, 0, 10, 33, 49, 59)
BRIDGE = (-609.45, -601.5, -597.75, -590.5)


@dataclass(frozen=True)
class Point:
    raw: int
    t: float
    x: float
    y: float
    z: float
    vx: float
    vy: float
    vz: float


def read(name):
    rows = {}
    flags = {}
    events = {}
    with (HERE / 'sample.csv').open(encoding='utf8', newline='') as f:
        for r in csv.DictReader(f):
            if r['sample'] != name:
                continue
            i = int(r['frame'])
            v = [float(r[k + '_' + c]) for k in ('scene', 'vel') for c in 'xyz']
            if i in rows or not all(map(isfinite, v)) or int(r['lives']) != 6:
                raise ValueError((name, i))
            rows[i] = Point(i, int(r['active']), *v)
            if r['spent_row']:
                flags[int(r['spent_row'])] = rows[i]
            if r['events']:
                events[r['events']] = rows[i]
    if sorted(rows) != list(rows) or set(flags) != {81, 98, 99, 101, 95}:
        raise ValueError('Incomplete or unordered sample ' + name)
    return rows, flags, events


def phase(points):
    """At the entrance only, infer the turn from height. Then unwrap by continuity."""
    for i, p in enumerate(points):
        a = atan2(p.z + 614.666, p.x - 339.837)
        if i == 0:
            theta = a + tau * round((p.y + 639.086) / 3.6 - a / tau)
        else:
            step = remainder(a - prev, tau)
            if p.raw - last > 64 or abs(step) >= 2.5:
                raise ValueError('Need denser winding samples')
            theta += step
        yield theta, p
        prev, last = a, p.raw


def crossing(samples, target):
    """Cross only between two consecutive raw frames with the timer running."""
    hits = []
    for (s0, a), (s1, b) in pairwise(samples):
        if not s0 < target <= s1 or b.raw != a.raw + 1 or b.t != a.t + 1:
            continue
        f = (target - s0) / (s1 - s0)
        values = [x + f * (y - x) for x, y in zip(
            (a.x, a.y, a.z, a.vx, a.vy, a.vz), (b.x, b.y, b.z, b.vx, b.vy, b.vz))]
        hits.append(Point(a.raw, a.t + f, *values))
    if len(hits) != 1:
        raise ValueError(f'Expected a unique forward crossing for {target}, got {len(hits)}')
    return hits[0]


def markers(rows, flags, events):
    wave = [(p.z, p) for p in rows.values() if 43300 <= p.raw < 45640]
    coil = list(phase(p for p in rows.values() if 48000 <= p.raw <= 51520))
    bridge = [(p.z, p) for p in rows.values() if p.raw >= 51690]
    stops = [events[k] for k in ('OnLevelFinish', 'OnCounterInactive')]
    yield 'PH98', flags[98]
    for z in WAVE:
        if z == -646:
            yield 'PH99', flags[99]
        yield f'z{z}', crossing(wave, z)
    for a in COIL:
        if a == 10:
            yield 'PH101', flags[101]
        if a == 49:
            yield 'PH95', flags[95]
        yield f'rad{a}', crossing(coil, a)
    for z in BRIDGE:
        yield f'z{z}', crossing(bridge, z)
    yield 'finish', stops[0]
    yield 'inactive', stops[1]


def read_jwh():
    """Read the complete JWH clock in the same windows as the teaching sample."""
    folder = HERE.parents[1] / '8619-JWH'
    meta = json.loads((folder / 'record.json').read_text(encoding='utf8'))
    rows, flags, events = {}, {}, {}
    with gzip.open(folder / 'evidence/clock.csv.gz', 'rt', encoding='utf8') as f:
        for r in csv.DictReader(f):
            i = int(r['frame'])
            if i < 36143:
                continue
            if i > meta['stop_event']:
                break
            t = i - sum(max(0, min(i, b) - a) for a, b in meta['esc_pairs'])
            values = [float(r[k + '_' + c]) for k in ('scene', 'vel') for c in 'xyz']
            rows[i] = Point(i, t, *values)
            if r['events']:
                events[r['events']] = rows[i]
    with (folder / 'pickups.csv').open(encoding='utf8', newline='') as f:
        for r in csv.DictReader(f):
            row = int(r['ph_row'])
            if row in (81, 98, 99, 101, 95):
                flags[row] = rows[int(r['spent'])]
    return rows, flags, events


def experiment(jwh=False):
    a, b = (read('KN1'), read_jwh()) if jwh else (read('WWD'), read('KN1'))
    pair = {}
    for (key, p), (key2, q) in zip(markers(*a), markers(*b), strict=True):
        if key != key2 or key in pair:
            raise ValueError('Unpaired gates')
        pair[key] = (p, q)
    for path in zip(*pair.values()):
        if any(p.t >= q.t for p, q in pairwise(path)):
            raise ValueError('Out-of-order markers')
    return a, b, pair


def verify():
    a, b, pair = experiment()
    if a[1][81].raw != 36147 or b[1][81].raw != 36147:
        raise ValueError('P43 spent flag')
    for key, expected in {'PH98': -2, 'z-803': 11.671, 'PH99': 5, 'z-646': 12.013,
                          'rad49': 2.728, 'rad59': 7.162, 'finish': 11}.items():
        x, y = pair[key]
        if abs(x.t - y.t - expected) > .00051:
            raise ValueError('Unexpected lead at ' + key)
    _, _, final = experiment(True)
    for key, expected in {'rad10': -3.120, 'rad49': .067, 'rad59': 4.219, 'finish': 9}.items():
        x, y = final[key]
        if abs(x.t - y.t - expected) > .00051:
            raise ValueError('JWH lead at ' + key)
    print('OK wave, winding and gangway samples vs JWH (offline)')


def show(jwh=False):
    a, b, pair = experiment(jwh)
    tags = ('KN1', 'JWH') if jwh else ('WWD', 'KN1')
    print('                    active frame       lead      gain')
    print(f'gate       {tags[0]:>10}  {tags[1]:>11}      A-B   interval')
    previous = None
    for label, (p, q) in pair.items():
        lead = p.t - q.t
        gain = f'{lead - previous:+9.3f}' if previous is not None else '        -'
        print(f'{label:<11}{p.t:10.3f}  {q.t:11.3f} {lead:8.3f} {gain}')
        previous = lead
    print('\nCross-track mismatch at z=-920')
    ref, trial = pair['z-920']
    mirrored = replace(ref, x=2*MID-ref.x, vx=-ref.vx)
    for label, p in [('direct', ref), ('mirror guide', mirrored)]:
        dx, du = trial.x - p.x, trial.vx - p.vx
        print(f'{label:<13} dx={dx:+7.3f}  dvx={du:+7.3f}  |dx+0.22*dvx|={abs(dx+.22*du):.3f}')
    print('\nAt angle 49 rad, radial and tangential velocities')
    for name, p in zip(tags, pair['rad49']):
        x, z = p.x - 339.837, p.z + 614.666
        r = hypot(x, z)
        print(f'{name} vr={(x*p.vx+z*p.vz)/r:+.3f}  vt={(x*p.vz-z*p.vx)/r:+.3f}')
    print('\nMeasured velocity changes, shared approach')
    for i in (39089, 39162, 39204, 39245, 39248, 39288):
        p, q = a[0][i-1], a[0][i]
        if (p, q) != (b[0][i-1], b[0][i]):
            raise ValueError('Different approach')
        print(f'{i} x={q.x:5.2f}  dv=({q.vx-p.vx:+6.3f},{q.vy-p.vy:+6.3f},{q.vz-p.vz:+6.3f})')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jwh', action='store_true', help='Compare KN1 with the complete JWH trace')
    show(parser.parse_args().jwh)
