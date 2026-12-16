"""Resume an archived HS13 search. Run from any directory with Python 3.11+."""
import argparse
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys
import time

from archive import HERE, ROOT, prepare, read, store, compare_saved
from replay import DEFAULT, binary, check_assets, env

CAT = read(HERE / 'catalog.json')
SOLVER = HERE / 'solver'
S2 = ('s2-main', 's2-alt', 's2-shift')


def batch(name):
    return read(HERE / 'recipes' / (name + '.json'))


def selected(job):
    names = set()
    for step in job['steps']:
        for arg in step['args']:
            for part in arg.split(','):
                key = re.split('[:@]', part)[0]
                names.update((key, key[:-1]))
    return names


def run_window(step, working, engine, threads, log, offset=0):
    envs = env()
    envs.update(HS_RUN_DIR=str(working.resolve()), HS_ENGINE=str(engine.resolve()),
                HS_PROBE=str(binary(engine, 'relay38')), HS_THREADS=str(threads),
                HS264_REF='sprintQ264', PYTHONUTF8='1', PYTHONHASHSEED='0')
    command = [sys.executable, '-B', str(SOLVER / 'step.py'), str(step['seed'] + offset), *step['args']]
    target = step['target']
    seed = working / (step['source'] + '.tas')
    if not seed.is_file():
        raise FileNotFoundError(f'Missing seed {seed}. Check earlier steps.')
    files = [working / (target + suffix) for suffix in ('.tas', '0.tas', 'pad.tas')]
    def stamp(f):
        return (f.stat().st_mtime_ns, f.stat().st_size) if f.is_file() else None
    before = [stamp(f) for f in files]
    print(f"{step['source']} -> {target}  ({step['program']}, seed {step['seed'] + offset})", flush=True)
    with log.open('a', encoding='utf8') as stream:
        print(json.dumps(step), file=stream, flush=True)
        proc = subprocess.run(command, env=envs, cwd=working, stdout=stream, stderr=subprocess.STDOUT)
    updated = [p for p, old in zip(files, before) if stamp(p) and stamp(p) != old]
    if proc.returncode or not updated:
        print('\n'.join(log.read_text(encoding='utf8', errors='replace').splitlines()[-9:]), file=sys.stderr)
        raise SystemExit(f'No completed result for {target}. The cursor has not advanced. See {log}')
    if step.get('guard'):
        q = read(working / (step['guard'] + '.json'))
        if not q or not q[0][2]:
            raise SystemExit(f'Goal {target} missed. The cursor has not advanced.')
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in updated}


def new_job(name, folder, start, proof=False):
    job = batch(name)
    index = start if start is not None else job['start']
    if not 0 <= index < len(job['steps']):
        raise ValueError('Invalid window number')
    if index != 0 and index != job['start'] and not (name in S2 and index == 1):
        raise ValueError('Use --start 0 or the supplied continuation point. Other mid-run files need their parents.')
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise FileExistsError(f'Use a new job directory, found {folder}')
    families = selected(job)
    omit = set()
    if proof:
        # The archive also contains the answer. Keep it out of the workspace
        # until the search has produced its own result.
        families.discard('vahie1')
        omit.add('vahie10.tas')
    if name == 'close-cp1':
        omit.add('vahCP1.tas')
    count = prepare(folder / 'pool', families, omit=omit)
    source = folder / 'pool' / (job['steps'][index]['source'] + '.tas')
    if not source.is_file():
        raise FileNotFoundError(source)
    cursor = dict(job=name, steps=job['steps'], start=index, next=index, completed=[],
                  s2_leg=0, proof=proof)
    print('Restored', count, 'inputs/tables to', folder / 'pool', flush=True)
    store(folder / 'state.json', cursor)
    return cursor


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('job', choices=['list', 'unpack', 'prove', *CAT])
    p.add_argument('--work', type=Path, help='A new output folder, or the same directory to resume')
    p.add_argument('--engine', type=Path, default=DEFAULT)
    p.add_argument('--threads', type=int, choices=range(1, 25), default=2)
    p.add_argument('--steps', type=int, help='Limit additional windows in this invocation')
    p.add_argument('--start', type=int, help='Use 0 to rewind the recipe in a fresh directory')
    p.add_argument('--seed-offset', type=int, default=0, help='Offset the RNG of uncompleted windows')
    p.add_argument('--to-cp2', action='store_true', help='Use the original S2 window templates and measured progress')
    p.add_argument('--prepare-only', action='store_true')
    args = p.parse_args()
    if args.job == 'list':
        for k, v in CAT.items():
            print(f"{k:16}  S{v['sector']}  {v['start']:2}/{v['total']:2}  {v['description']}")
        return
    default = ROOT / 'work/HS13' / args.job
    folder = (args.work or default).resolve()
    if args.job == 'unpack':
        print('Restored', prepare(folder), 'files in', folder)
        return
    if args.steps is not None and args.steps < 1:
        p.error('--steps must be positive')
    proof = args.job == 'prove'
    if proof and (args.seed_offset or args.start is not None or args.to_cp2):
        p.error('The proof uses the archived parameters')
    name = 's2-main' if proof else args.job
    if args.to_cp2 and name not in S2:
        p.error('--to-cp2 is only available for the three s2 recipes')
    state = folder / 'state.json'
    if state.exists():
        cursor = read(state)
        if cursor['job'] != name or bool(cursor.get('proof')) != proof or args.start is not None:
            p.error('Use one output directory per job. Omit --start when resuming.')
    else:
        cursor = new_job(name, folder, 1 if proof else args.start, proof)
    data = folder / 'pool'
    print('Cursor', cursor['next'], 'state', state, flush=True)
    if args.prepare_only:
        return
    check_assets(args.engine)
    n = 0
    while not proof or cursor['next'] < 2:
        if args.steps is not None and n >= args.steps:
            break
        if cursor['next'] == len(cursor['steps']):
            if not args.to_cp2:
                break
            from sector2 import extend
            if not extend(cursor, data):
                break
            store(state, cursor)
        j = cursor['next']
        step = cursor['steps'][j]
        log = folder / f"{j:03}-{step['target']}.log"
        result = run_window(step, data, args.engine, args.threads, log, args.seed_offset)
        cursor['completed'].append({'index': j, 'target': step['target'], 'files': result,
                                    'seed_offset': args.seed_offset})
        cursor['next'] += 1
        n += 1
        store(state, cursor)
    if proof:
        compare_saved(data, 'vahie10')
        print('OK. Historical window vahie1 produced exactly the saved input stream.')
    else:
        print('Cursor', cursor['next'], 'of', len(cursor['steps']), 'in', folder)
        if cursor['completed']:
            print('Latest', ', '.join(cursor['completed'][-1]['files']))


if __name__ == '__main__':
    main()
