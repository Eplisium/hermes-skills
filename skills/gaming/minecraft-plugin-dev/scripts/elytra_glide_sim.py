#!/usr/bin/env python3
"""Quick model of a held elytra pull-up under MyEssentials `features.elytra.momentum` settings (26.3 glide maths, no ping).

Prints (blocks climbed, peak rise rate km/h) at 20/35/50 degree pitch for each config, so a tuning round can quote
before -> after numbers. Edit CONFIGS: (glide drag-cancel, climb-assist drag-cancel, assist seconds, assist push).
Usage: python3 elytra_glide_sim.py [start_kmh] [max_kmh]
"""
import math
import sys

CONFIGS = [(0.0, 0.0, 0, 0.0), (0.5, 0.65, 2, 0.01), (1.0, 1.0, 2, 0.0)]


def pullup(dc, adc, secs, push, pitch_deg, v0, cap, min_look_up=0.1):
    f = math.radians(-pitch_deg)                    # MC xRot: negative = looking up
    lx, ly, lz = 0.0, -math.sin(f), math.cos(f)
    vx, vy, vz = 0.0, 0.0, v0
    h = peak = 0.0
    budget = secs * 20
    for t in range(4000):
        d = math.hypot(lx, lz); e = math.hypot(vx, vz); k = math.cos(f) ** 2
        vy += 0.08 * (-1 + k * 0.75)
        if vy < 0:
            m = vy * -0.1 * k; vx += lx * m / d; vy += m; vz += lz * m / d
        m = e * (-math.sin(f)) * 0.04; vx += -lx * m / d; vy += m * 3.2; vz += -lz * m / d
        vx += (lx / d * e - vx) * 0.1; vz += (lz / d * e - vz) * 0.1
        vx *= 0.99; vy *= 0.98; vz *= 0.99
        assist = vy > 0 and ly >= min_look_up and budget >= 1
        if assist:
            budget -= 1
        c = max(dc, adc) if assist else dc         # same rule as ElytraMomentum.impulse
        vx += vx * (1 / 0.99 - 1) * c; vz += vz * (1 / 0.99 - 1) * c; vy += vy * (1 / 0.98 - 1) * c
        if assist and push > 0:
            vx += lx * push; vy += ly * push; vz += lz * push
        s = math.sqrt(vx * vx + vy * vy + vz * vz)
        if cap and s > cap:
            vx, vy, vz = (q * cap / s for q in (vx, vy, vz))
        h += vy; peak = max(peak, vy)
        if vy <= 0 and t > 5:
            break
    return round(h), round(peak * 72)            # blocks/tick * 72 = km/h


if __name__ == "__main__":
    start = float(sys.argv[1]) if len(sys.argv) > 1 else 216
    cap = float(sys.argv[2]) if len(sys.argv) > 2 else 216
    for cfg in CONFIGS:
        print(cfg, [pullup(*cfg, p, start / 72, cap / 72) for p in (20, 35, 50)])
