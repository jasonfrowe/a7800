#!/usr/bin/env python3
"""Runs a cartridge in a built emulator, without a window, and looks at the picture.

    scripts/ci/smoke.py FOLDER    # with mame64 or mame64.exe in it

smoke.a78 is the starter game of llvm-mos-sdk-7800 (examples/atari7800/starter):
a ship over a scrolling map.
"""
import os
import struct
import subprocess
import sys
import tempfile
import zlib

here = os.path.dirname(os.path.abspath(__file__))
folder = os.path.abspath(sys.argv[1])
program = os.path.join(folder, 'mame64.exe' if os.name == 'nt' else 'mame64')


def colors(path):
    """How many different colors a PNG of 8-bit RGB has."""
    data = open(path, 'rb').read()
    at, packed = 8, b''
    while at < len(data):
        size, kind = struct.unpack('>I4s', data[at:at + 8])
        body = data[at + 8:at + 8 + size]
        if kind == b'IHDR':
            width, height, depth, color = struct.unpack('>IIBB', body[:10])
            assert (depth, color) == (8, 2), (depth, color)
        elif kind == b'IDAT':
            packed += body
        at += 12 + size
    raw, stride, seen = zlib.decompress(packed), width * 3, set()
    last = bytearray(stride)
    for y in range(height):
        kind, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:][:stride])
        for i in range(stride):
            a = line[i - 3] if i >= 3 else 0
            b, c = last[i], last[i - 3] if i >= 3 else 0
            p = a + b - c
            paeth = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
            line[i] = (line[i] + (0, a, b, (a + b) // 2, paeth)[kind]) & 255
        seen |= {bytes(line[i:i + 3]) for i in range(0, stride, 3)}
        last = line
    return len(seen)


def run(*options):
    print('+', *options, flush=True)
    p = subprocess.run([program, *options], cwd=folder, timeout=120, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(p.stdout[-2000:], flush=True)
    assert p.returncode == 0, f'exit code {p.returncode}'
    return p.stdout


assert 'savekey' in run('a7800', '-listslots')
with tempfile.TemporaryDirectory() as d:
    run('a7800', '-cart', os.path.join(here, 'smoke.a78'), '-video', 'none', '-nothrottle',
        '-seconds_to_run', '5', '-skip_gameinfo', '-nomouse', '-sound', 'none',
        '-snapshot_directory', d, '-nvram_directory', d, '-cfg_directory', d)
    shots = [os.path.join(p, f) for p, _, names in os.walk(d) for f in names if f.endswith('.png')]
    assert shots, 'no snapshot'
    found = colors(shots[0])
    print(f'{found} colors on the screen')
    assert found >= 5
