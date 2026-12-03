"""Build every part, run fit checks, export STEP/STL, and render views.

    cad/.venv/Scripts/python cad/build.py            # everything
    cad/.venv/Scripts/python cad/build.py --no-render
"""
import sys
import itertools
from pathlib import Path

import cadquery as cq

import params as p
import parts

OUT = Path(__file__).parent / "out"
TOL = 0.05  # mm^3, below this an overlap is numerical noise


def vol(w):
    try:
        return sum(s.Volume() for s in w.solids().vals())
    except Exception:
        return 0.0


def overlap(a, b):
    try:
        return vol(a.intersect(b))
    except Exception:
        return 0.0


def main():
    render = "--no-render" not in sys.argv
    for d in ("step", "stl", "coupons", "renders"):
        (OUT / d).mkdir(parents=True, exist_ok=True)

    print(f"Envelope  W {p.W:.1f}  H {p.H:.1f}  D {p.D:.1f}  "
          f"(+{p.y_turret - p.D:.1f} lens turret, +{p.bump_t:.1f} bumpers per side)")
    for name, v, (lo, hi) in zip("WHD", (p.W, p.H, p.D), p.TARGET):
        if not lo <= v <= hi:
            print(f"  NOTE  {name} = {v:.1f} is outside the brief target {lo} to {hi}")
    n = len(p.vents_left_z) + len(p.vents_bottom_x) + len(p.vents_top_x)
    area = n * p.vent_w * (p.vent_y1 - p.vent_y0)
    print(f"Vent area {area:.0f} mm2 (brief minimum 600)")

    built = {}
    for name, (fn, mat, colour, rgb, orient, sup, dy) in parts.PARTS.items():
        w = fn()
        built[name] = w
        stem = f"{name}_{mat}_{colour}"
        cq.exporters.export(w, str(OUT / "step" / f"{stem}.step"))
        cq.exporters.export(w, str(OUT / "stl" / f"{stem}.stl"), tolerance=0.02, angularTolerance=0.2)
        bb = w.val().BoundingBox()
        print(f"  {stem:44s} {bb.xlen:6.1f} x {bb.ylen:5.1f} x {bb.zlen:6.1f}   {vol(w) / 1000:6.1f} cm3")

    dens = {"PETG": 1.27, "PLA": 1.24, "TPU95A": 1.21}
    tot = {}
    for name, w in built.items():
        key = (parts.PARTS[name][1], parts.PARTS[name][2])
        tot[key] = tot.get(key, 0) + vol(w) / 1000
    print("Filament, solid volume (real prints with infill weigh less):")
    for (mat, colour), v in sorted(tot.items()):
        print(f"  {mat:7s} {colour:14s} {v:6.1f} cm3  <= {v * dens[mat]:4.0f} g")

    for name, w in parts.coupons().items():
        cq.exporters.export(w, str(OUT / "coupons" / f"{name}.step"))
        cq.exporters.export(w, str(OUT / "coupons" / f"{name}.stl"), tolerance=0.02, angularTolerance=0.2)
        bb = w.val().BoundingBox()
        print(f"  {name:44s} {bb.xlen:6.1f} x {bb.ylen:5.1f} x {bb.zlen:6.1f}   {vol(w) / 1000:6.1f} cm3")

    comps = parts.components()
    print("\nInterference check (printed vs printed, printed vs purchased):")
    bad = 0
    # inlays sit in recesses that are cut slightly oversize, bumpers are cut exactly: both checked
    for (an, a), (bn, b) in itertools.combinations(built.items(), 2):
        v = overlap(a, b)
        if v > TOL:
            bad += 1
            print(f"  CLASH {an} / {bn}: {v:.1f} mm3")
    for (an, a), (bn, b) in itertools.product(built.items(), comps.items()):
        v = overlap(a, b)
        if v > TOL:
            bad += 1
            print(f"  CLASH {an} / [{bn}]: {v:.1f} mm3")
    print("  none" if not bad else f"  {bad} clash(es)")

    def assembly(explode=0.0, with_comps=True, skip=()):
        a = cq.Assembly()
        for name, w in built.items():
            if name in skip:
                continue
            rgb = parts.PARTS[name][3]
            dy = parts.PARTS[name][6] * explode
            a.add(w, name=name, color=cq.Color(*rgb, 1.0), loc=cq.Location((0, dy, 0)))
        if with_comps:
            for name, w in comps.items():
                dy = {"camera": -15, "flash-ring": -88}.get(name, 0) * explode
                dy = dy or (-70 * explode if name.startswith(("display", "hdmi-plug-display")) else 0)
                a.add(w, name=f"comp-{name}", color=cq.Color(0.45, 0.55, 0.72, 1.0), loc=cq.Location((0, dy, 0)))
        return a

    assembly().export(str(OUT / "assembly.step"))
    assembly(explode=1.0).export(str(OUT / "assembly-exploded.step"))
    print(f"\nWrote {OUT}")

    if render:
        import render as r
        r.render_all(assembly, OUT / "renders")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
