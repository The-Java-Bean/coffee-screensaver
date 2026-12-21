#!/usr/bin/env python3
"""Print frames of the screensaver as plain text.

usage: preview.py coffee.py ROWS COLS [SECONDS ...]
"""
import sys, time, importlib.util

if len(sys.argv) < 4:
    sys.exit(__doc__)
spec = importlib.util.spec_from_file_location('saver', sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.curses.color_pair = lambda n: n          # no real terminal needed
h, w = int(sys.argv[2]), int(sys.argv[3])
scene = m.Scene(); scene.nudge = 0
for dt in map(float, sys.argv[4:] or ['0']):
    scene.t0 = time.monotonic() - dt
    grid = [[' '] * w for _ in range(h)]
    def put(y, x, s, attr):
        for i, c in enumerate(s):
            if 0 <= y < h and 0 <= x + i < w:
                grid[y][x + i] = c
    scene.draw(put, h, w)
    print(f'--- t={dt}s')
    print('\n'.join(''.join(r).rstrip() for r in grid))
