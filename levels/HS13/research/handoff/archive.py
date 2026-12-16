"""Restore job inputs, including the original non-playable tails and elite populations."""
from pathlib import Path
import hashlib
import json
import re
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
from tas import decode, encode


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def store(path, obj):
    part = path.with_name(path.name + '.partial')
    part.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    part.replace(path)


def unpacked(selected=None):
    # When resuming, do not mix an old suffix with a new cut .tas of the same name.
    known = set()
    for pack in ['prefix-sources.zip', 'donors.zip']:
        with zipfile.ZipFile(HERE / pack) as z:
            for key in z.namelist():
                if not re.fullmatch(r'[A-Za-z0-9_-]+\.tas', key) or key in known:
                    raise ValueError(f'Bad or duplicate archive member {key}')
                known.add(key)
                yield key, z.read(key)
    with zipfile.ZipFile(HERE / 'populations.zip') as z:
        families = json.loads(z.read('index.json'))
        for family, children in families.items():
            if not re.fullmatch(r'[A-Za-z0-9_-]+', family):
                raise ValueError(family)
            if selected is not None and family not in selected:
                continue
            data = z.read(family + '.keys')
            base = z.read(family + '.base')
            table = z.read(family + '.json')
            for i in range(len(json.loads(table))):
                key = family + str(i) + '.tas'
                if key not in children:
                    if key not in known:
                        raise ValueError('Missing recorded parent ' + key)
                    continue
                if key in known:
                    raise ValueError('Duplicate parent ' + key)
                lo, hi, start, sha = children[key]
                if not (0 <= lo <= hi <= len(base)//8 and 0 <= start <= len(data) - (hi-lo)):
                    raise ValueError(f'Invalid window in {key}')
                raw = bytearray(base)
                raw[lo * 8 + 4:hi * 8 + 4:8] = data[start:start + hi-lo]
                if digest(raw) != sha:
                    raise ValueError('Bad parent ' + key)
                yield key, encode(raw)
                known.add(key)
            yield family + '.json', table


def prepare(folder, selected=None, *, omit=()):
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise FileExistsError(f'Use an empty working directory, found {folder}')
    count = 0
    for name, data in unpacked(selected):
        if name in omit:
            continue
        with (folder / name).open('xb') as f:
            f.write(data)
        count += 1
    return count


def compare_saved(folder, target):
    # Check decoded bytes, not the platform's choice of DEFLATE representation.
    name = target + '.tas'
    for n, blob in unpacked({target[:-1]}):
        if n == name:
            if decode((folder / n).read_bytes()) != decode(blob):
                raise ValueError(f'Reproduced keys or frame duration differ for {name}')
            return True
    raise ValueError('Unknown reference ' + target)
