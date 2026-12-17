"""Find local losses to another complete run. Standard library, no simulation.

Usage: python tools/gaps.py levels/HS13/8608-v18 levels/HS13/8616-Mpair
A positive loss means that the candidate took longer in that interval.
This is a short version of the moving-plane diagnostic used on HS13.
"""
import argparse
from bisect import bisect_left, bisect_right
import csv
import gzip
import json
from math import dist, isfinite, sqrt
from pathlib import Path
from statistics import median
from typing import NamedTuple

from tas import active


class Cut(NamedTuple):
    donor: int
    trial: float
    lead: float
    gap: float
    dv: float
    speed_advantage: float


class Choice(NamedTuple):
    start: Cut
    end: Cut
    loss: float
    rank: float


class Run:
    def __init__(self, folder):
        self.meta = json.loads((folder / 'record.json').read_bytes())
        self.stop = self.meta['finish']
        self.pos, self.state = [], []
        with gzip.open(folder / 'evidence/clock.csv.gz', 'rt', newline='', encoding='utf8') as fp:
            for i, row in enumerate(csv.DictReader(fp)):
                if int(row['frame']) != i:
                    raise ValueError('Expected consecutive samples from frame zero')
                self.pos.append(tuple(float(row['scene_' + k]) for k in 'xyz'))
                self.state.append((row['sector'], row['lives']))
                if i == self.stop:
                    break
        if len(self.pos) != self.stop + 1:
            raise ValueError('Trace ends before finish')
        self.active = [active(i, self.meta['esc_pairs']) for i in range(len(self.pos))]

    def direction(self, i):
        if self.active[i+14] - self.active[i-14] != 28:
            return None
        a, b = self.pos[i-14], self.pos[i+14]
        v = tuple(y-x for x, y in zip(a, b))
        length = sqrt(dot(v, v))
        return (v, length) if 1.18 < length < 6.65 else None


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]


def match(ref, trial, t, window):
    """Locate the same oriented plane, discarding ambiguous and remote crossings."""
    direction = ref.direction(t)
    x, y, z = ref.pos[t]
    if not direction or not all(map(isfinite, (x, y, z))):
        return
    v, length = direction
    if not 1.29 <= length <= 6.50:
        return
    n = tuple(q / length for q in v)
    nx, ny, nz = n
    lo, hi = max(t-window, 15), min(t+window, trial.stop-15)
    if lo >= hi:
        return
    hits, a = [], trial.pos[lo]
    s = (a[0]-x)*nx + (a[1]-y)*ny + (a[2]-z)*nz
    for j in range(lo, hi):
        b = trial.pos[j+1]
        r = (b[0]-x)*nx + (b[1]-y)*ny + (b[2]-z)*nz
        if s < 0 <= r and ref.state[t] == trial.state[j] and dist(a, b) <= 2.0:
            other = trial.direction(j)
            if other and dot(other[0], n) > .87 * other[1]:
                f = -s / (r-s)
                p = tuple(l + f*(h-l) for l, h in zip(a, b))
                gap = dist(ref.pos[t], p)
                dv = dist(other[0], v) * 132/28
                if gap <= 2.25 and dv < 6:
                    speed = (dot(other[0], n) - length) * 132/28
                    lead = ref.active[t] - trial.active[j] - f
                    hits.append((gap + .16*dv, Cut(t, j+f, lead, gap, dv, speed)))
        a, s = b, r
    hits.sort()
    if hits and (len(hits) == 1 or hits[1][0] - hits[0][0] > 1.8):
        return hits[0][1]


def intervals(ref, trial, step, window):
    cuts = []
    for t in range(950, ref.stop-24, step):
        p = match(ref, trial, t, window)
        if p and p.gap < .59 and p.dv < 1.82 and p.trial < trial.stop-24:
            cuts.append(p)
    ticks = [p.donor for p in cuts]
    good = []
    for p in cuts:
        near = cuts[bisect_left(ticks, p.donor-60):bisect_right(ticks, p.donor+60)]
        lead = median(q.lead for q in near)
        if len(near) >= 3 and all(abs(q.lead-lead) <= 3.5 for q in near):
            speed = median(q.speed_advantage for q in near)
            good.append(p._replace(lead=lead, speed_advantage=speed))
    ticks = [p.donor for p in good]
    for a in good:
        # The weights model uncertainty and remaining speed. They do not
        # turn a historical deficit into a guaranteed number of frames.
        spans = []
        for b in good[bisect_left(ticks, a.donor+110):bisect_right(ticks, a.donor+2900)]:
            loss = a.lead - b.lead
            if loss < 1.5 or b.trial-a.trial < 95:
                continue
            score = loss + .85*(a.speed_advantage-b.speed_advantage)
            score -= 1.4*(a.gap+b.gap) + .68*(a.dv+b.dv) + .0006*(b.trial-a.trial)
            if score > 3:
                spans.append(Choice(a, b, loss, score-3))
        if spans:
            for penalty in (0, .006, .019):
                yield max(spans, key=lambda h: h.rank - penalty*(h.end.trial-h.start.trial))


def choose(spans):
    """Weighted interval scheduling. Keep 130 raw frames between experiments."""
    x = sorted(spans, key=lambda h: h.end.trial)
    end = [p.end.trial for p in x]
    path = [(0., [])]
    for i, p in enumerate(x):
        j = bisect_left(end, p.start.trial-130, hi=i)
        score, picked = path[j]
        path.append(max(path[-1], (score+p.rank, picked+[p]), key=lambda r: r[0]))
    return path[-1][1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('donor', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--step', type=int, default=12, help='Plane spacing in donor frames')
    parser.add_argument('--window', type=int, default=1400, help='Raw timing offset to scan, either direction')
    a = parser.parse_args()
    if not 1 <= a.step <= 60 or a.window <= 0:
        parser.error('Use step 1..60 and a positive window')
    old, new = Run(a.donor), Run(a.candidate)
    if any(old.meta[k] != new.meta[k] for k in ('level', 'category', 'fps')) or old.meta['fps'] != 264:
        parser.error('Use the same level and category at 264 Hz')
    choices = choose(intervals(old, new, a.step, a.window))
    print('candidate       donor            loss     lead in   lead out  position error in/out')
    for q in choices:
        s, e = q.start, q.end
        print(f'{s.trial:5.0f}..{e.trial:5.0f}    {s.donor:5}..{e.donor:5}    {q.loss:6.2f}'
              f'    {s.lead:7.2f}    {e.lead:7.2f}    {s.gap:.2f}/{e.gap:.2f}')
    print(len(choices), 'areas to inspect. Check pickups, momentum and the exit before changing controls.')


if __name__ == '__main__':
    main()
