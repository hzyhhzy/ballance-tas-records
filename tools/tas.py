"""Read or cut a legacy zlib .tas without changing its per-frame float bytes."""
import argparse
from pathlib import Path
import struct
import zlib

FRAME = struct.Struct('<fI')


def decode(blob):
    if len(blob) < 6:
        raise ValueError('Truncated TAS')
    length = int.from_bytes(blob[:4], 'little')
    if length % FRAME.size or not 0 < length <= 128 * 1024**2:
        raise ValueError('Invalid unpacked frame count')
    obj = zlib.decompressobj()
    frames = obj.decompress(blob[4:], length + 1)
    if not obj.eof or obj.unused_data or len(frames) != length:
        raise ValueError('Incomplete or trailing TAS data')
    return frames


def encode(frames):
    if not frames or len(frames) % FRAME.size:
        raise ValueError('Expected whole frames')
    return len(frames).to_bytes(4, 'little') + zlib.compress(frames)


def keys(frames):
    return [key for _, key in FRAME.iter_unpack(frames)]


def pauses(seq):
    taps = [i for i, m in enumerate(seq) if m & 128 and (not i or not seq[i-1] & 128)]
    if len(taps) % 2:
        raise ValueError('Unmatched pause key')
    return list(zip(taps[::2], taps[1::2]))


def active(i, spans):
    return i - sum(max(0, min(i, end) - start) for start, end in spans)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tas', type=Path)
    p.add_argument('--through', type=int, help='Last included zero-based frame')
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    buf = decode(a.tas.read_bytes())
    if a.through is not None:
        if a.output is None or not 0 <= a.through < len(buf) // 8:
            p.error('Use --output and a valid inclusive frame')
        buf = buf[:(a.through + 1) * 8]
    elif a.output is not None:
        p.error('Use --through with --output')
    seq = keys(buf)
    print('frames', len(seq), 'first dt (ms)', FRAME.unpack_from(buf)[0])
    print('pause ranges', pauses(seq))
    if a.output:
        with a.output.open('xb') as f:
            f.write(encode(buf))


if __name__ == '__main__':
    main()
