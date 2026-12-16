"""Compare the first forward passage at a given helical track height, in HS13."""
import argparse
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
from compare import read_trace
from tas import active, decode, keys, pauses

# Same rail centre and pitch as handoff/solver/fastcoil5.py.
def phase(row):
    x, y, z, vx, vy, vz = row
    x -= 339.837
    z += 614.666
    r = math.hypot(x, z)
    h = -639.086 + 0.572957795 * math.atan2(z, x)
    h += 3.6 * round((y - h) / 3.6)
    return h, (x*vz - z*vx) / r, (x*vx + z*vz) / r, r, y


def at(rows, h, spans, begin=50950, end=52000):
    for i in range(max(1, begin), min(len(rows), end)):
        if not all(map(math.isfinite, rows[i-1] + rows[i])):
            continue
        a, b = phase(rows[i-1]), phase(rows[i])
        if a[0] < h <= b[0] and b[0]-a[0] < .5:
            k = (h-a[0]) / (b[0]-a[0])
            t = i - 1 + k
            return [t, active(t, spans), *[p + (q-p)*k for p, q in zip(a[1:], b[1:])]]
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('movie', type=Path)
    p.add_argument('trace', type=Path)
    p.add_argument('--height', type=float, default=-635)
    p.add_argument('--begin', type=int, default=50950)
    p.add_argument('--end', type=int, default=52000)
    args = p.parse_args()
    result = at(read_trace(args.trace), args.height, pauses(keys(decode(args.movie.read_bytes()))),
                args.begin, args.end)
    if result is None:
        p.error('No forward crossing in the chosen interval')
    print('raw,active,tangential_speed,radial_speed,radius,y')
    print(','.join(f'{x:.4f}' for x in result))


if __name__ == '__main__':
    main()
