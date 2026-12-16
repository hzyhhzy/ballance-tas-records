"""Compare a replay CSV against a record at the same directed spatial gates."""
import argparse
import csv
import gzip
import json
import math
from pathlib import Path

from tas import active, decode, keys, pauses


def read_trace(path):
    op = gzip.open if path.suffix == '.gz' else open
    with op(path, 'rt', encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        fields = next(reader)
        cols = [fields.index(s + '_' + a) for s in ('scene', 'vel') for a in 'xyz']
        rows = []
        for i, row in enumerate(reader):
            if int(row[0]) != i:
                raise ValueError(f'{path} must start at 0 with no gaps')
            rows.append(tuple(float(row[k]) for k in cols))
        return rows


def crossings(rows, spans, g):
    """Use unrounded fractions of one raw frame. Reject teleports and absent balls."""
    k = 'xyz'.index(g['axis'])
    d, x = int(g['sign']), float(g['value'])
    hits = []
    for i in range(max(1, int(g['begin'])), min(len(rows), int(g['end']))):
        a, b = rows[i-1], rows[i]
        if not d * a[k] < d * x <= d * b[k]:
            continue
        if not all(map(math.isfinite, a + b)) or math.dist(a[:3], b[:3]) > 2:
            continue
        dt = (x - a[k]) / (b[k] - a[k])
        t = i - 1 + dt
        v = [l + dt * (r - l) for l, r in zip(a[3:], b[3:])]
        hits.append((t, active(t, spans), d * v[k], math.hypot(*v)))
    return hits


HEADER = ['gate', 'reference_raw', 'candidate_raw', 'reference_active', 'candidate_active',
          'gain_active', 'gain_ms', 'reference_forward', 'candidate_forward', 'speed', 'crossings']


def compare(gates, base, trial, fps):
    for g in gates:
        ref = crossings(*base, g)
        new = crossings(*trial, g)
        if not ref:
            raise ValueError('Reference missed ' + g['id'])
        if not new:
            continue
        t, a, v, _ = ref[0]
        u, b, w, speed = new[0]
        yield [g['id'], *[f'{x:.4f}' for x in (t, u, a, b, a-b, (a-b)*1000/fps, v, w, speed)],
               len(new)]


def reference(folder, gates=None):
    m = json.loads((folder / 'record.json').read_text(encoding='utf8'))
    with (gates or folder / 'gates.csv').open(encoding='utf8', newline='') as f:
        cuts = list(csv.DictReader(f))
    return cuts, (read_trace(folder / 'evidence/clock.csv.gz'), m['esc_pairs']), m['fps']


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('record', type=Path, help='Reference folder with record.json, gates.csv, and evidence/')
    p.add_argument('movie', type=Path, help='Candidate .tas for the ESC boundaries')
    p.add_argument('trace', type=Path, help='CSV from replay.py for this candidate')
    p.add_argument('--gates', type=Path)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    gs, base, fps = reference(a.record, a.gates)
    seq = keys(decode(a.movie.read_bytes()))
    rows = read_trace(a.trace)
    if len(rows) > len(seq):
        p.error('Trace outlasts the input')
    pairs = pauses(seq)
    result = list(compare(gs, base, (rows, pairs), fps))
    if not result:
        p.error('No common gates reached')
    if a.output:
        with a.output.open('x', encoding='utf8', newline='') as out:
            csv.writer(out, lineterminator='\n').writerows([HEADER] + result)
    print('gate  gain (active frames)  gain (ms)    directed speed: ref -> candidate')
    for r in result:
        print(f'{r[0]:5} {r[5]:>18} {r[6]:>12}        {r[7]:>8} -> {r[8]:>8}',
              '(first of %d hits)' % r[-1] if r[-1] > 1 else '')


if __name__ == '__main__':
    main()
