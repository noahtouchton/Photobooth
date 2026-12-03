"""PNG renders of the assembly (VTK, via cadquery.vis)."""
from cadquery.vis import show
import params as p

C = (p.W / 2, p.D / 2, p.H / 2)


def _shot(assy, path, pos, focus=C):
    show(assy, screenshot=str(path), interact=False, position=pos, focus=focus, viewup=(0, 0, 1),
         width=1600, height=1100, trihedron=False, gradient=False, bgcolor=(1, 1, 1), edges=False, fxaa=True, roll=0, elevation=0, azimuth=0)
    print(f"  render {path.name}")


def render_all(assembly, out):
    closed = assembly(with_comps=True)
    _shot(closed, out / "front.png", (C[0] + 170, -420, C[2] + 120))
    _shot(closed, out / "back.png", (C[0] - 170, 420, C[2] + 120))
    _shot(closed, out / "underside.png", (C[0] + 120, -260, C[2] - 380))
    _shot(assembly(with_comps=True, skip=("back-shell", "grip-panel", "stripe-inlay")),
          out / "internals-back.png", (C[0] - 120, 430, C[2] + 150))
    _shot(assembly(with_comps=True, skip=("screen-shell", "access-door", "display-bezel", "lens-insert",
                                          "diffuser", "foot-tall", "foot-short")),
          out / "internals-front.png", (C[0] + 120, -430, C[2] + 150))
    _shot(assembly(explode=1.0), out / "exploded.png", (C[0] + 520, -330, C[2] + 330), focus=(C[0], C[1] - 20, C[2]))
