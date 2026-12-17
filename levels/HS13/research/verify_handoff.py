"""HS13 integrity and handoff-specific checks. Run tools/verify.py from the repo."""
import ast
import csv
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import replay
from tas import active, decode
from verify import digest, movie_data, read, require

HERE = Path(__file__).resolve().parent
H = HERE / 'handoff'
CUTS = HERE / 'partials'
sys.path.insert(0, str(H))
import archive
import resume
import sector2


def check_chain(name, steps, known):
    available = set(known)
    for s in steps:
        source = s['source'] + '.tas'
        require(source in available, f'{name}: missing {source}')
        args = list(s['args'])
        if args[0] == 'flatmode':
            args.pop(0)
        else:
            args[0] += '.py'
        for a in args:
            require(re.fullmatch(r'[a-zA-Z0-9_.,@:+\-]+', a) and '..' not in a,
                    f'{name}: invalid argument {a}')
            if a.endswith('.py'):
                require((H / 'solver' / a).is_file(), f'{name}: missing program {a}')
        require(s['program'] + '.py' in args, f'{name}: incorrect program')
        if s['program'] in ('armPack516', 'edgeRun516', 'slopeBeam39', 'slopePack516'):
            i = args.index(s['source'])
            start, end, step, look = [int(args[i+k]) for k in (2, 3, 5, 6)]
            require(start < end and not ((start | end | step | look) & 1),
                    f'{name}: invalid 264 Hz paired window')
        if s['program'] == 'swapseg':
            donor = args[4] + '.tas'
            require(donor in available, f'{name}: missing donor {donor}')
        if args[0] == 'warm264.py':
            for donor in args[3].split(','):
                if donor != '-':
                    require(donor.split(':')[0] + '.tas' in available, f'{name}: missing donor {donor}')
        available.update(s['target'] + x for x in ('.tas', '0.tas', 'pad.tas'))


def verify(engine):
    from verify_mpair import verify as verify_mpair
    from sections.sections import verify as verify_sections
    from verify_jwh import verify as verify_jwh
    verify_mpair(engine)
    verify_sections()
    verify_jwh()
    index = read(CUTS / 'index.json')
    table = {x['seed'] + '.tas': x for x in index}
    require(len(table) == len(index) == len(list(CUTS.glob('s*/*.tas'))), 'Prefix list mismatch')
    seen, families = set(), set()
    for key, blob in archive.unpacked():
        require(key not in seen, 'Duplicate ' + key)
        seen.add(key)
        if key.endswith('.json'):
            families.add(key[:-5])
            continue
        raw = decode(blob)
        if key in table:
            m = table[key]
            cut, _, spans = movie_data(CUTS / m['path'], m, 264)
            require(digest(blob) == m['source_sha256'] and len(raw) == m['source_frames'] * 8,
                    'Archive source ' + key)
            require(raw[:len(cut)] == cut, 'Different prefix ' + key)
            require(m['last_frame'] == m['frames'] - 1 and
                    active(m['last_frame'], spans) == m['active_last_frame'], 'End frame ' + key)
            require(not m['recipe'] or m['recipe'] in resume.CAT, 'Missing recipe ' + key)
            if m['checked'] == 'player-r3':
                require(m['evidence']['inputSHA'] == m['sha256'] and
                        not m['evidence']['timer']['mismatches'], 'Player evidence ' + key)
    require(set(table) <= seen, 'Missing prefix sources')
    for p in (H / 'solver').glob('*.py'):
        ast.parse(p.read_text(encoding='utf8'), filename=p.name)
    for name, entry in resume.CAT.items():
        job = resume.batch(name)
        start = job['start']
        steps = list(job['steps'])
        require(start == entry['start'] and 0 <= start < entry['total'] == len(steps), 'Cursor ' + name)
        if name in resume.S2:
            for k in range(1, 10):
                steps.extend(sector2.windows(name, k, 26, job['steps'][0]))
            tag = sector2.PROFILES[name][0]
            require(steps[-1]['target'] == tag + 'r6', 'CP2 parent ' + name)
        check_chain(name, steps, seen)
        if start:
            check_chain(name, steps[start:], seen)
    print('OK', len(index), 'cuts,', len(seen) - len(families), 'archived inputs,',
          len(families), 'populations,', len(resume.CAT), 'recipe dependency checks', flush=True)
    v = HERE.parent / '8608-v18'
    native = read(v / 'evidence/player-r3.json')
    m = read(v / 'record.json')
    require(native['inputSHA'] == m['sha256'] and native['finish'] == m['finish'] and
            native['score'] == m['score'] and native['nativeFrames'] + 1 == m['frames'] and
            not native['timer']['mismatches'], 'Player manifest')
    with (v / 'waypoints.csv').open(encoding='utf8', newline='') as f:
        pts = {r['id']: r for r in csv.DictReader(f) if r['kind'] in ('point', 'life')}
    with (HERE / 'targets.csv').open(encoding='utf8', newline='') as f:
        targets = {r['id']: r for r in csv.DictReader(f)}
    require(len(pts) == 28 and pts.keys() == targets.keys(), 'Pickup target IDs')
    if engine:
        for i, m in enumerate(index, 1):
            with TemporaryDirectory() as tmp:
                dest = Path(tmp) / 'trace.csv'
                replay.simulate(engine, CUTS / m['path'], dest, level=13)
                require(digest(dest.read_bytes().replace(b'\r\n', b'\n')) == m['trace_sha256'],
                        'Trace changed for ' + m['seed'])
                print(f"  {i}/{len(index)} {m['seed']} matched {m['frames']} frames", flush=True)
