"""Check the JWH branch, including sample gating, input edits and native reports."""
import csv
import gzip
from pathlib import Path

import compare
from tas import FRAME, active, decode
from verify import digest, read, require
from verify_mpair import table, gates_ok

HERE = Path(__file__).resolve().parent
REC = HERE.parent / '8619-JWH'


def verify_threshold(m, raw):
    edge = read(REC / 'evidence/threshold.json')
    require(edge['source'] == m['sha256'] and len(edge['trials']) == 2, 'Threshold source')
    for j, trial in enumerate(edge['trials']):
        start, end, n = (trial[k] for k in ('begin', 'end_exclusive', 'frames'))
        require(0 <= start < end <= n <= m['frames'], 'Trial bounds')
        edited = bytearray(raw[:FRAME.size*n])
        for i in range(start, end):
            dt, key = FRAME.unpack_from(edited, i*FRAME.size)
            require(key == 6, 'Unexpected key before threshold adjustment')
            FRAME.pack_into(edited, i*FRAME.size, dt, trial['key_bits'])
        require(digest(edited) == trial['decoded_sha256'] and
                trial['finish'] == m['finish'] + 10 + j and
                trial['active_finish'] == active(trial['finish'], m['esc_pairs']),
                'Threshold trial input')
        for version in ('0.3.14', '0.3.4'):
            result = trial[version]
            require(result['score'] == m['score'] - j ==
                    result['energy'] + 200*m['lives'] + m['level_bonus'], 'Threshold score')


def verify():
    m = read(REC / 'record.json')
    proof = REC / 'evidence'
    raw = decode((REC / m['tas']).read_bytes())
    require(m['trailing_neutral_frames'] == 48 and m['trace_frames'] == 58121 and
            m['frames'] == 58169 and m['active_finish'] == 51213, 'JWH trace limits')
    verify_threshold(m, raw)
    dual = read(proof / 'dual.json')
    require(dual['sha256'] == m['sha256'] and dual['frames'] == m['trace_frames'] and
            dual['clock_0314'] == m['clock_sha256'] and
            dual['first_different_row_by_field'] == {'sr_api_ms': 922}, 'JWH dual clocks')
    native = read(proof / 'player-r3.json')
    require(native['inputSHA'] == m['sha256'] and native['recordingFrames'] == m['frames'] and
            native['nativeFrames'] + 1 == m['trace_frames'] and native['terminalCallbackOnly'] and
            native['finish'] == m['finish'] and native['score'] == m['score'] and
            native['clock'][:2] == [m['sr_last_change_frame'], m['sr_ms']] and
            not native['timer']['mismatches'] and not native['agreement']['event_differences'],
            'JWH native evidence')
    for name in ('scene', 'velocity', 'angular', 'energy', 'lives'):
        q = native['agreement'][name]
        require(q['samples'] > 0 and not q['different'] and not q['missing'], 'R3 ' + name)
    rows = read(proof / 'playbacks.json')['runs']
    stable = {'r3', 'vckpr', 'ck'}
    require(len(rows) == 11 and all(r['score'] == 8619 for r in rows), 'JWH game results')
    for mode, deltas in [('r3off', [0, 2, 2, 2]), ('plain', [0, 2, 2, 3])]:
        got = sorted(r['delta_frames'] for r in rows if r['mode'] == mode)
        require(got == deltas, 'JWH repeats ' + mode)
    require(stable | {'plain', 'r3off'} == {r['mode'] for r in rows}, 'JWH playback types')
    for r in rows:
        energy, lives = r['last_observation'][-2:]
        require(r['input_sha'] == m['sha256'] and r['inputs'] == m['frames'] and
                r['delta_frames'] == r['finish'] - m['finish'] and
                energy + 200*lives + m['level_bonus'] == r['score'], 'JWH playback totals')
        if r['delta_frames']:
            require(r['first_difference']['scene'] == 51798, 'JWH bridge divergence')
        if r['mode'] in stable:
            require(r['score'] == m['score'] and not r['delta_frames'] and
                    not r['first_difference'] and not r['event_difference_count'],
                    'JWH stable mode ' + r['mode'])
    with gzip.open(proof / 'clock.csv.gz', 'rt', encoding='utf8', newline='') as f:
        energy = [int(row['energy']) for row in csv.DictReader(f)]
    ledger = {r['point']: r['ph_row'] for r in table(HERE / 'pickups.csv')}
    points = {r['id']: r['frame'] for r in table(REC / 'waypoints.csv') if r['kind'] == 'point'}
    picked = table(REC / 'pickups.csv')
    require(len(picked) == 25 and {r['point'] for r in picked} == set(points) == set(ledger),
            'JWH points')
    for r in picked:
        name = r['point']
        a, b = int(r['award']), int(r['spent'])
        require(points[name] == r['award'] and ledger[name] == r['ph_row'] and
                0 < a <= b <= m['finish'] and energy[a] - energy[a-1] >= 90 and
                active(a, m['esc_pairs']) == int(r['award_active']) and
                active(b, m['esc_pairs']) == int(r['spent_active']), 'JWH ' + name)
    gates, trial, _ = compare.reference(REC, None)
    for folder, name in [('8608-v18', 'v18'), ('8616-Mpair', 'Mpair')]:
        _, base, _ = compare.reference(HERE.parent / folder, None)
        gates_ok(REC / ('against-' + name + '.csv'), gates, base, trial)
    previous = table(HERE.parent / '8616-Mpair/splits.csv')
    stages = table(REC / 'splits.csv')
    previous_lead = 0
    for old, new in zip(previous, stages, strict=True):
        lead = int(old['active_frame']) - int(new['active_frame'])
        require(lead == int(new['gain_over_Mpair']) and
                lead - previous_lead == int(new['sector_gain_over_Mpair']) and
                int(new['active_frame']) == active(int(new['frame']), m['esc_pairs']), 'JWH split')
        previous_lead = lead
    require(previous_lead == 393, 'JWH overall gain')
    print(f'OK JWH, {len(rows)} native checks, 25 pickups, {len(gates)} gates and two threshold inputs')
