# -*- coding: utf-8 -*-

"""
最初的柏林噪声算法试验脚本。

用途：在写正式工具前，用 Python 快速统计不同倍频数、网格尺寸、振幅下
地形高度的最小值/最大值/均值/标准差，以此确定正式程序的默认参数。
本脚本不读写文件，只打印统计结果。

可独立运行：
    .venv/Scripts/python.exe 自动生成随机地形/pretests/prototype_noise.py
"""

import statistics

FRAC = 1024
GRADIENTS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1))


def tdiv(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def sample(x, z, freq, seed8):
    lx, rx = divmod(x, freq)
    lz, rz = divmod(z, freq)
    fx = rx * FRAC // freq
    fz = rz * FRAC // freq
    hx = lx % 256
    hz = lz % 256
    s37 = seed8 * 37
    hx1 = (hx + 1) % 256
    hz1 = (hz + 1) % 256
    h00 = (hx * 73 + hz * 151 + s37) % 256
    h10 = (hx1 * 73 + hz * 151 + s37) % 256
    h01 = (hx * 73 + hz1 * 151 + s37) % 256
    h11 = (hx1 * 73 + hz1 * 151 + s37) % 256

    def dot(h):
        gx, gy = GRADIENTS[h % 8]
        return tdiv(gx * fx + gy * fz, 2)

    d00 = dot(h00)
    d10 = dot(h10)
    d01 = dot(h01)
    d11 = dot(h11)

    def smooth(t):
        t2 = t * t // FRAC
        t3 = t2 * t // FRAC
        return 3 * t2 - 2 * t3

    sx = smooth(fx)
    sz = smooth(fz)
    a = d00 + tdiv((d10 - d00) * sx, FRAC)
    b = d01 + tdiv((d11 - d01) * sx, FRAC)
    return a + tdiv((b - a) * sz, FRAC)


def fractal(x, z, p):
    seed8 = p["seed"] % 256
    freq = p["scale"]
    amp = p["amplitude"]
    acc = 0
    for _ in range(p["octaves"]):
        acc += sample(x, z, freq, seed8) * amp
        freq = max(1, tdiv(freq * p["lacunarity"], 100))
        amp = tdiv(amp * p["persistence"], 100)
    return tdiv(p["base_height"] * FRAC + acc + 512, FRAC)


def stats(p, w=64, d=64):
    hs = [fractal(x, z, p) for x in range(w) for z in range(d)]
    return min(hs), max(hs), round(statistics.mean(hs), 2), round(statistics.pstdev(hs), 2)


for octs in (1, 2, 3, 4, 5):
    p = dict(seed=20231127, octaves=octs, scale=16, lacunarity=200,
             persistence=50, amplitude=16, base_height=32)
    print("oct", octs, stats(p))

print("--- scale sweep (oct=4) ---")
for sc in (4, 8, 12, 16, 24, 32):
    p = dict(seed=20231127, octaves=4, scale=sc, lacunarity=200,
             persistence=50, amplitude=16, base_height=32)
    print("scale", sc, stats(p))

print("--- amp sweep (oct=4, scale=16) ---")
for amp in (8, 12, 16, 24, 32):
    p = dict(seed=20231127, octaves=4, scale=16, lacunarity=200,
             persistence=50, amplitude=amp, base_height=32)
    print("amp", amp, stats(p))
