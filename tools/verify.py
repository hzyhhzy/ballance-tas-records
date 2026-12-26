"""Validate the tracked recordings and HS13 handoff, optionally with a local engine."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

import replay
from tas import FRAME, active, decode, keys, pauses

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def movie_data(path, m, fps):
    blob = path.read_bytes()
    check = f'Invalid {path.name}'
    require(digest(blob) == m['sha256'], check + ' SHA-256')
    raw = decode(blob)
    require(len(raw) == FRAME.size * m['frames'], check + ' frame count')
    dt = struct.unpack('<f', struct.pack('<f', 1000 / fps))[0]
    require(all(t == dt for t, _ in FRAME.iter_unpack(raw)), check + ' FPS')
    seq = keys(raw)
    spans = pauses(seq)
    require([list(p) for p in spans] == m['esc_pairs'], check + ' ESC ranges')
    return raw, seq, spans


def record(entry, engine):
    folder = ROOT / entry['path']
    m = read(folder / 'record.json')
    fields = ['id', 'level', 'fps', 'category', 'status']
    require(entry['category'] in ('HS', 'SR'), 'Unknown category')
    if entry['category'] == 'HS':
        fields.append('score')
    if entry['category'] == 'SR' or 'sr_ms' in entry:
        fields.append('sr_ms')
    if 'map' in m or 'map' in entry:
        fields.append('map')
    for key in fields:
        require(entry[key] == m[key], 'Index mismatch at ' + key)
    movie = folder / m['tas']
    _, seq, spans = movie_data(movie, m, m['fps'])
    trace_frames = m.get('trace_frames', len(seq))
    padding = m.get('trailing_neutral_frames', 0)
    require(0 < trace_frames <= len(seq) and trace_frames + padding == len(seq)
            and not any(seq[trace_frames:]), 'Unexpected inputs following settlement')
    require(active(m['finish'], spans) == m['active_finish'], 'Incorrect active finish')
    require(sum(b - a for a, b in spans) == m['excluded_frames'], 'Incorrect pause length')
    if m['category'] == 'SR':
        require(m['finish'] <= m['sr_last_change_frame'] <= m['stop_event'] <= m['settlement_frame'],
                'Invalid SR finish sequence')
    if m['category'] == 'HS':
        require(m['energy'] + 200 * m['lives'] + m['level_bonus'] == m['score'], 'Score mismatch')
        if 'slot_bonus' in m:
            require(m['slot_score'] - m['slot_bonus'] == m['score'], 'Custom map score mismatch')
    with (folder / 'input-runs.csv').open(encoding='utf8', newline='') as f:
        i = 0
        for j, r in enumerate(csv.DictReader(f), 1):
            end = int(r['end_exclusive'])
            require(i == int(r['begin']) < end and int(r['length']) == end - i and
                    seq[i:end] == [int(r['key_bits'])] * (end - i), f'Input mismatch at {i}')
            i = end
        require(i == len(seq) and j == m['key_runs'], 'Incomplete input table')
    with (folder / 'waypoints.csv').open(encoding='utf8', newline='') as f:
        points = list(csv.DictReader(f))
    require(len({p['id'] for p in points}) == len(points) == m['waypoints'], 'Waypoint count')
    for p in points:
        i = int(p['frame'])
        require(int(p['next_input']) == i + 1 and int(p['key_bits']) == seq[i] and
                int(p['active_frame']) == active(i, spans), 'Waypoint ' + p['id'])
    clock = folder / 'evidence/clock.csv.gz'
    require(digest(gzip.decompress(clock.read_bytes()).replace(b'\r\n', b'\n')) == m['clock_sha256'],
            'Clock checksum mismatch')
    expected = {m['finish']: 'OnLevelFinish', m['stop_event']: 'OnCounterInactive',
                m['settlement_frame']: 'OnPreEndLevel'}
    with gzip.open(clock, 'rt', encoding='utf8', newline='') as f:
        for i, row in enumerate(csv.DictReader(f)):
            require(i == int(row['frame']), 'Clock row out of sequence')
            if m['category'] == 'SR' and i >= m['sr_last_change_frame']:
                require(struct.pack('<f', float(row['sr_api_ms'])) == struct.pack('<f', m['sr_ms']),
                        f'SR changed after stop at {i}')
            if i in expected:
                require(expected[i] in row['events'].split('|'), f'Event missing at {i}')
        require(i == m['settlement_frame'] == trace_frames - 1, 'Missing settlement')
        require(int(row['energy']) == m['energy'] and int(row['lives']) == m['lives'] and
                struct.pack('<f', float(row['sr_api_ms'])) == struct.pack('<f', m['sr_ms']),
                'Final clock values')
    if engine:
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / 'trace.csv'
            replay.simulate(engine, movie, out, count=trace_frames, level=m['level'])
            require(replay.compare(out, clock) == trace_frames, 'Replay ended early')
    print('OK', m['id'], len(seq), 'inputs,', trace_frames, 'trace rows,', len(points), 'waypoints',
          '(engine matched)' if engine else '(offline)', flush=True)


def check_package():
    for line in (ROOT / 'SHA256SUMS').read_text(encoding='utf8').splitlines():
        sha, name = line.split('  ', 1)
        p = (ROOT / name).resolve()
        require(p.is_relative_to(ROOT) and p.is_file() and digest(p.read_bytes()) == sha,
                'Package checksum mismatch: ' + name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--engine', type=Path, help='Replay historical recordings and archived cuts')
    p.add_argument('--psi-engine', type=Path, help='Replay psi-1217 records with a compatible build')
    p.add_argument('--package', action='store_true', help='Check all original distribution files, including docs')
    a = p.parse_args()
    if a.package:
        check_package()
    if a.engine:
        replay.check_assets(a.engine)
    if a.psi_engine:
        replay.check_assets(a.psi_engine)
        replay.check_psi(a.psi_engine)
    engines = {'legacy': a.engine, 'psi-1217': a.psi_engine, 'custom-c15': None, 'cloudfall-cf11': None}
    for item in read(ROOT / 'index.json')['records']:
        info = read(ROOT / item['path'] / 'record.json')
        record(item, engines[replay.profile(info)])
    sys.path.insert(0, str(ROOT / 'levels/HS13/research'))
    from verify_handoff import verify
    verify(a.engine)
    print('All checks passed.')


if __name__ == '__main__':
    # Make the helpers visible under the same name to level-specific checks.
    sys.modules['verify'] = sys.modules[__name__]
    main()
