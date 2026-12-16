"""Run exactly one recorded search window in a fresh interpreter."""
import os
from pathlib import Path
import re
import runpy
import sys

import fps264

if __name__ == '__main__':
    fps264.enable()
    noise = int(sys.argv[1])
    args = sys.argv[2:]
    folder = Path(__file__).resolve().parent
    if not __debug__:
        raise RuntimeError('Optimized Python disables guard assertions. Do not use -O.')
    if args[0] == 'flatmode':
        import flatmode
        flatmode.enable()
        args = args[1:]
    else:
        args[0] += '.py'
    for arg in args:
        if not re.fullmatch(r'[a-zA-Z0-9_.,@:+\-]+', arg) or '..' in arg:
            raise ValueError(arg)
    for arg in [x for x in args if x.endswith('.py')]:
        if not re.fullmatch(r'\w+\.py', arg) or not (folder / arg).is_file():
            raise ValueError(arg)
    if not args[0].endswith('.py') or args[0] == 'step.py':
        raise ValueError(args)
    if args[0] not in ('dualBridge516.py', 'quadHop516.py'):
        import boxes
        boxes.rng.seed(noise)
    sys.argv = args
    runpy.run_path(str(folder / args[0]), run_name='__main__')
