"""Translate the saved S2 relay templates using measured pose and pickup frames.

Every replacement changes inputs or the comparison horizon only. The next branch
worker reconstructs the world from the beginning of the selected .tas.
"""
from math import floor
from archive import HERE, read

BASE = read(HERE / 'sector2-windows.json')
# Tag, population, default generations, generations by leg, rail preference.
PROFILES = {
    's2-main': ('vah', 198, 27, {1:29, 2:31, 4:32, 5:29, 6:32, 7:31}, 2),
    's2-alt': ('vai', 211, 28, {2:34, 4:31, 5:31, 6:32}, 0),
    's2-shift': ('vaj', 212, 29, {2:34, 4:37, 5:31, 6:31}, 1),
}


def shift(leg, delta, last, row):
    pos = row[3]
    dx = [750.45-pos[2], 698.53-pos[2], 0, pos[0]+836.34, pos[0]+732.44,
          660.11-pos[2], 627.21-pos[2], 579.32-pos[2], 527.97-pos[2], 0][leg]
    if (pos[1] < -173 or leg == 0 and (not row[2] or row[-1] != 4)
            or leg == 2 and (not row[2] or not row[4])
            or leg == 3 and not row[2] or leg == 9 and not row[4]):
        raise ValueError(f'Leg {leg} missed its target. Inspect the winning row before continuing.')
    if leg == 2:
        proposal = 9260-row[4]
    elif leg == 9:
        proposal = 12189-row[4]
    else:
        start = int(last['args'][8])-14 if leg == 0 else delta
        proposal = start + dx * {0:8.1, 3:10.15, 4:8.42}.get(leg, 9.42)
    adjusted = 2*floor(proposal/2 + 0.5)
    if abs(adjusted - delta) > 66:
        raise ValueError(f'Leg {leg} changed alignment by more than 66 frames. Retune the previous window.')
    return adjusted


def windows(job, leg, delta, first):
    tag, cap, default_g, generations, rim = PROFILES[job]
    g = generations.get(leg, default_g)
    for j, line in enumerate(BASE[leg]):
        a = line.replace('ff',tag).replace('gkr',tag+'r').split()
        if leg == 3:
            a[3], a[4] = int(a[3])-delta, int(a[4])-delta
            a[6], a[7] = (33 if j else 35), 239
            program, source, target = a[:3]
        else:
            a[0], a[1], a[2], a[6] = 'warm264', int(a[1])+delta, cap, int(a[6])-delta
            if leg in (1,4,6):
                a[9], a[10] = g, int(a[10])+delta
                if leg == 4:
                    a[11] = rim
            elif leg in (2,7):
                a[7], a[10], a[11] = int(a[7])-delta, g, int(a[11])-delta
            elif leg == 5:
                a[8], a[10] = int(a[8])-delta, g
            elif leg in (8,9):
                a[7] = int(a[7])-delta
                a[8 if leg == 8 else 10] = g
            else:
                raise ValueError(leg)
            program, source, target = a[3:6]
            a.insert(3, f"sprintRTX516:{delta}:1," + first['args'][3].split(',',1)[1])
        yield dict(batch=f'{tag}S2leg{leg}T516', index=j, seed=first['seed']+486*leg+j,
                   args=list(map(str,a)), guard=None, source=source, target=target,
                   program=program.removesuffix('.py'))


def extend(cursor, pool):
    job = cursor['job']
    tag = PROFILES[job][0]
    leg = cursor['s2_leg']
    last, first = cursor['steps'][-1], cursor['steps'][0]
    row = read(pool / (last['target']+'.json'))[0]
    if leg == 10:
        if row[4] < 3110 or not row[5]:
            raise ValueError('CP2 settlement requirement missed')
        print('CP2', tag+'CP2.tas', 'raw', row[8], 'energy', row[4])
        return False
    old = cursor.get('s2_shift', int(first['args'][3].split(':')[1]))
    delta = shift(leg, old, last, row)
    leg += 1
    if leg < 10:
        more = list(windows(job, leg, delta, first))
    else:
        g = 12186-delta
        a = ['collect264',tag+'r60',tag+'CP2',g-219,g+62,3110,tag+'r6',456,g+104,8,5]
        more = [dict(batch=tag+'GateEnd516',index=0,seed=first['seed']+10455,
                     args=list(map(str,a)),guard=None,source=a[1],target=a[2],program=a[0])]
    print('Next leg',leg,'alignment',delta,flush=True)
    cursor['s2_leg'] = leg
    cursor['s2_shift'] = delta
    cursor['steps'].extend(more)
    return True
