"""Regenerate the release checksums using the exact staged Git blobs."""
import hashlib
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def main():
    if Path(git('rev-parse', '--show-toplevel').decode().strip()).resolve() != ROOT:
        raise SystemExit('Run in a standalone records repository.')
    rows = []
    for row in git('ls-files', '--stage', '-z').split(b'\0'):
        if not row:
            continue
        item, path = row.split(b'\t', 1)
        mode, obj, stage = item.split()
        name = path.decode('utf8')
        if name == 'SHA256SUMS':
            continue
        if mode not in (b'100644', b'100755') or stage != b'0' or any(c in name for c in '\r\n\\'):
            raise ValueError('Unexpected entry ' + name)
        data = git('cat-file', 'blob', obj.decode())
        if data != (ROOT / name).read_bytes():
            raise ValueError('Working copy differs from staged data: ' + name)
        rows.append(f'{hashlib.sha256(data).hexdigest()}  {name}\n')
    if not rows:
        raise SystemExit('Stage the record files first.')
    with (ROOT / 'SHA256SUMS').open('w', encoding='utf8', newline='\n') as out:
        out.writelines(rows)
    print('Checksummed', len(rows), 'tracked files.')


if __name__ == '__main__':
    main()
