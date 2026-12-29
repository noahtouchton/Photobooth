"""Assembly guide PDF: a picture of every part, the hardware list, and step-by-step assembly.

    cad/.venv/Scripts/python cad/guide.py            # renders + PDF
    cad/.venv/Scripts/python cad/guide.py --no-render   # PDF only, reuse the PNGs

Writes out/guide/*.png and out/assembly-guide.pdf. Needs reportlab (pip install reportlab).
"""
import sys
from datetime import date
from pathlib import Path

import cadquery as cq

import params as p
import parts
import tutorial

OUT = Path(__file__).parent / "out"
IMG = OUT / "guide"
PDF = OUT / "assembly-guide.pdf"

# Display colours. The real parts are mostly black, which renders as a silhouette,
# so black parts are drawn mid grey. The real colour is in the text next to each picture.
SHOW = {
    ("PETG", "black"): (0.46, 0.46, 0.49),
    ("PETG", "white"): (0.88, 0.87, 0.83),
    ("PLA", "galaxy-black"): (0.33, 0.35, 0.48),
    ("PLA", "galaxy-green"): (0.16, 0.52, 0.34),
    ("TPU95A", "black"): (0.24, 0.24, 0.26),
}
NEW = (0.95, 0.55, 0.15)      # parts added in the current step
OLD = (0.62, 0.62, 0.64)      # parts already in place
COMP = (0.45, 0.58, 0.80)     # purchased parts
COMP_NEW = (0.25, 0.45, 0.85)


def colour(name):
    _, mat, col, *_ = parts.PARTS[name]
    return SHOW[(mat, col)]


# ------------------------------------------------------------------ geometry helpers
_cache = {}


def part(name):
    if name not in _cache:
        _cache[name] = parts.PARTS[name][0]()
    return _cache[name]


_comps = None


def comp(name):
    global _comps
    if _comps is None:
        _comps = parts.components()
    return _comps[name]


def deployed(name):
    """A tilt foot swung down 90 degrees about its pin."""
    return part(name).rotate((0, p.foot_y, p.foot_z), (1, p.foot_y, p.foot_z), -90)


def bbox(items):
    bb = None
    for w, loc in items:
        b = w.val().BoundingBox() if loc is None else w.val().moved(loc).BoundingBox()
        bb = b if bb is None else bb.add(b)
    return bb


def shot(items, path, direction, dist=1.9, up=(0, 0, 1), size=(1400, 1000), focus=None):
    """items: list of (workplane, rgb, location or None)."""
    from cadquery.vis import show
    a = cq.Assembly()
    for i, (w, rgb, loc) in enumerate(items):
        a.add(w, name=f"i{i}", color=cq.Color(*rgb, 1.0), loc=loc or cq.Location())
    bb = bbox([(w, loc) for w, _, loc in items])
    c = focus or (bb.center.x, bb.center.y, bb.center.z)
    n = sum(d * d for d in direction) ** 0.5
    r = bb.DiagonalLength * dist
    pos = tuple(c[i] + direction[i] / n * r for i in range(3))
    show(a, screenshot=str(path), interact=False, position=pos, focus=c, viewup=up,
         width=size[0], height=size[1], trihedron=False, gradient=False, bgcolor=(1, 1, 1),
         edges=False, fxaa=True, roll=0, elevation=0, azimuth=0)
    print(f"  {path.name}")


def L(dx=0.0, dy=0.0, dz=0.0):
    return cq.Location((dx, dy, dz))


# view directions (from the target toward the camera)
SCREEN_SIDE = (0.55, -1.0, 0.6)     # looking at the screen face
BACK_SIDE = (-0.55, 1.0, 0.6)       # looking at the back face
INSIDE_SCREEN = (0.35, 1.0, 0.9)    # into the open screen shell, from above the seam
INSIDE_BACK = (0.35, -1.0, 0.9)     # into the open back shell
UNDER = (0.5, -0.9, -1.1)

# ------------------------------------------------------------------ part catalogue
# (card title, files, quantity, view direction, short description)
CATALOGUE = [
    ("screen-shell", ["screen-shell"], 1, SCREEN_SIDE,
     "Front half of the case. Holds the screen, lens, access door, tilt feet and the frame posts."),
    ("back-shell", ["back-shell"], 1, BACK_SIDE,
     "Back half of the case. Shutter button on top, charge port, grip panel and stripe on the back."),
    ("frame", ["frame"], 1, (0.6, 1.0, 0.7),
     "Inner plate. Bank cradle on one side, Raspberry Pi standoffs on the other."),
    ("bank-clamp", ["bank-clamp"], 1, (0.6, 1.0, 0.9),
     "Top rail that screws to the frame and holds the power bank in its cradle."),
    ("pi-riser", ["pi-riser"], 1, (0.6, -1.0, 0.7),
     "Screws to the frame's Pi standoffs. Its four pads back up the Pi, which plugs straight onto the display."),
    ("display-bezel", ["display-bezel"], 1, SCREEN_SIDE,
     "Screen surround. Its nose pokes through the screen shell; the display sits in its pocket."),
    ("display-clips", ["display-clips"], 1, (0.6, 1.0, 0.7),
     "Four clips (one file). They press the display into the bezel and share the bezel screws."),
    ("lens-insert", ["lens-insert"], 1, SCREEN_SIDE,
     "Lens bezel. Holds the flash ring and diffuser, and clamps through the shell wall."),
    ("ring-carrier", ["ring-carrier"], 1, (0.6, 1.0, 0.7),
     "Behind the lens insert. Centres the flash ring and carries the Camera Module 3 on four M2 inserts."),
    ("diffuser", ["diffuser"], 1, SCREEN_SIDE,
     "Thin white ring in front of the flash LEDs."),
    ("access-door", ["access-door"], 1, SCREEN_SIDE,
     "Door on the screen face over the microSD card and the power-bank ports."),
    ("foot-tall", ["foot-tall"], 1, (1.0, -0.6, 0.8),
     "Fold-out foot under the front edge: leans the camera back 15 degrees."),
    ("foot-short", ["foot-short"], 1, (1.0, -0.6, 0.8),
     "Fold-out foot under the front edge: leans the camera back 8 degrees."),
    ("stripe-inlay", ["stripe-inlay"], 1, BACK_SIDE,
     "Decorative strip that presses into the groove on the back face."),
    ("grip-panel", ["grip-panel"], 1, BACK_SIDE,
     "Soft panel that presses into the recess on the back, right-hand side."),
    ("bumpers", ["bumper-left-bottom", "bumper-left-top", "bumper-right-bottom", "bumper-right-top"], 4,
     SCREEN_SIDE, "Four corner guards. They stretch over the corners and hide the corner screws."),
]

PURCHASED = [
    ("Raspberry Pi 3B+", "with microSD card"),

    ("3.5 in HDMI display (MPI3508)", "85.5 x 60.6 mm board"),
    ("Raspberry Pi Camera Module 3 + its ribbon", "standard lens, 25 x 23.9 mm"),
    ("8-LED WS2812 flash ring", "26.8 mm across, 12.1 mm hole"),
    ("Anker 10,000 mAh power bank", "145.5 x 68.6 x 16.5 mm"),
    ("USB-A to right-angle micro-USB cable, 1 ft", "bank to Pi power; cable leaves the plug toward the back"),
    ("Panel-mount USB-C extension", "charge port to bank USB-C"),
    ("16 mm shutter button", "top of the back shell"),
    ("U-turn HDMI adapter", "joins the Pi and display HDMI sockets on the stacked edge"),
    ("Hookup wire + spade terminals", "button wires, soldered to the back of the Pi header"),
    ("80 mm of 1.75 mm filament", "pin for the tilt feet"),
]

SCREWS = [
    ("M3 x 12", 8, "closing the case, from the screen face", "back shell bosses"),
    ("M3 x 8", 4, "frame to screen shell posts", "screen shell posts"),
    ("M3 x 8", 2, "bank clamp to frame", "frame bosses"),
    ("M3 x 6", 2, "access door", "screen shell"),
    ("M3 + nut", 2, "panel USB-C through its ears", "none (nuts inside)"),
    ("M2.5 x 6", 4, "Pi riser to the frame's Pi standoffs", "frame standoffs"),
    ("M2.5 x 8", 4, "display bezel ears + display clips", "screen shell bosses"),
    ("M2.5 x 6", 2, "ring carrier to lens insert", "lens insert lobes"),
    ("M2 x 5", 4, "camera board to ring carrier", "ring carrier plate"),
]

INSERTS = [
    ("M3", len(p.closure), "back-shell", "closure bosses"),
    ("M3", len(p.frame_posts), "screen-shell", "frame posts"),
    ("M3", len(p.door_screws), "screen-shell", "access-door bosses"),
    ("M3", len(p.clamp_bosses), "frame", "bank-clamp bosses"),
    ("M2.5", len(p.pi_holes), "frame", "Pi standoffs"),
    ("M2.5", len(p.bez_ears), "screen-shell", "display bezel bosses"),
    ("M2.5", 2, "lens-insert", "two lobes on the back"),
    ("M2", 4, "ring-carrier", "camera holes, from the camera side"),
]


# ------------------------------------------------------------------ step pictures
def lens_parts(explode, new=True):
    k = explode
    c = NEW if new else OLD
    cc = COMP_NEW if new else COMP
    return [
        (part("lens-insert"), c, L(dy=-36 * k)),
        (part("diffuser"), c, L(dy=-24 * k)),
        (comp("flash-ring"), cc, L(dy=-12 * k)),
        (part("ring-carrier"), c, L(dy=0)),
        (comp("camera"), cc, L(dy=14 * k)),
    ]


def display_parts(explode, new=True):
    k = explode
    c = NEW if new else OLD
    return [
        (part("display-bezel"), c, L(dy=-0 * k)),
        (comp("display"), COMP_NEW if new else COMP, L(dy=14 * k)),
        (comp("pi-board"), COMP_NEW if new else COMP, L(dy=14 * k)),
        (comp("pi-ports"), COMP_NEW if new else COMP, L(dy=14 * k)),
        (comp("display-socket"), COMP_NEW if new else COMP, L(dy=14 * k)),
        (part("display-clips"), c, L(dy=28 * k)),
    ]


def frame_parts(explode, new=True):
    k = explode
    c = NEW if new else OLD
    cc = COMP_NEW if new else COMP
    return [
        (part("frame"), c, None),
        (comp("bank"), cc, L(dy=22 * k)),
        (part("bank-clamp"), c, L(dy=22 * k, dz=22 * k)),
        (part("pi-riser"), c, L(dy=-22 * k)),
    ]


def lean_angle(name):
    """Angle the camera actually leans back on a deployed foot, resting on the rear-bottom bumper edge."""
    import math
    py, pz = p.D + p.bump_t, -p.bump_t
    L = p.foot_len(p.feet[name][1])
    tip_z = p.foot_z - L
    return max(math.degrees(math.atan((tip_z - pz) / (y - py))) for y in (p.foot_y - p.foot_t / 2, p.foot_y + p.foot_t / 2))


def feet(new=True, deploy=False):
    c = NEW if new else OLD
    return [((deployed(n) if deploy else part(n)), c, None) for n in ("foot-tall", "foot-short")]


def render_all():
    IMG.mkdir(parents=True, exist_ok=True)
    print("Part pictures:")
    for title, files, _, view, _ in CATALOGUE:
        items = [(part(f), colour(f), None) for f in files]
        shot(items, IMG / f"part-{title}.png", view, dist=1.75, size=(900, 680))

    print("Step pictures:")
    ss = (part("screen-shell"), OLD, None)
    # 1 inserts: the three parts that take most of them
    shot([(part("screen-shell"), NEW, None)], IMG / "step-1.png", INSIDE_SCREEN, dist=1.45)
    # 2 lens module, exploded
    shot(lens_parts(1.0), IMG / "step-2.png", (1.0, -0.9, 0.7), dist=1.6)
    # 3 lens module into the shell
    shot([ss] + lens_parts(0.0), IMG / "step-3.png", INSIDE_SCREEN, dist=1.45)
    # 4 display stack, exploded above the shell
    shot([ss] + lens_parts(0.0, new=False) + display_parts(1.4), IMG / "step-4.png", INSIDE_SCREEN, dist=1.45)
    # 5 tilt feet, underside
    shot([ss] + lens_parts(0.0, new=False) + feet(deploy=True), IMG / "step-5.png", (0.45, -1.0, -0.45), dist=1.3)
    # 6 frame assembly, exploded
    shot(frame_parts(1.0), IMG / "step-6.png", (0.7, 1.0, 0.8), dist=1.55)
    # 7 frame assembly drops into the screen shell
    shot([ss] + lens_parts(0.0, new=False) + display_parts(0.0, new=False) + feet(new=False) +
         frame_parts(0.0) + [(comp("hdmi-link"), COMP_NEW, None), (comp("micro-usb-plug"), COMP_NEW, None),
                             (comp("micro-usb-cable"), COMP_NEW, None), (comp("usb-a-plug"), COMP_NEW, None)],
         IMG / "step-7.png", INSIDE_SCREEN, dist=1.45)
    # 8 back shell: button, charge port, trim
    shot([(part("back-shell"), OLD, None), (comp("button"), COMP_NEW, None), (comp("usbc-panel"), COMP_NEW, None),
          (part("stripe-inlay"), NEW, None), (part("grip-panel"), NEW, None)],
         IMG / "step-8a.png", BACK_SIDE, dist=1.45)
    shot([(part("back-shell"), OLD, None), (comp("button"), COMP_NEW, None), (comp("usbc-panel"), COMP_NEW, None)],
         IMG / "step-8b.png", INSIDE_BACK, dist=1.45)
    # 9 close the case: everything grey, the back shell coming down
    every = [(part(n), OLD, None) for n in parts.PARTS
             if not n.startswith("bumper") and n not in ("back-shell", "access-door", "stripe-inlay", "grip-panel")]
    shot(every + [(part("back-shell"), NEW, L(dy=45))], IMG / "step-9.png", (1.0, -0.6, 0.55), dist=1.3)
    # 10 bumpers + door
    shot([(part(n), OLD, None) for n in parts.PARTS if not n.startswith("bumper") and n != "access-door"] +
         [(part(n), NEW, None) for n in parts.PARTS if n.startswith("bumper")] +
         [(part("access-door"), NEW, L(dy=-25))], IMG / "step-10.png", SCREEN_SIDE, dist=1.25)

    print("Finished views:")
    real = [(part(n), colour(n), None) for n in parts.PARTS]
    seen = [(comp(n), COMP, None) for n in ("display", "camera", "flash-ring", "button", "usbc-panel")]
    shot(real + seen, IMG / "done-front.png", SCREEN_SIDE, dist=1.7)
    shot(real + seen, IMG / "done-back.png", BACK_SIDE, dist=1.7)
    # leaning on the tall foot: rotate about the rear-bottom bumper edge
    lean = [(w, rgb, None) for w, rgb, _ in real if True]
    lean = [(part(n), colour(n), None) for n in parts.PARTS if n != "foot-tall"] + \
           [(deployed("foot-tall"), colour("foot-tall"), None)]
    pivot = (0, p.D + p.bump_t, -p.bump_t)
    ang = lean_angle("foot-tall")
    tilt = cq.Location(pivot) * cq.Location(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -ang) *         cq.Location((-pivot[0], -pivot[1], -pivot[2]))
    table = parts.box(p.W - 5, p.W + 1, -60, p.D + 40, -p.bump_t - 1.2, -p.bump_t)
    shot([(w, rgb, tilt) for w, rgb, _ in lean] + [(table, (0.35, 0.30, 0.25), None)],
         IMG / "done-lean.png", (1.0, 0.0, 0.0), dist=3.2, size=(2400, 1700))
    exploded = [(part(n), colour(n), L(dy=parts.PARTS[n][6])) for n in parts.PARTS]
    shot(exploded, IMG / "done-exploded.png", (1.0, -0.65, 0.65), dist=1.5)


# ------------------------------------------------------------------ PDF
STEPS = [
    ("Set the heat-set inserts", ["step-1.png"], [
        "Press every insert in with a soldering iron at about 230 C (PETG). Let each one cool before moving on.",
        "Screen shell: 4 x M3 in the frame posts, 2 x M3 for the access door, 4 x M2.5 in the display bezel bosses.",
        "Back shell: 8 x M3 in the closure bosses.",
        "Frame: 2 x M3 for the bank clamp, 4 x M2.5 in the Pi standoffs (from the Pi side). The Pi riser screws to these.",
        "Lens insert: 2 x M2.5 in the lobes on its back. Ring carrier: 4 x M2 in the flat camera face of the plate.",
        "Check each insert sits flush or slightly below the surface. A proud insert stops parts seating.",
    ], "If an insert spins or a boss cracks, write down which one. The pilot holes are a first guess."),
    ("Build the lens module", ["step-2.png"], [
        "Lay the Camera Module 3 face down on the flat back of the ring carrier, lens through the square hole, ribbon edge toward the slot side. Screw it on with 4 x M2 x 5.",
        "Drop the flash ring into the collar on the front, LEDs facing out, solder pads turned toward the slot. Feed its three wires back through the slot.",
        "Lay the diffuser on the collar, over the ring.",
        "Leave the camera ribbon and the ring wires loose for now.",
    ], "Orange = parts in this step. Blue = purchased parts. Grey = already fitted."),
    ("Fit the lens module to the screen shell", ["step-3.png"], [
        "Push the lens insert into the round hole in the screen shell from the outside. Its flange sits on the face.",
        "From the inside, push the ring carrier's collar into the lens insert, slot toward the display. The plate spans the two lobes.",
        "Screw through the plate into the lens insert lobes with 2 x M2.5 x 6. The shell wall is clamped between them.",
        "Check the lens sits centred in the window and the ring wires are not pinched.",
    ], None),
    ("Fit the display", ["step-4.png"], [
        "From the inside of the screen shell, drop the display bezel in so its nose comes out through the opening.",
        "Its four ears sit on the four screw bosses.",
        "Get the Pi and display ready on the bench first (tutorial section F): wires soldered to the back of the Pi header, camera ribbon in the Pi, display plugged onto the Pi, U-turn HDMI adapter fitted.",
        "Lay the display, with the Pi on its back, in the bezel pocket, glass down, header edge toward the BOTTOM of the camera.",
        "Put a clip over each ear and screw down with 4 x M2.5 x 8 through clip and ear into the boss.",
        "Turn the shell over and check the lit area is centred in the window.",
    ], "The display sits upside down compared with the first design. Turn the picture and touch 180 degrees in software."),
    ("Fit the tilt feet", ["step-5.png"], [
        "Cut 80 mm of 1.75 mm filament.",
        "Line up both feet in their pockets under the front edge, tall foot on the left as you look at the screen.",
        "Slide the filament through both feet, then press it up into the groove until it snaps in.",
        "Each foot should swing down to 90 degrees and stop. Fold them away again before carrying on.",
    ], "Use one foot at a time. The camera leans back on that foot and the two rear bumpers."),
    ("Build the frame assembly", ["step-6.png"], [
        "Stand the power bank on its long edge in the frame cradle: port end toward the open right-hand bay, LED face away from the frame, button on top.",
        "Lay the bank clamp along the top and screw it to the frame with 2 x M3 x 8. The notch goes over the bank button.",
        "On the other side, screw the Pi riser to the four Pi standoffs with M2.5 x 6, pads facing away from the frame.",
    ], None),
    ("Cable up and drop the frame in", ["step-7.png"], [
        "Plug the right-angle micro-USB into the Pi (top edge), cable pointing toward the back.",
        "Lower the frame assembly onto the four posts, riser side down. The riser pads land behind the Pi's four holes.",
        "Screw the frame to the posts with 4 x M3 x 8.",
        "Plug the USB-A end into the bank. Coil the spare length in the bay.",
    ], "The riser pads stop just short of the Pi. If the stack rattles, stick a little foam tape on the pads."),
    ("Prepare the back shell", ["step-8a.png", "step-8b.png"], [
        "Mount the shutter button through the hole in the top face and tighten its nut inside.",
        "Mount the panel USB-C in the charge-port cutout on the back face with 2 x M3 screws and nuts inside.",
        "Press the stripe inlay into its groove and the grip panel into its recess on the outside.",
    ], "The outer USB-C nut sits about 2 mm from the side wall. Use a nut driver or needle-nose pliers."),
    ("Close the case", ["step-9.png"], [
        "Push the button wires (already soldered to the Pi) onto the button's terminals, and plug the panel USB-C lead into the bank's USB-C port.",
        "Leave the button and charge wire loops in the plug bay on the right.",
        "Bring the back shell down onto the screen shell. The tongue on the screen shell goes into the groove on the back shell.",
        "Turn it over and drive the 8 x M3 x 12 closure screws in from the screen face. Snug, not tight.",
    ], "Nothing should be forced. If the shells will not meet, a cable is caught on the seam."),
    ("Bumpers, microSD and door", ["step-10.png"], [
        "Stretch a bumper over each corner. They cover the four corner screws.",
        "Insert the microSD card through the access door opening (tweezers help, it sits 6 mm in).",
        "Screw the access door on with 2 x M3 x 6.",
        "Charge through the USB-C port on the back. Charge state is only visible with the back shell off.",
    ], None),
]


def build_pdf():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                    Table, TableStyle)
    from PIL import Image as PILImage

    ss = getSampleStyleSheet()
    ink = colors.HexColor("#1d1d1f")
    mute = colors.HexColor("#5f6368")
    accent = colors.HexColor("#e8831f")
    rule = colors.HexColor("#d9d9de")
    H1 = ParagraphStyle("H1", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=26, leading=30,
                        textColor=ink, alignment=0, spaceAfter=4)
    H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=16, leading=20,
                        textColor=ink, spaceBefore=2, spaceAfter=8)
    BODY = ParagraphStyle("B", parent=ss["BodyText"], fontName="Helvetica", fontSize=9.5, leading=13, textColor=ink)
    SMALL = ParagraphStyle("S", parent=BODY, fontSize=8, leading=10.5, textColor=mute)
    TBL = ParagraphStyle("T", parent=BODY, fontSize=8.5, leading=10.5)
    CARD_T = ParagraphStyle("CT", parent=BODY, fontName="Helvetica-Bold", fontSize=10, leading=12)
    NOTE = ParagraphStyle("N", parent=BODY, fontSize=9, leading=12, textColor=colors.HexColor("#7a4a10"),
                          backColor=colors.HexColor("#fdf1e3"), borderPadding=(5, 6, 5, 6), spaceBefore=6)

    W, H = letter
    M = 16 * mm
    CW = W - 2 * M

    def img(name, width):
        path = IMG / name
        with PILImage.open(path) as im:
            # trim white margins so pictures fill their slot
            bg = PILImage.new(im.mode, im.size, (255, 255, 255) if im.mode == "RGB" else (255, 255, 255, 255))
            from PIL import ImageChops
            box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 8 else 0).getbbox()
            if box:
                pad = 12
                box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
                trimmed = IMG / f"_trim-{name}"
                im.crop(box).save(trimmed)
                path = trimmed
                w, h = box[2] - box[0], box[3] - box[1]
            else:
                w, h = im.size
        return Image(str(path), width=width, height=width * h / w)

    def img_fit(name, width, max_h):
        i = img(name, width)
        if i.drawHeight > max_h:
            s = max_h / i.drawHeight
            i.drawWidth *= s
            i.drawHeight = max_h
        return i

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(mute)
        canvas.drawString(M, 10 * mm, "Photobooth camera - assembly guide")
        canvas.drawRightString(W - M, 10 * mm, f"Page {doc.page}")
        canvas.setStrokeColor(rule)
        canvas.line(M, 13 * mm, W - M, 13 * mm)
        canvas.restoreState()

    story = []
    # ---- cover
    story += [Paragraph("Photobooth camera", H1),
              Paragraph("Assembly guide", ParagraphStyle("sub", parent=H2, textColor=mute, fontName="Helvetica")),
              Paragraph(f"Generated from the CAD model on {date.today():%d %B %Y}. Envelope "
                        f"{p.W:.1f} x {p.H:.0f} x {p.D:.1f} mm. 18 printed files, 15 part types.", SMALL),
              Spacer(1, 6 * mm),
              img_fit("done-front.png", CW, 105 * mm), Spacer(1, 4 * mm)]
    story.append(Table([[img_fit("done-lean.png", CW / 2 - 4 * mm, 62 * mm), img_fit("done-back.png", CW / 2 - 4 * mm, 62 * mm)],
                        [Paragraph(f"On a table, leaning back on the tall foot (about {lean_angle('foot-tall'):.0f} degrees; "
                                   f"the short foot gives about {lean_angle('foot-short'):.0f}).", SMALL),
                         Paragraph("Back: shutter button on top, charge port, grip panel, stripe.", SMALL)]],
                       colWidths=[CW / 2, CW / 2], style=[("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                                                          ("ALIGN", (0, 0), (-1, 0), "CENTER")]))
    story.append(Paragraph(
        "<b>Check the coupons first.</b> The HDMI ribbon plug is measured (2026-12-06) and the case depth is set by it. "
        "Print and test-fit the coupons before the two shells and the bumpers.", NOTE))
    story.append(PageBreak())

    # ---- part catalogue
    story.append(Paragraph("Printed parts", H2))
    story.append(Paragraph("STL files are in <font face='Courier'>cad/out/stl/</font>, named "
                           "<font face='Courier'>partname_material_colour.stl</font>. Pictures show black parts in grey "
                           "so the shape reads; the real colour is listed under each one.", SMALL))
    story.append(Spacer(1, 4 * mm))
    cols = 3
    cw = CW / cols
    cards = []
    for title, files, qty, _, desc in CATALOGUE:
        _, mat, col, _, orient, sup, _ = parts.PARTS[files[0]]
        bb = part(files[0]).val().BoundingBox()
        fname = f"{files[0]}_{mat}_{col}.stl" if len(files) == 1 else "bumper-*_TPU95A_black.stl (4 files)"
        cards.append([
            img_fit(f"part-{title}.png", cw - 8 * mm, 38 * mm),
            Paragraph(f"{title}  <font color='#e8831f'>x{qty}</font>", CARD_T),
            Paragraph(f"<font face='Courier' size='7'>{fname}</font>", SMALL),
            Paragraph(f"<b>{mat} {col.replace('-', ' ')}</b>  -  {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm", SMALL),
            Paragraph(desc, SMALL),
            Paragraph(f"Print: {orient}. Supports: {sup}.", SMALL),
        ])
    rows = [cards[i:i + cols] for i in range(0, len(cards), cols)]
    for r in rows:
        while len(r) < cols:
            r.append("")
        t = Table([r], colWidths=[cw] * cols)
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0, colors.white),
                               ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                               ("LINEBELOW", (0, 0), (-1, -1), 0.5, rule)]))
        story.append(t)
    story.append(PageBreak())

    # ---- hardware
    story.append(Paragraph("Hardware and purchased parts", H2))

    def table(head, rows, widths):
        data = [[Paragraph(f"<b>{h}</b>", SMALL) for h in head]] + \
               [[Paragraph(str(c), TBL) for c in row] for row in rows]
        t = Table(data, colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.8, ink), ("LINEBELOW", (0, 1), (-1, -1), 0.4, rule),
                               ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1.5),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5)]))
        return t

    story.append(Paragraph("Screws", CARD_T))
    story.append(table(["Screw", "Qty", "Where", "Goes into"], SCREWS, [22 * mm, 12 * mm, 78 * mm, CW - 112 * mm]))
    tot = {}
    for s, n, *_ in SCREWS:
        tot[s] = tot.get(s, 0) + n
    story.append(Paragraph("Totals: " + ", ".join(f"{s} x {n}" for s, n in tot.items()), SMALL))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Heat-set inserts", CARD_T))
    story.append(table(["Size", "Qty", "Part", "Location"], INSERTS, [22 * mm, 12 * mm, 40 * mm, CW - 74 * mm]))
    itot = {}
    for s, n, *_ in INSERTS:
        itot[s] = itot.get(s, 0) + n
    story.append(Paragraph("Totals: " + ", ".join(f"{s} x {n}" for s, n in itot.items()) +
                           f". Insert sizes: M3 {p.ins_m3_od} x {p.ins_m3_len}, M2.5 {p.ins_m25_od} x {p.ins_m25_len}, "
                           f"M2 {p.ins_m2_od} x {p.ins_m2_len} mm (OD x length).", SMALL))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Purchased parts", CARD_T))
    story.append(table(["Part", "Notes"], PURCHASED, [62 * mm, CW - 62 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("Tools", CARD_T))
    story.append(Paragraph("Soldering iron with an insert tip, hex/Phillips drivers for M2 to M3, needle-nose pliers, "
                           "tweezers, flush cutters.", BODY))
    story.append(PageBreak())

    # ---- steps
    story.append(Paragraph("Colour key for the step pictures: <font color='#e8831f'><b>orange</b></font> = printed "
                           "parts added in that step, <font color='#3f73d9'><b>blue</b></font> = purchased parts, "
                           "<font color='#8e8e93'><b>grey</b></font> = already fitted.", SMALL))
    story.append(Spacer(1, 3 * mm))
    for i, (title, pics, lines, note) in enumerate(STEPS, 1):
        head = Paragraph(f"<font color='#e8831f'>Step {i}</font>  {title}", H2)
        if len(pics) == 1:
            pic = img_fit(pics[0], CW * 0.7, 62 * mm)
        else:
            pic = Table([[img_fit(n, CW / 2 - 4 * mm, 58 * mm) for n in pics]], colWidths=[CW / 2] * 2,
                        style=[("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")])
        body = [Paragraph(f"<b>{n}.</b>  {t}", BODY) for n, t in enumerate(lines, 1)]
        block = [head, pic, Spacer(1, 3 * mm)] + body
        if note:
            block.append(Paragraph(note, NOTE))
        block.append(Spacer(1, 6 * mm))
        story.append(KeepTogether(block))

    # ---- exploded + checks
    story.append(PageBreak())
    story.append(Paragraph("Exploded view", H2))
    story.append(img_fit("done-exploded.png", CW, 120 * mm))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("Before closing up, check", CARD_T))
    for t in [
        "CSI ribbon is not kinked where it folds over the top edge of the Pi.",
        "The U-turn HDMI adapter is fully seated in both sockets and the display is pushed all the way onto the header.",
        "The micro-USB power plug has room above the Pi (it is the tightest bend in the case).",
        "Button and charge-port wires are not lying on the seam.",
        "The power bank button can be reached through the notch in the bank clamp.",
        "Selfie preview: mirror the live view in software so it feels like a mirror. Do not mirror the saved photo.",
    ]:
        story.append(Paragraph(f"-  {t}", BODY))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("Still open in the model: HDMI plug stand-out when plugged in (estimated 9 mm), "
                           "display lit-area offset (check on the display coupon), panel USB-C lead plug length, "
                           "tipping margin at 15 degrees (estimated, not measured).", NOTE))

    # ---- full build tutorial
    story.append(PageBreak())
    story.append(Paragraph("Full build tutorial", H1))
    story.append(Paragraph("From files to a working camera: print, test-fit, set up the Pi, wire, assemble, power on. "
                           "Pin numbers follow the display vendor's driver and the design brief.", SMALL))
    story.append(Spacer(1, 4 * mm))
    for title, intro, blocks in tutorial.SECTIONS:
        story.append(Paragraph(title, ParagraphStyle("H2K", parent=H2, keepWithNext=1)))
        if intro:
            story.append(Paragraph(intro, ParagraphStyle("BK", parent=BODY, keepWithNext=1)))
            story.append(Spacer(1, 2 * mm))
        for b in blocks:
            kind = b[0]
            if kind == "steps":
                for n, t in enumerate(b[1], 1):
                    story.append(Paragraph(f"<b>{n}.</b>  {t}", BODY))
                    story.append(Spacer(1, 1 * mm))
            elif kind == "bullets":
                for t in b[1]:
                    story.append(Paragraph(f"-  {t}", BODY))
            elif kind == "note":
                story.append(Paragraph(b[1], NOTE))
            elif kind == "table":
                story.append(table(b[1], b[2], [f * CW for f in b[3]]))
            story.append(Spacer(1, 2.5 * mm))
        story.append(Spacer(1, 3 * mm))

    doc = SimpleDocTemplate(str(PDF), pagesize=letter, leftMargin=M, rightMargin=M, topMargin=M, bottomMargin=18 * mm,
                            title="Photobooth camera - assembly guide", author="Photobooth CAD")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    for f in IMG.glob("_trim-*"):
        f.unlink()
    print(f"Wrote {PDF}")


if __name__ == "__main__":
    if "--no-render" not in sys.argv:
        render_all()
    build_pdf()
