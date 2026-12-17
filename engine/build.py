"""Assemble a clean, pinned search worker from an existing ballance-tas checkout."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LOCK = json.loads((HERE / 'lock.json').read_text(encoding='utf8'))
DEFAULT = HERE.parent / 'work' / 'engine'
PSI_OUT = HERE.parent / 'work' / 'psi'
HULL = 'ballance-physics/src/world/proximity.rs'
HULL_SHA = '1e37709b3b84f2a3346fe7de41399a6874dcef3e033c7cc2a589483af004ced0'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def get_file(root, key, expected, binary=False):
    f = root / key
    if not f.is_file():
        raise SystemExit(f'Missing {f}. Use the locked revision {LOCK["commit"]}.')
    data = f.read_bytes()
    if not binary:
        data = data.replace(b'\r\n', b'\n')
    if sha(data) != expected:
        raise SystemExit(f'Unexpected SHA-256 for {f}. Use revision {LOCK["commit"]}.')
    return data


def hull_psi(data):
    """In the pinned source only, use the actual PSI phase for this refresh."""
    if sha(data) != LOCK['sources'][HULL]:
        raise ValueError('Unexpected proximity source')
    lines = data.splitlines(keepends=True)
    hits = [i for i in range(6, len(lines))
            if lines[i-6].strip() == b'queries.convex_lifecycle.update_terminal_for_pair('
            and lines[i-1].strip() == b'mesh,' and lines[i].strip() == b'true,']
    if len(hits) != 1:
        raise ValueError('Expected one convex lifecycle flag')
    i = hits[0]
    lines[i] = lines[i].replace(b'true,', b'bulk_psi,')
    result = b''.join(lines)
    if sha(result) != HULL_SHA:
        raise ValueError('Unexpected hull-psi source hash')
    return result


def put_once(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise SystemExit(f'Unexpected link {path}')
    if path.exists():
        if path.read_bytes() != data:
            raise SystemExit(f'Existing file differs. Choose a fresh --out for {path}.')
        return
    with path.open('xb') as f:
        f.write(data)


def overlay(tree, name):
    mods = LOCK['overlays'][name]
    for item in mods:
        if item['file'] != item['source']:
            put_once(tree / item['file'], (tree / item['source']).read_bytes())
    # Let Git parse the standard diffs in an isolated, disposable source tree.
    env = os.environ.copy()
    env['GIT_CEILING_DIRECTORIES'] = str(tree.parent)
    args = ['git', 'apply', '--whitespace=nowarn', str(HERE / (name + '.patch'))]
    subprocess.run(args, env=env, cwd=tree, check=True)
    for item in mods:
        get_file(tree, item['file'], item['sha256'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True, help='Checked out ballance-tas sources')
    parser.add_argument('--assets', type=Path, help='Alternate assets directory containing runtime/')
    parser.add_argument('--out', type=Path, help='Default: work/engine, or work/psi with --hull-psi')
    parser.add_argument('--hull-psi', action='store_true', help='Use the one-line JWH replay correction')
    parser.add_argument('--jobs', type=int, default=2, choices=range(1, 25))
    parser.add_argument('--offline', action='store_true', help='Cargo must use its local cache')
    parser.add_argument('--order', action='store_true', help='Also build the optional contact-order stress worker')
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    source = args.source.resolve()
    root = (args.out or (PSI_OUT if args.hull_psi else DEFAULT)).resolve()
    if root == (DEFAULT if args.hull_psi else PSI_OUT).resolve():
        parser.error('Use a separate output directory for each physics version.')
    marker = root / 'src-route/.prepared'
    if marker.exists():
        expected_hash = HULL_SHA if args.hull_psi else LOCK['sources'][HULL]
        if sha((root / 'src-route' / HULL).read_bytes().replace(b'\r\n', b'\n')) != expected_hash:
            parser.error('Different physics in --out. Choose a fresh directory.')
    for name, digest in LOCK['assets'].items():
        base = args.assets.resolve() if args.assets else source / 'assets'
        put_once(root / name, get_file(base, name.removeprefix('assets/'), digest, True))
    for flavour in (['route', 'order'] if args.order else ['route']):
        tree = root / ('src-' + flavour)
        marker = tree / '.prepared'
        expected = dict(LOCK['sources'])
        if args.hull_psi:
            expected[HULL] = HULL_SHA
        for change in ['route'] + (['order'] if flavour == 'order' else []):
            for item in LOCK['overlays'][change]:
                expected[item['file']] = item['sha256']
        if not marker.exists():
            for key, digest in LOCK['sources'].items():
                data = get_file(source, key, digest)
                put_once(tree / key, hull_psi(data) if args.hull_psi and key == HULL else data)
            overlay(tree, 'route')
            if flavour == 'order':
                overlay(tree, 'order')
            put_once(marker, LOCK['commit'].encode('ascii'))
        for key, digest in expected.items():
            get_file(tree, key, digest)
        print('Verified', len(expected), 'files for', flavour, flush=True)
        if args.prepare_only:
            continue
        bins = ['relay38', 'hs13_clock', 'cached'] if flavour == 'route' else ['cached']
        env = dict(os.environ, CARGO_TARGET_DIR=str(root / 'target'),
                   CARGO_PROFILE_PERF_LTO='off', CARGO_PROFILE_PERF_CODEGEN_UNITS='1',
                   RAYON_NUM_THREADS='1', BALLANCE_BML_VERSION='0.3.14')
        env.setdefault('RUSTFLAGS', '-C target-cpu=native' +
                       (' -C link-arg=/cgthreads:1' if sys.platform == 'win32' else ''))
        cmd = ['cargo', 'build', '--locked', '--profile', 'perf', '-j', str(args.jobs),
               '-p', 'ballance-search', '--features', ','.join(LOCK['features'])]
        if args.offline:
            cmd.append('--offline')
        for name in bins:
            cmd.extend(['--bin', name])
        subprocess.run(cmd, env=env, cwd=tree, check=True)
        (root / 'bin').mkdir(exist_ok=True)
        for name in bins:
            extension = '.exe' if os.name == 'nt' else ''
            dest = root / 'bin' / (('order' if flavour == 'order' else name) + extension)
            shutil.copy2(root / 'target' / 'perf' / (name + extension), dest)
            print(dest.name, sha(dest.read_bytes()))


if __name__ == '__main__':
    main()
