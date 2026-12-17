"""Cross-check the Mpair publication, the analysis copy and the TW3 prefix."""
from collections import Counter
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import compare
import replay
from tas import FRAME, active, decode, keys, pauses
from verify import digest, read, require

HERE = Path(__file__).resolve().parent


def table(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def gates_ok(path, gs, old, new):
    got = list(compare.compare(gs, old, new, 264))
    need = table(path)
    require(len(got) == len(need) > 0, 'Crossing count ' + path.name)
    for row, exp in zip(got, need):
        require(list(map(str, row)) == [exp[k] for k in compare.HEADER], 'Crossing at ' + row[0])


def verify(engine):
    rec = HERE.parent / '8616-Mpair'
    m = read(rec / 'record.json')
    short = decode((rec / m['tas']).read_bytes())
    padded = (rec / m['playback_tas']).read_bytes()
    require(digest(padded) == m['playback_sha256'] and m['frames'] + 48 == m['playback_frames'] and
            decode(padded) == short + FRAME.pack(1000/264, 0) * 48, 'Mpair neutral tail')
    proof = rec / 'evidence'
    x = read(proof / 'player-r3.json')
    require(x['inputSHA'] == m['playback_sha256'] and x['finish'] == m['finish'] and
            x['score'] == m['score'] and x['nativeFrames'] + 1 == m['frames'] and
            not x['timer']['mismatches'] and not x['agreement']['event_differences'],
            'Mpair R3 evidence')
    runs = read(proof / 'playbacks.json')['runs']
    require(Counter(r['mode'] for r in runs) == dict(r3=1, vckpr=1, ck=1, plain=2, r3off=2),
            'Mpair configurations')
    for r in runs:
        prefix = 'playback_' if r['extra_trailing_zero_inputs'] else ''
        energy, lives = r['last_observation'][-2:]
        require(r['input_sha'] == m[prefix+'sha256'] and r['inputs'] == m[prefix+'frames'] and
                r['finish'] - m['finish'] == r['delta_frames'] and
                energy + 200*lives + m['level_bonus'] == r['score'] == m['score'],
                'Playback ' + r['mode'])
    old = HERE.parent / '8608-v18'
    gs, base, _ = compare.reference(old, rec / 'gates.csv')
    _, full, _ = compare.reference(rec, None)
    gates_ok(rec / 'against-v18.csv', gs, base, full)
    ledger = table(HERE / 'pickups.csv')
    pts = {p['id']: p for p in table(rec / 'waypoints.csv') if p['kind'] == 'point'}
    require(len(ledger) == len(pts) == len(set(r['ph_row'] for r in ledger)) == 25,
            'Missing or duplicate PH rows')
    for row in ledger:
        name = row['point']
        require(pts[name]['frame'] == row['Mpair_award'], 'Pickup frame ' + name)
        for tag in ('Mpair', 'TW3'):
            a, b = row[tag+'_award'], row[tag+'_spent']
            if tag == 'TW3' and name in ('P54', 'P55'):
                require(not a and not b, 'TW3 ends before ' + name)
            else:
                require(int(b) - int(a) == int(name[1])-1, 'PH delay ' + tag + ' ' + name)
    d = HERE / 'TW3'
    movie = d / 'HS13-TW3-264Hz-wood-entry.tas'
    blob = movie.read_bytes()
    raw = decode(blob)
    spans = pauses(keys(raw))
    cut = read(d / 'dual.json')
    require(digest(blob) == cut['sha256'] and len(raw) == cut['frames']*FRAME.size and
            active(45864, spans) == 45018 and 45205 - active(45864, spans) == 187, 'TW3 cut')
    if engine:
        with TemporaryDirectory() as tmp:
            for mode, field in [('0.3.14', 'clock_0314'), ('0.3.4', 'clock_034')]:
                out = Path(tmp) / (mode+'.csv')
                replay.simulate(engine, movie, out, version=mode)
                require(digest(out.read_bytes().replace(b'\r\n', b'\n')) == cut[field],
                        'TW3 replay ' + mode)
                if mode == '0.3.14':
                    gates_ok(d / 'against-Mpair.csv', gs, full, (compare.read_trace(out), spans))
    print('OK Mpair playback tail, 7 game runs, 25 pickups, spatial comparisons and TW3',
          '(both TW3 clocks matched)' if engine else '(offline)', flush=True)
