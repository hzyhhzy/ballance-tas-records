"""Replay a recording in the pinned headless engine. Never starts Player.exe."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import os
import subprocess
import sys

from tas import decode

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / 'work' / 'engine'
PSI_DEFAULT = ROOT / 'work' / 'psi'


def env(version='0.3.14'):
    opts = dict(os.environ, BALLANCE_BML_VERSION=version,
                BALLANCE_RELEASE_HELD_FORCES='1' if version == '0.3.14' else '0',
                BALLANCE_LOSSLESS_TURN='0', RAYON_NUM_THREADS='1',
                OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    for k in list(opts):
        if k.startswith('BALLANCE_') and k not in (
                'BALLANCE_BML_VERSION', 'BALLANCE_RELEASE_HELD_FORCES', 'BALLANCE_LOSSLESS_TURN'):
            opts.pop(k)
    return opts


def binary(root, name):
    f = root.resolve() / 'bin' / (name + ('.exe' if sys.platform == 'win32' else ''))
    if not f.is_file():
        raise SystemExit(f'Missing {f}. See engine/README.md.')
    return f


def check_assets(engine):
    lock = json.loads((ROOT / 'engine/lock.json').read_text(encoding='utf8'))
    for key, digest in lock['assets'].items():
        path = engine / key
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f'Wrong or missing runtime pack {path}')


def profile(record):
    name = record.get('clock_profile', 'legacy')
    if name not in ('legacy', 'psi-1217', 'custom-c15', 'cloudfall-cf11'):
        raise ValueError('Unknown clock profile: ' + str(name))
    return name


def check_psi(engine):
    info = json.loads((ROOT / 'engine/psi-1217.json').read_text(encoding='utf8'))
    sha = hashlib.sha256(binary(engine, 'hs13_clock').read_bytes()).hexdigest()
    if sha not in (info['binary_sha256']['hs13_clock'], info['public_replay']['hs13_clock']):
        print('Note: different hs13_clock build from psi-1217. Compare the actual output '
              'with the archived clock before relying on it.', file=sys.stderr)


def simulate(engine, movie, dest, count=None, level=13, version='0.3.14'):
    engine = engine.resolve()
    if dest.suffix != '.csv' or dest.exists():
        raise ValueError('Output must be a new .csv')
    size = len(decode(movie.read_bytes())) // 8
    if count is None:
        count = size
    if not 1 <= count <= size:
        raise ValueError('Frame count out of range')
    subprocess.run([str(binary(engine, 'hs13_clock')), str(movie.resolve()), str(dest.resolve()),
                    str(count), str(level)], env=env(version), cwd=engine, check=True)
    return count


def compare(got, expected, ignore_sr=False):
    opener = gzip.open if expected.suffix == '.gz' else open
    with got.open(encoding='utf8', newline='') as a, opener(expected, 'rt', encoding='utf8', newline='') as b:
        x, y = csv.reader(a), csv.reader(b)
        fields = next(x)
        if fields != next(y):
            raise ValueError('CSV schema differs')
        for i, (p, q) in enumerate(itertools.zip_longest(x, y)):
            if p is None or q is None:
                raise ValueError(f'Length differs at frame {i}')
            delta = [k for k, u, v in zip(fields, p, q, strict=True)
                     if u != v and not (ignore_sr and k == 'sr_api_ms')]
            if delta:
                raise ValueError(f'First differing frame {i}, fields {delta}')
    return i + 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('movie', type=Path, help='An input .tas, or a record directory containing record.json')
    p.add_argument('--engine', type=Path, help='Directory with bin/ and assets/. Defaults to work/psi for JWH, work/engine otherwise.')
    p.add_argument('--through', type=int, help='Last included frame, zero-based')
    p.add_argument('--output', type=Path, help='New CSV, defaults to a temporary file')
    p.add_argument('--level', type=int)
    p.add_argument('--version', choices=['0.3.14', '0.3.4'], default='0.3.14')
    p.add_argument('--against', type=Path, help='Reference .csv or .csv.gz of the same length')
    p.add_argument('--ignore-sr', action='store_true')
    args = p.parse_args()
    ref = args.against
    movie = args.movie
    level = args.level
    count = None if args.through is None else args.through + 1
    if movie.is_dir():
        m = json.loads((movie / 'record.json').read_text(encoding='utf8'))
        if profile(m) == 'cloudfall-cf11':
            p.error('Cloudfall requires the map simulator and assets. See levels/Cloudfall/README.md.')
        if profile(m) == 'custom-c15':
            p.error('Custom map requires the C15 map build and assets. See levels/210522/README.md.')
        if profile(m) == 'psi-1217':
            args.engine = args.engine or PSI_DEFAULT
            check_psi(args.engine)
        if not ref and args.through is None and args.version == '0.3.14':
            ref = movie / 'evidence' / 'clock.csv.gz'
        if count is None:
            count = m.get('trace_frames', m['frames'])
        movie = movie / m['tas']
        level = level or m['level']
    args.engine = args.engine or DEFAULT
    check_assets(args.engine)
    with TemporaryDirectory() as d:
        out = args.output or Path(d) / 'trace.csv'
        n = simulate(args.engine, movie, out, count, level or 13, args.version)
        if ref:
            print('Matched', compare(out, ref, args.ignore_sr), 'rows')
        with out.open(encoding='utf8', newline='') as f:
            events = []
            for row in csv.DictReader(f):
                if row['events']:
                    events.append((row['frame'], row['events']))
            if int(row['frame']) != n - 1:
                raise SystemExit('Unexpected final frame')
        print('end', row['frame'], 'energy', row['energy'], 'lives', row['lives'],
              'SR ms', row['sr_api_ms'], 'last events', events[-3:])


if __name__ == '__main__':
    main()
