"""Repeat the input-cadence controls for HS13 v18. No route optimization or Player.exe."""
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / '8608-v18'
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
import replay
from tas import decode, encode


def ask(engine, movie, begin, cases):
    probe = [str(replay.binary(engine, 'relay38')), str(movie), str(begin),
             '--level', '13', '--threads', '1']
    payload = ''.join(json.dumps(cases[k:k+64]) + '\n' for k in range(0, len(cases), 64))
    lines = subprocess.run(probe, cwd=engine, env=replay.env(), input=payload, text=True,
                           stdout=subprocess.PIPE, check=True).stdout.splitlines()
    if not lines or lines[0] != 'READY' or len(lines) != len(cases) + 1:
        raise ValueError('Unexpected relay38 response')
    return [json.loads(line) for line in lines[1:]]


def sample(engine, movie, begin, count, pause=0):
    """Compare each single Right tap against the same Up-only control."""
    start = begin + pause + 8 if pause else begin
    stop = start + count
    # The probe protocol treats 256 + mask as an exact replacement of all key bits.
    pre = []
    if pause:
        pre = [[begin, begin+1, 385], [begin+1, begin+pause, 257],
               [begin+pause, begin+pause+1, 385], [begin+pause+1, start, 257]]
    cases = [dict(ranges=pre + [[start, stop+2, 257]], limit=stop+2,
                  trace_from=start, trace_stride=1, pose=True)]
    for i in range(start, stop):
        windows = [] if i == start else [[start, i, 257]]
        windows.extend([[i, i+1, 265], [i+1, i+3, 257]])
        cases.append(dict(ranges=pre + windows, limit=i+3, trace_from=i, trace_stride=1, pose=True))
    baseline, *variants = ask(engine, movie, begin, cases)
    ref = {t: ball for t, ball, *_ in baseline['trace']}
    hits, blank = [], []
    for i, variant in enumerate(variants, start):
        test = variant['trace']
        if not ref.get(i):
            blank.append(i)
        elif not test or test[0][0] != i:
            raise ValueError(f'Missing frame {i}')
        elif any(ball != ref[t] for t, ball, *_ in test):
            hits.append(i)
    return dict(begin=begin, esc_duration=pause, first_test=start, count=count,
                even=sum(i % 2 == 0 for i in hits), odd=sum(i % 2 for i in hits),
                inactive_ball=len(blank), first_40_offsets=[i-start for i in hits if i < start+40])


def balanced(engine, movie):
    """Compare opposite one-sample impulses on a common prefix. Distances are not time gains."""
    start, end = 1140, 1160
    cases = []
    for pair in ((1, 1), (5, 9), (9, 5)):
        ranges = [[start, start+2, 256+pair[0]], [start+2, start+4, 256+pair[1]],
                  [start+4, end, 257]]
        cases.append(dict(ranges=ranges, limit=end, pose=True))
    base, left, right = [x['ball'] for x in ask(engine, movie, start, cases)]
    def diff(ball):
        return {key: float(f'{math.dist(ball[key], base[key]):.7g}')
                for key in ('position', 'velocity', 'angular_velocity')}
    return dict(begin=start, end_exclusive=end, left_right=diff(left), right_left=diff(right))


def compare_run(engine, movie, limit, lossless=False):
    env = replay.env()
    env['BALLANCE_LOSSLESS_TURN'] = str(int(lossless))
    out = movie.with_suffix('.csv')
    subprocess.run([str(replay.binary(engine, 'hs13_clock')), str(movie), str(out),
                    str(limit), '13'], cwd=engine, env=env, check=True)
    with gzip.open(REFERENCE / 'evidence/clock.csv.gz', 'rt', encoding='utf8', newline='') as a, \
            out.open(encoding='utf8', newline='') as b:
        x, y = csv.reader(a), csv.reader(b)
        fields = next(x)
        if fields != next(y):
            raise ValueError('Clock schema changed')
        pairs = itertools.zip_longest(itertools.islice(x, limit), y)
        first, last = None, None
        count = 0
        per_column = {}
        maximum = {}
        finish = None
        for i, (u, v) in enumerate(pairs):
            if u is None or v is None or int(v[0]) != i:
                raise ValueError(f'Unexpected trace length or frame at {i}')
            if 'OnLevelFinish' in v[fields.index('events')]:
                finish = i
            if u != v:
                last = i
                count += 1
                diff = {k: [a, b] for k, a, b in zip(fields, u, v, strict=True) if a != b}
                if first is None:
                    first = dict(frame=i, reference_vs_test=diff)
                for key, (p, q) in diff.items():
                    per_column[key] = per_column.get(key, 0) + 1
                    try:
                        err = abs(float(p) - float(q))
                    except ValueError:
                        continue
                    if math.isfinite(err):
                        maximum[key] = max(maximum.get(key, 0), err)
        if i + 1 != limit:
            raise ValueError('Short trace')
        end = dict(zip(fields, v, strict=True))
    return dict(rows=limit, differing_rows=count, first_difference=first, last_difference=last,
                field_counts=per_column, max_absolute={k: float(f'{d:.6g}') for k,d in maximum.items()},
                finish=finish, last={k: end[k] for k in ('events', 'energy', 'lives', 'sr_api_ms')})


def test(engine, temp):
    m = json.loads((REFERENCE / 'record.json').read_text(encoding='utf8'))
    movie = REFERENCE / m['tas']
    src = movie.read_bytes()
    if hashlib.sha256(src).hexdigest() != m['sha256']:
        raise ValueError('Unexpected input')
    raw = decode(src)
    result = {'reference_sha256': m['sha256'], 'version': '0.3.14'}

    # Calibration only. An unpressed 240 Hz prefix is enough to measure cadence.
    trial = temp / '240.tas'
    trial.write_bytes(encode(struct.pack('<fI', 1000/240, 0) * 1100))
    result['240'] = sample(engine, trial, 843, 100)
    result['264'] = [sample(engine, movie, 916, 1024), sample(engine, movie, 2670, 128)]
    result['264'].extend(sample(engine, movie, 1140, 64, d) for d in (4, 5, 10, 11, 30, 31))
    result['paired_taps'] = balanced(engine, movie)

    def check(name, frames, length, lossless=False):
        altered = temp / (name + '.tas')
        altered.write_bytes(encode(frames))
        result[name] = compare_run(engine, altered, length, lossless)

    check('original', raw, m['frames'])
    buf = bytearray(raw)
    changed = 0
    for i in range(915, m['finish'], 2):
        if any(a <= i <= b for a, b in m['esc_pairs']):
            continue
        j = i * 8 + 4
        if buf[j] & 0xf0:
            raise ValueError('Unexpected non-directional input')
        buf[j] = 0 if buf[j] else 1
        changed += 1
    check('odd_directions', buf, m['frames'])
    result['odd_directions']['changed'] = changed
    buf = bytearray(raw)
    buf[1140 * 8 + 4] ^= 8
    check('even_tap', buf, 1160)

    # Same 90-degree left-turn control, with and without exact handover.
    buf = bytearray(raw)
    buf[6501 * 8 + 4] = 16 | 4
    for i in range(6501 + 66, m['frames']):
        j = i * 8 + 4
        k = buf[j]
        buf[j] = (k & 240) | ((k & 1) << 2) | ((k & 4) >> 1) | ((k & 2) << 2) | ((k & 8) >> 3)
    check('turn_default', buf, 6800)
    check('turn_lossless', buf, m['frames'], True)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--engine', type=Path, default=replay.DEFAULT)
    p.add_argument('--check', action='store_true', help='Compare observations with input-checks.json')
    args = p.parse_args()
    engine = args.engine.resolve()
    replay.check_assets(engine)
    with TemporaryDirectory() as tmp:
        observations = test(engine, Path(tmp).resolve())
    if args.check:
        expected = json.loads((HERE / 'input-checks.json').read_text(encoding='utf8'))
        if observations != expected:
            print(json.dumps(observations, indent=2))
            raise SystemExit('Input observations changed')
        print('All input controls match the archived observations.')
    else:
        print(json.dumps(observations, indent=2))


if __name__ == '__main__':
    main()
