# Camera enclosure CAD — first pass

Parametric CadQuery model of the enclosure in the design brief (2026-11-11).
This is a layout-complete first pass. Nearly every dimension is now measured (2026-11-11). The open items are listed
under "Still open" below. Do not print shells from it yet: measure, update `params.py`,
rebuild, then print the coupons.

**Layout change 2026-11-11: the screen and the lens are on the same face**, so the
camera can sit on a table and show you the shot. Two fold-out feet under the
front edge lean it back 8 or 15 degrees. Part names changed with this:
`screen-shell` (was rear-shell), `back-shell` (was front-shell), `access-door`
(was rear-door). The lens insert, ring carrier and diffuser kept their shape,
mirrored onto the screen face. The lens coupon is new.

## Rebuild

```bash
cad/.venv/Scripts/python cad/build.py
```

Assembly guide PDF (part pictures, hardware list, steps, and a full print-wire-assemble tutorial from `tutorial.py`), after `build.py`:

```bash
cad/.venv/Scripts/python cad/guide.py
```

It writes `out/assembly-guide.pdf` and needs `reportlab` in the venv.

`params.py` is the Section 8 parameter table. `parts.py` holds the geometry,
`build.py` exports and runs the interference check, `render.py` makes the PNGs.

Output in `out/`: `step/` and `stl/` (one file per part, `partname_material_color`),
`coupons/`, `renders/`, plus `assembly.step` and `assembly-exploded.step`.

## Where it stands

| | Model | Brief target |
|---|---|---|
| Width | 211.5 mm | 150 to 160 |
| Height | 118 mm | 105 to 115 |
| Depth | 76.2 mm (+6.5 lens turret) | 55 to 65 |
| Vent area | 770 mm² | 600 minimum |
| Closure screws | 8 x M3 | 6 to 8 |

All three are over target. Depth grew 4 mm when the display was separated from
the Pi (see below), and 6.7 mm more when the real HDMI ribbon plug was measured
(2026-12-06): its adapter board stands 14.7 mm off the display. Height is now set by the micro-USB power plug and its bend
above the Pi, not by the lens, so a right-angle micro-USB plug would let it drop. Width is the measured bank (145.5 mm long, ports on a short end)
plus 13 mm for the left closure bosses plus the 47 mm plug bay the brief's cable
rule requires (USB-A overmold + 25 mm bend radius). The bank alone with two
walls is 151.5 mm, so the 150 to 160 target cannot be met with this bank.
Right-angle plugs on both bank leads would cut the bay to roughly 18 mm, about
183 mm wide. A bank near 105 mm long would bring it to about 170.

**Decision 2026-11-11: keep 211.5 mm** with this bank and the straight plugs.

Interference check: no clashes between printed parts, or between printed parts
and the stand-in components. Cables and wires are not modelled.

## Layout decisions

- **Screen face is the front.** Screen, lens, flash ring and the access door all
  face the subject. The back face is plain: stripe, grip panel, charge port.
- **Bank stands on its long edge against the back wall**, not flat on the floor.
  Lying flat needs about 76 mm of depth for a 68 mm wide bank. On edge it stays
  in the lower 75 mm of the case and keeps depth down.
- **Frame plate** sits between the bank (back) and the Pi stack (screen side) and
  screws to four posts in the screen shell. Bank, Pi and shim come out as one
  assembly. The camera board rides on the ring carrier behind the lens insert,
  per brief section 4 item 5, so the lens stays centred in the ring.
- **Lens turret is left of the screen**, level with the screen centre (x 42,
  z 59). It uses the free volume beside the Pi. The lens is about 75 mm to the
  side of the screen centre, so eyes looking at the screen read as looking
  slightly off-lens.
- **Display is separate from the Pi** (update 2026-11-11). It sits in the bezel
  pocket in the screen shell, held by four clips on the bezel screws, and connects
  to the shim by 8 jumpers plus an HDMI cable. Its header edge is up, above the
  Pi's HDMI plug, which centres the screen vertically on its face. The
  display's own HDMI plug points down between the display and the Pi stack, and
  that plug's thickness is what sets the gap between them.
- **Pi is rotated** so the microSD end faces the plug bay on the viewer's right,
  GPIO edge down, power and HDMI edge up. One door on the screen face then
  reaches the card and the bank's port end.
- **Lens turret** stands 6.5 mm proud of the screen face and is the first contact
  face-down. The rim is 2 mm ahead of the lens. Bumpers stand 1.5 mm proud
  everywhere else and cover the four corner closure screws.
- **Shutter button** is on the top face, viewer's right, in the back shell.
- **Charge port** is on the back face, upper right as seen from the screen side,
  so a charging cable leaves away from the subject.
- **Tilt feet.** Two feet (32 mm wide) fold out of pockets under the front edge
  and stand at 90 degrees against the pocket roof. The short one leans the
  camera back 8 degrees, the tall one 15. Both pivot on one 80 mm length of
  1.75 mm filament that snaps up into a groove in the base. Use one foot at a
  time. The camera rests on that foot and the two rear bumpers.

## Filament plan (changed 2026-11-11)

Built around the filament already owned, plus two rolls to buy. This replaces
the brief's ASA Retro Cream scheme.

| Filament | Status | Used for | Solid volume |
|---|---|---|---|
| PETG white or natural | **buy**, smallest spool | diffuser only | 1 cm3 |
| TPU 95A black | **buy** | 4 bumpers, grip panel | 50 cm3, at most 60 g |
| PETG black | owned | both shells, frame, bank clamp, ring carrier, display clips, lens insert, two tilt feet | 320 cm3, at most 410 g |
| PLA galaxy black | owned | display bezel | 7 cm3 |
| PLA galaxy green | owned | access door, stripe inlay | 5 cm3 |

The three coupons add about 82 g of black PETG. Check there is roughly 500 g of
black PETG on the roll before starting. If not, make the second bought roll
black PETG and cut the diffuser from any translucent sheet instead.

PLA is trim only. No PLA part holds an insert, takes a drop, or carries
electronics. PETG shells soften at a lower temperature than the ASA in the
brief, so do not leave the camera on a car dashboard in summer.

## Parts

| Part | Material, colour | Print orientation | Supports |
|---|---|---|---|
| back-shell | PETG black | back face down | none |
| screen-shell | PETG black | screen face down | none |
| frame | PETG black | Pi side down | normal (grid) supports under the plate, which stands 4 mm up on the Pi standoffs. Tree supports failed here |
| bank-clamp | PETG black | frame-side face down | under the two screw tabs |
| display-clips (4 in one file) | PETG black | flat | none |
| lens-insert | PETG black | front rim down | under the flange |
| ring-carrier | PETG black | camera posts up | under the disc |
| diffuser | PETG white or natural, 0.8 mm | flat | none |
| display-bezel | PLA galaxy black | screen lip down | under the 4 screw ears |
| access-door | PLA galaxy green | outer face down | none |
| foot-tall, foot-short | PETG black | on a side face | none |
| stripe-inlay | PLA galaxy green | flat | none |
| grip-panel | TPU 95A black | flat | none |
| bumper x4 | TPU 95A black | on end, one lip flat on the plate | under the top lip (a 13.5 mm overhang). On the X2D, put the supports in PLA or support filament from the second nozzle: it peels off TPU cleanly |

Rotate in the slicer: STLs are exported in assembly orientation.

## Screws by location

| Location | Screw | Insert in |
|---|---|---|
| Clamshell closure, 8 places, from the screen face | M3 x 12 | back shell bosses |
| Frame to screen shell posts, 4 places | M3 x 8 | screen shell posts |
| Bank clamp to frame, 2 places | M3 x 8 | frame bosses |
| Access door, 2 places | M3 x 6 | screen shell |
| Pi to frame standoffs, 4 places | M2.5 | frame |
| Display bezel ears + display clips, 4 places | M2.5 x 8 | screen shell bosses |
| Lens insert to ring carrier, 2 places | M2.5 x 6 | lens insert lobes |
| Camera board to carrier posts, 4 places | M2 x 5 | M2 inserts in the carrier posts |
| Panel USB-C, 2 places | M3 into the connector ears | none |
| Tilt feet pivot | 80 mm of 1.75 mm filament | snap groove in the base |

## Pinch points to watch at assembly

- CSI ribbon: from the camera board beside the screen, across behind the display
  and over the top edge of the Pi to the CSI socket. It needs one fold and stays
  inside the screen shell. It is not modelled.
- Button wires and the charge-port lead bridge the two shells. Leave the loops in
  the plug bay. The ring wires no longer cross the seam.
- HDMI cable: from the bottom edge of the display, around to the top edge of the
  Pi. It crosses the frame assembly to screen shell joint, so plug it in last
  before the frame drops in.
- The 8 display jumpers run from the top of the display down to the shim
  terminals at the bottom of the Pi. Same joint, same rule.
- USB-A lead: out of the bank into the bay, up and over to the Pi power port on
  the top edge of the Pi.

## Still open

1. **HDMI plug stand-out.** The cable is chosen and measured (2026-12-06): chenyang
   FPC ribbon, HDMI Type A male at both ends, 90 degree UP, 0.2 m. Each plug sits on
   an adapter board 16.5 wide and 14.7 deep, 16.6 mm overall along the plug. How far
   it stands out past the board edge when plugged in is estimated at 9 mm
   (16.6 minus about 8.5 inside the socket). Measure it plugged into the Pi.
2. **Display lit-area position.** The 0.1 in narrow margin is assumed to be on
   the header edge of the board, with the 0.27 in wide margin opposite. Left and
   right are kept centred, because 0.1 in each side does not add up to the
   85.5 mm board width. The bezel coupon will show both.
3. **Panel USB-C lead plug** overmold length at the bank end is not measured.

## Risks to check on the bench

- **Tipping when leaned back.** Estimated, not measured: at 15 degrees a firm
  press on the shutter button has about half the leverage needed to tip the
  camera backward, and at 20 degrees it would tip. That is why the tall foot
  stops at 15. The estimate assumes a 215 g bank and about 600 g total. Check
  it with the real parts before trusting it near a table edge.
- **Foot hinge.** The pin is held by a groove 1.4 mm wide at the mouth, and the
  feet stay stowed only by a tight hole on the pin. Print `coupon-foot-hinge`
  with both feet first. If the feet flop open, they need a detent.
- **Bank orientation.** Port end toward the bay, LED face toward the back wall,
  button side up under a notch in the bank clamp. The button centre is 23 mm (measured on the clamp, 2026-12-07)
  from the port end, which is not behind the door. Charge state is
  checked with the back shell off.
- **Panel USB-C.** The body (12.1 x 10.4) is as tall as the flange, so the flange
  only bears on the wall at its two ears, and there is 0.5 mm of plastic between
  the cutout and each screw hole. The flange holes are plain 3.76 mm clearance
  holes, so the port needs M3 screws with nuts inside. Nuts are not in the BOM.
  The outer nut sits about 2 mm from the side wall.
- **1 ft USB cable** has to be coiled inside. The lens turret now uses part of
  the free volume beside the Pi, and no tie-down is modelled.
- **Power plug headroom.** The micro-USB plug leaves the top edge of the Pi with
  46 mm to the roof, 1 mm short of overmold plus a 25 mm bend.
- **M3 inserts are 5.0 mm OD.** Bosses are 10 mm OD and pilot holes 4.4 mm.
  Confirm the pilot size on a coupon.
- **Jumpers into the display header.** 22 AWG stranded wire will not stay in a
  female header on its own. Use male Dupont-ended jumpers.
- **Display clips** press on the back of the display board 0.5 to 3 mm in from
  the top and bottom edges. Check those spots are free of components.
- **Flash ring pigtail** leaves the rim radially. Rotate the ring so the pigtail
  is at the top, where the insert and carrier are notched for it.
- **Camera lens holder** sits between four 6 mm posts 17.5 mm apart. Check the
  holder base and any parts near the holes clear them.

## Not done in this pass

- Internal fillets (R3 load, R1.5 wire paths) and rib pattern on the shells
- Grip texture and the stitch-line inlay
- Door magnets
- Positive retention for the stripe and grip panel (press fit only now)
- Proper strap lugs: currently two slot pairs through the side walls
- Labels on the exploded render (part names are in the STEP assembly tree)
- The post at the top of the plug bay is free-standing and 34 mm tall, needs a rib
- No closure screw on the bottom edge between the corners
- Shell wall is 1.5 mm under the bumpers
- microSD is 6 mm inside the door edge and needs tweezers
- A render of the camera leaning on a foot: the feet are only modelled stowed
- Selfie preview should be mirrored in software, the saved photo should not
- Colour schemes need no geometry change, only the material and colour tags in `parts.py`
