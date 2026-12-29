"""Printed parts and stand-in components for the camera enclosure.

Every function returns a cadquery Workplane in assembly coordinates (see params.py).
"""
import cadquery as cq
import params as p


# ------------------------------------------------------------------ primitives
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _to_y(solid, y1):
    # a solid extruded along +Z from the XY plane becomes one spanning y0..y1 along Y
    return solid.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, y1, 0))


def rbox(x0, x1, z0, z1, y0, y1, r=0.0):
    """Rounded rectangle in XZ, extruded from y0 to y1."""
    s = cq.Workplane("XY").center((x0 + x1) / 2, (z0 + z1) / 2).rect(x1 - x0, z1 - z0).extrude(y1 - y0)
    if r > 0.01:
        s = s.edges("|Z").fillet(r)
    return _to_y(s, y1)


def cyl_y(cx, cz, r, y0, y1):
    return _to_y(cq.Workplane("XY").center(cx, cz).circle(r).extrude(y1 - y0), y1)


def cyl_z(cx, cy, r, z0, z1):
    return cq.Workplane("XY").center(cx, cy).circle(r).extrude(z1 - z0).translate((0, 0, z0))


def cyl_x(cy, cz, r, x0, x1):
    return cq.Workplane("YZ").center(cy, cz).circle(r).extrude(x1 - x0).translate((x0, 0, 0))


def to_screen_face(w):
    """Mirror a turret part modelled on the y = D face onto the y = 0 (screen) face."""
    return w.mirror("XZ", basePointVector=(0, p.D / 2, 0))


def outline(inset, y0, y1):
    """Case outline shrunk by `inset` (negative grows it), from y0 to y1."""
    return rbox(inset, p.W - inset, inset, p.H - inset, y0, y1, p.corner_r - inset)


def union(items):
    out = items[0]
    for it in items[1:]:
        out = out.union(it)
    return out


# ------------------------------------------------------------------ bumpers
def bumper(right, top):
    L = p.bump_leg
    t = p.bump_t
    band = outline(-t, -t, p.D + t).cut(outline(t, -t - 1, p.D + t + 1))
    lips = outline(-t, -t, t).union(outline(-t, p.D - t, p.D + t)).cut(outline(p.bump_lip, -t - 1, p.D + t + 1))
    x0, x1 = (p.W - L, p.W + 5) if right else (-5, L)
    z0, z1 = (p.H - L, p.H + 5) if top else (-5, L)
    return band.union(lips).intersect(box(x0, x1, -5, p.D + 5, z0, z1))


def bumpers():
    return {f"bumper-{'right' if r else 'left'}-{'top' if t else 'bottom'}": bumper(r, t)
            for r in (0, 1) for t in (0, 1)}


# ------------------------------------------------------------------ lens / flash insert
def _turret_hole_raw():
    # lens coupon 2026-12-06: 0.3 mm per side let the insert wobble, so use press clearance
    h = cyl_y(p.cam_cx, p.cam_cz, p.barrel_r + p.fit_press, p.D - p.wall - 1, p.D + 1)
    for s in (-1, 1):
        h = h.union(cyl_y(p.cam_cx + s * p.lobe_off, p.cam_cz, p.lobe_r + p.fit_press, p.D - p.wall - 1, p.D + 1))
    return h


def _lens_insert_raw():
    """Bezel body. Drops in from outside, flange bears on the screen face."""
    cx, cz = p.cam_cx, p.cam_cz
    y_in = p.D - p.wall
    b = cyl_y(cx, cz, p.barrel_r, y_in, p.y_turret)
    b = b.union(cyl_y(cx, cz, p.flange_r, p.D, p.D + 2))
    for s in (-1, 1):
        b = b.union(cyl_y(cx + s * p.lobe_off, cz, p.lobe_r, y_in, p.D + 3.5))
        b = b.union(cyl_y(cx + s * p.lobe_off, cz, p.lobe_r + 1.4, p.D, p.D + 2))
    b = b.cut(cyl_y(cx, cz, p.ring_r, y_in - 1, p.y_lens_tip))               # ring + diffuser pocket
    b = b.cut(cyl_y(cx, cz, p.ring_od / 2 - 1.5, p.y_lens_tip - 1, p.y_turret + 1))  # front window
    # pocket for the radial pigtail, top of the ring bore
    b = b.cut(box(cx - 3, cx + 3, y_in - 1, p.y_ring0 + p.ring_t, cz + p.ring_r - 0.5, cz + p.ring_r + 1.5))
    for s in (-1, 1):                                                         # M2.5 inserts from the back
        b = b.cut(cyl_y(cx + s * p.lobe_off, cz, p.m25_hole / 2, y_in - 1, y_in + p.ins_m25_len + 0.4))
    return b


def _ring_carrier_raw():
    """Back plate behind the shell wall: centres the 8-LED ring, carries the Camera Module 3.

    2026-12-29 redesign. The lens insert is unchanged; its ring pocket is bigger than the
    ring, so a collar on this part fills it. The camera board's front face sits flat on the
    plate's rear face and screws to four M2 inserts in the plate.
    """
    cx, cz = p.cam_cx, p.cam_cz
    y_in = p.D - p.wall
    r_pocket = p.ring_r - 0.15
    c = cyl_y(cx, cz, r_pocket, y_in, p.y_ring0)                              # disc inside the wall
    c = c.union(cyl_y(cx, cz, r_pocket, p.y_ring0, p.y_dif0).cut(              # collar round the ring
        cyl_y(cx, cz, p.fring_od / 2 + 0.2, p.y_ring0 - 1, p.y_dif0 + 1)))
    hx = p.lobe_off + 5
    c = c.union(box(cx - hx, cx + hx, p.y_cam_pcb, y_in, cz - 18, cz + 18))    # plate behind the wall
    h = p.cam_house / 2 + 0.4                                                  # sensor housing + lens
    c = c.cut(box(cx - h, cx + h, p.y_cam_pcb - 1, p.y_ring0 + 0.01, cz - h, cz + h))
    # relief for the flex joint below the housing (height not on the drawing)
    c = c.cut(box(cx - 11.0, cx - h + 0.01, p.y_cam_pcb - 1, p.y_cam_pcb + 1.5, cz - 6.8, cz + 6.8))
    for u, v in p.cam_holes:                                                  # M2 inserts, from the back
        c = c.cut(cyl_y(cx + u, cz + v, p.cam_screw_pilot / 2, p.y_cam_pcb - 1, p.y_cam_pcb + p.ins_m2_len + 0.4))
    for s in (-1, 1):                                                         # M2.5 into the lens insert lobes
        c = c.cut(cyl_y(cx + s * p.lobe_off, cz, p.m25_clear / 2, p.y_cam_pcb - 1, y_in + 1))
    # ring wires: solder pads turned toward +x, wires go straight back through this slot
    c = c.cut(box(cx + p.cam_u1 + 0.5, cx + 14.4, p.y_cam_pcb - 1, p.y_ring0 + 0.01,
                  cz - p.fring_wires / 2 - 1.0, cz + p.fring_wires / 2 + 1.0))
    return c


def _diffuser_raw():
    d = cyl_y(p.cam_cx, p.cam_cz, p.ring_r - 0.15, p.y_dif0, p.y_lens_tip)
    return d.cut(cyl_y(p.cam_cx, p.cam_cz, p.dif_id / 2, p.y_dif0 - 1, p.y_lens_tip + 1))


def _turret_hole():
    return to_screen_face(_turret_hole_raw())


def lens_insert():
    return to_screen_face(_lens_insert_raw())


def ring_carrier():
    return to_screen_face(_ring_carrier_raw())


def diffuser():
    return to_screen_face(_diffuser_raw())


# ------------------------------------------------------------------ tilt feet
def foot(name):
    """Fold-out foot, modelled stowed in its pocket under the base."""
    x0, tilt = p.feet[name]
    L, h, e = p.foot_len(tilt), p.foot_t / 2, p.foot_heel
    prof = (cq.Workplane("YZ").polyline([(0, h), (L - 1.5, h), (L, h - 1.5), (L, -h), (-e, -h), (-e, 0), (0, 0)])
            .close().extrude(p.foot_w))
    prof = prof.union(cq.Workplane("YZ").circle(h).extrude(p.foot_w))
    # printed holes come out undersize: 1.69 mm would not take the filament (test print 2026-12-06)
    prof = prof.cut(cq.Workplane("YZ").circle(p.foot_pin_d / 2 + p.foot_hole_extra).extrude(p.foot_w))
    return prof.translate((x0, p.foot_y, p.foot_z))


def _foot_pad():
    y1 = p.foot_y + max(p.foot_len(t) for _, t in p.feet.values()) + 0.6 + 1.6
    return box(p.foot_groove_x0 - 1.5, p.foot_groove_x1 + 1.3, p.wall - 0.5, y1, p.wall - 0.5, p.foot_ceiling + 1.6)


def _foot_cuts():
    cuts = []
    for x0, tilt in p.feet.values():
        L = p.foot_len(tilt)
        y1 = p.foot_y + L + 0.6
        cuts.append(box(x0 - 0.3, x0 + p.foot_w + 0.3, p.foot_y - p.foot_heel - 1.0, y1, -1, p.foot_ceiling))
        xc = x0 + p.foot_w / 2
        cuts.append(box(xc - 7, xc + 7, y1 - 0.1, y1 + 5, -1, 1.8))            # fingernail notch at the tip
    # pin snaps up into a groove that is narrower than the pin at its mouth
    cuts.append(box(p.foot_groove_x0, p.foot_groove_x1, p.foot_y - 0.7, p.foot_y + 0.7, -1, p.foot_z))
    cuts.append(cyl_x(p.foot_y, p.foot_z, p.foot_pin_d / 2 + 0.1, p.foot_groove_x0, p.foot_groove_x1))
    return union(cuts)


# ------------------------------------------------------------------ back trim
def stripe_inlay():
    c = p.fit_press
    return box(p.stripe_x0 + c, p.stripe_x1 - c, p.D - p.trim_depth, p.D, p.stripe_z0 + c, p.stripe_z1 - c)


def grip_panel():
    c = 0.15
    return rbox(p.grip_x0 + c, p.grip_x1 - c, p.grip_z0 + c, p.grip_z1 - c, p.D - p.trim_depth, p.D + 0.6, 4.0)


# ------------------------------------------------------------------ shells
def back_shell():
    s = outline(0, p.y_seam, p.D).cut(outline(p.wall, p.y_seam - 1, p.D - p.wall))
    for x, z in p.closure:
        s = s.union(cyl_y(x, z, p.boss_r, p.y_seam, p.D - p.wall))
    # groove for the screen shell tongue
    s = s.cut(outline(1.3, p.y_seam - 1, p.y_seam + 2.2).cut(outline(p.wall + 0.2, p.y_seam - 2, p.y_seam + 3)))
    for x, z in p.closure:
        s = s.cut(cyl_y(x, z, p.m3_hole / 2, p.y_seam - 1, p.y_seam + p.closure_screw_len / 2 + 1.5))
    # charge port
    s = s.cut(box(p.usbc_cx - p.usbc_cut_w / 2, p.usbc_cx + p.usbc_cut_w / 2, p.D - p.wall - 1, p.D + 1,
                  p.usbc_cz - p.usbc_cut_h / 2, p.usbc_cz + p.usbc_cut_h / 2))
    for sgn in (-1, 1):
        s = s.cut(cyl_y(p.usbc_cx + sgn * p.usbc_ear_spacing / 2, p.usbc_cz, p.usbc_hole_d / 2, p.D - p.wall - 1, p.D + 1))
    s = s.cut(cyl_z(p.btn_x, p.btn_y, p.btn_hole_d / 2, p.H - p.wall - 1, p.H + 1))
    s = s.cut(box(p.stripe_x0, p.stripe_x1, p.D - p.trim_depth, p.D + 1, p.stripe_z0, p.stripe_z1))
    s = s.cut(rbox(p.grip_x0, p.grip_x1, p.grip_z0, p.grip_z1, p.D - p.trim_depth, p.D + 1, 4.0))
    for b in bumpers().values():
        s = s.cut(b)
    return s


def screen_shell():
    s = outline(0, 0, p.y_seam).cut(outline(p.wall, p.wall, p.y_seam + 1))
    s = s.union(outline(1.5, p.y_seam, p.y_seam + 2.0).cut(outline(p.wall, p.y_seam - 1, p.y_seam + 3)))  # tongue
    for x, z in p.closure:
        s = s.union(cyl_y(x, z, p.boss_r, p.wall, p.y_seam))
    for x, z, r in p.frame_posts:
        s = s.union(cyl_y(x, z, r, p.wall, p.y_f0))
    # posts stand proud of the seam: keep them clear of the back shell wall up there
    s = s.cut(outline(-1, p.y_seam + 2.0, p.y_f0 + 1).cut(outline(p.wall + 0.3, p.y_seam + 1, p.y_f0 + 2)))
    for x, z in p.bez_ears:
        s = s.union(cyl_y(x, z, 3.6, p.wall, p.bez_boss_y1))
    for x, z in p.door_screws:
        s = s.union(cyl_y(x, z, 5.0, p.wall, 9.5))
    s = s.union(_foot_pad())

    c = 0.25                                                                   # bezel opening
    s = s.cut(box(p.nose_x0 - c, p.nose_x1 + c, -1, p.wall + 0.01, p.nose_z0 - c, p.nose_z1 + c))
    s = s.cut(box(p.door_x0, p.door_x1, -1, p.wall + 1, p.door_z0, p.door_z1))  # door opening + rebate
    s = s.cut(box(p.door_x0 - p.door_lap_x, p.door_x1 + p.door_lap_x, -1, p.door_t,
                  p.door_z0 - p.door_lap_z, p.door_z1 + p.door_lap_z))
    for x, z in p.door_screws:
        s = s.cut(cyl_y(x, z, p.m3_hole / 2, p.door_t - 1, p.door_t + p.ins_m3_len + 0.5))
    s = s.cut(_turret_hole())                                                  # lens + flash turret
    s = s.cut(_foot_cuts())
    # closure screws: clearance hole + head well from the screen face
    seat = p.y_seam - p.closure_screw_len / 2
    for x, z in p.closure:
        s = s.cut(cyl_y(x, z, p.m3_clear / 2, -1, p.y_seam + 3))
        s = s.cut(cyl_y(x, z, p.m3_head / 2, -1, seat))
    for x, z, r in p.frame_posts:
        s = s.cut(cyl_y(x, z, p.m3_hole / 2, p.y_f0 - 6.5, p.y_f0 + 1))
    for x, z in p.bez_ears:
        s = s.cut(cyl_y(x, z, p.m25_hole / 2, p.bez_boss_y1 - p.ins_m25_len - 0.2, p.bez_boss_y1 + 1))
    # vents: left wall + bottom = intake, top = exhaust
    hw = p.vent_w / 2
    for z in p.vents_left_z:
        s = s.cut(box(-1, p.wall + 1, p.vent_y0, p.vent_y1, z - hw, z + hw))
    for x in p.vents_bottom_x:
        s = s.cut(box(x - hw, x + hw, p.vent_y0, p.vent_y1, -1, p.wall + 1))
    for x in p.vents_top_x:
        s = s.cut(box(x - hw, x + hw, p.vent_y0, p.vent_y1, p.H - p.wall - 1, p.H + 1))
    # strap pass-throughs, both side walls: two slots with a 5 mm bar between
    for x0, x1 in ((-1, p.wall + 1), (p.W - p.wall - 1, p.W + 1)):
        for y in (9.0, 16.5):
            s = s.cut(box(x0, x1, y, y + 2.5, p.lanyard_z0, p.lanyard_z1))
    for b in bumpers().values():
        s = s.cut(b)
    return s


# ------------------------------------------------------------------ screen-face parts
def display_bezel():
    k = p.bez_pocket
    b = box(p.nose_x0, p.nose_x1, -p.bezel_proud, 5.0, p.nose_z0, p.nose_z1)
    # pocket fits the display body (56.66) so it can only sit centred; the four side tabs get notches
    y0 = p.bezel_lip_t - p.bezel_proud
    zc = (p.disp_z0 + p.disp_z1) / 2
    hb = p.disp_body_w / 2 + k
    b = b.cut(box(p.disp_x0 - k, p.disp_x1 + k, y0, 6, zc - hb, zc + hb))
    for sx in (-1, 1):
        xt = p.disp_cx + sx * p.disp_tab_off
        b = b.cut(box(xt - p.disp_tab_len / 2 - 0.75, xt + p.disp_tab_len / 2 + 0.75, y0, 6,
                      p.disp_z0 - k, p.disp_z1 + k))
    wx, wz = p.disp_cx + p.active_off_x, (p.disp_z0 + p.disp_z1) / 2 + p.active_off_z
    b = b.cut(box(wx - p.active_w / 2 - 1, wx + p.active_w / 2 + 1, -2, 3,
                  wz - p.bez_win_h / 2, wz + p.bez_win_h / 2))
    for x, z in p.bez_ears:
        up = z > p.nose_z1
        edge = p.nose_z1 if up else p.nose_z0
        sg = 1 if up else -1
        za, zb = sorted((edge - sg * p.bez_wall, edge + sg * 0.7))
        b = b.union(box(x - 4, x + 4, 5.0, p.bez_ear_y1, za, zb))              # riser on the pocket wall
        za, zb = sorted((edge - sg * p.bez_wall, edge + sg * 7.6))
        b = b.union(box(x - 4, x + 4, p.bez_ear_y0, p.bez_ear_y1, za, zb))     # ear over the shell boss
        b = b.cut(cyl_y(x, z, p.m25_clear / 2, p.bez_ear_y0 - 1, p.bez_ear_y1 + 1))
    return b


def display_clips():
    """Four clips that share the bezel ear screws and hold the display board in its pocket."""
    out = []
    for x, z in p.bez_ears:
        up = z > p.nose_z1
        edge = p.disp_z1 if up else p.disp_z0
        sg = 1 if up else -1
        za, zb = sorted((edge - sg * 3.0, z + sg * 3.6))
        c = box(x - 4, x + 4, p.bez_ear_y1, p.bez_ear_y1 + 2.0, za, zb)
        za, zb = sorted((edge - sg * 3.0, edge - sg * 0.5))
        c = c.union(box(x - 4, x + 4, p.y_disp_back + 0.2, p.bez_ear_y1, za, zb))
        out.append(c.cut(cyl_y(x, z, p.m25_clear / 2, p.bez_ear_y1 - 1, p.bez_ear_y1 + 3)))
    return union(out)


def access_door():
    c = p.fit_slide
    d = box(p.door_x0 - p.door_lap_x + c, p.door_x1 + p.door_lap_x - c, 0, p.door_t,
            p.door_z0 - p.door_lap_z + c, p.door_z1 + p.door_lap_z - c)
    d = d.union(box(p.door_x0 + c, p.door_x1 - c, p.door_t, p.wall, p.door_z0 + c, p.door_z1 - c))
    for x, z in p.door_screws:
        d = d.cut(cyl_y(x, z, p.m3_clear / 2, -1, p.wall + 1))
    return d


# ------------------------------------------------------------------ frame
def frame():
    x0, x1 = p.bank_x0 - 2, p.bank_x1 + 1
    z0, z1 = p.wall + 0.6, p.clamp_z1 + 11.0
    f = box(x0, x1, p.y_f0, p.y_f1, z0, z1)
    for x, z, r in p.frame_posts:                                              # mounting tabs
        if x < x0:
            f = f.union(box(p.wall + 0.5, x0, p.y_f0, p.y_f1, z - 5, z + 5))
        else:
            f = f.union(box(x1, x + 5.5, p.y_f0, p.y_f1, max(z0, z - 5), z + 5))
        f = f.cut(cyl_y(x, z, p.m3_clear / 2, p.y_f0 - 1, p.y_f1 + 1))
    for x, z in p.pi_holes:                                                    # Pi standoffs, rear side
        f = f.union(cyl_y(x, z, 3.1, p.y_pi_bot, p.y_f0))
    for x, z in p.pi_holes:
        f = f.cut(cyl_y(x, z, p.m25_hole / 2, p.y_pi_bot - 1, p.y_f1 + 1))
    # bank cradle, front side: bottom rail with lip, end stops
    f = f.union(box(p.bank_x0, p.bank_x1, p.y_f1, p.y_lip1, z0, p.bank_z0))
    f = f.union(box(p.bank_x0, p.bank_x1, p.y_lip1 - p.cradle_lip_t, p.y_lip1, p.bank_z0, p.bank_z0 + 3))
    f = f.union(box(x0, p.bank_x0, p.y_f1, p.y_f1 + 14, z0, 40))
    f = f.union(box(p.bank_x1, p.bank_x1 + 2, p.y_f1, p.y_f1 + 14, z0, 12))
    for x, z in p.clamp_bosses:
        f = f.union(cyl_y(x, z, 5.0, p.y_f1, p.y_f1 + 5.7))
        f = f.cut(cyl_y(x, z, p.m3_hole / 2, p.y_f0 - 1, p.y_f1 + 6.7))
    # microSD finger notch
    zc = (p.pi_z0 + p.pi_z1) / 2
    f = f.cut(box(p.pi_x1 - 8, x1 + 1, p.y_f0 - 1, p.y_f1 + 1, zc - 10, zc + 10))
    return f


def bank_clamp():
    """Screwed top rail. This, not friction, is what retains the bank."""
    y_tab = p.y_f1 + 5.7
    c = box(p.bank_x0, p.bank_x1, p.y_f1 + 0.2, p.y_lip1, p.bank_z1, p.clamp_z1)
    c = c.union(box(p.bank_x0, p.bank_x1, p.y_lip1 - p.cradle_lip_t, p.y_lip1, p.bank_z1 - 3, p.bank_z1))
    for x, z in p.clamp_bosses:
        c = c.union(box(x - 5, x + 5, y_tab, y_tab + 2.5, p.clamp_z1, z + 5))
        c = c.cut(cyl_y(x, z, p.m3_clear / 2, y_tab - 1, y_tab + 4))
    # finger notch over the bank button
    bx = p.bank_x1 - p.bank_btn_from_port_end
    c = c.cut(box(bx - 7.5, bx + 7.5, p.y_f1 + 4.0, p.y_lip1 + 1, p.bank_z1 - 4, p.clamp_z1 + 1))
    return c


def pi_riser():
    """Bolts to the frame's four Pi standoffs and backs up the stacked Pi (2026-12-29).

    The Pi hangs on the display header; the bezel holds the display. The pads stop
    riser_gap short of the Pi so the stack is never pushed against the bezel.
    """
    y0, y1 = p.y_riser0, p.y_pi_bot
    cols = sorted({x for x, _ in p.pi_holes})
    zs = [z for _, z in p.pi_holes + p.pi2_holes]
    z0, z1 = min(zs) - 5, max(zs) + 5
    r = union([box(x - 5, x + 3.5, y0, y1, z0, z1) for x in cols])           # +3.5: clear the shell post
    zm = (p.pi2_holes[0][1] + p.pi_holes[1][1]) / 2
    r = r.union(box(cols[0], cols[1], y0, y1, zm - 4, zm + 4))
    for x, z in p.pi2_holes:
        r = r.union(cyl_y(x, z, 3.2, p.y_pi2_bot + p.riser_gap, y0))
        r = r.cut(cyl_y(x, z, 2.3, p.y_pi2_bot, p.y_pi2_bot + p.riser_gap + 2.0))   # room for a screw head
    for x, z in p.pi_holes:                                                   # M2.5 x 6 into the frame inserts
        r = r.cut(cyl_y(x, z, p.m25_clear / 2 + 0.4, y0 - 1, y1 + 1))
    return r


# ------------------------------------------------------------------ stand-in components
def components():
    """Purchased parts as simple keep-out solids, for fit checks and renders."""
    c = {}
    zc = (p.disp_z0 + p.disp_z1) / 2
    d = box(p.disp_x0, p.disp_x1, p.y_glass, p.y_disp_back, zc - p.disp_body_w / 2, zc + p.disp_body_w / 2)
    for sx in (-1, 1):                                                         # side tabs
        xt = p.disp_cx + sx * p.disp_tab_off
        d = d.union(box(xt - p.disp_tab_len / 2, xt + p.disp_tab_len / 2, p.y_glass, p.y_disp_back,
                        p.disp_z0, p.disp_z1))
    c["display"] = d
    # --- Pi stack (display plugged onto the GPIO, 2026-12-29)
    gx0, gx1 = p.gpio_pin1_x - 19 * 2.54 - 1.3, p.gpio_pin1_x + 1.3        # 40-pin header
    gz0, gz1 = p.pi2_z0 + 3.5 - 2.55, p.pi2_z0 + 3.5 + 2.55
    c["display-socket"] = box(p.gpio_pin1_x - 12 * 2.54 - 1.3, gx1, p.y_disp_back, p.y_pi2_top, gz0, gz1)
    c["pi-board"] = box(p.pi_x0, p.pi_x1, p.y_pi2_top, p.y_pi2_bot, p.pi2_z0, p.pi2_z1)
    c["pi-ports"] = box(p.pi_x0 - 2.5, p.pi_x0 + 21.5, p.y_pi2_top - 16, p.y_pi2_top, p.pi2_z0 + 1.5, p.pi2_z1 - 1.5)
    # pin tails behind the Pi, plus the wires soldered to them
    c["gpio-solder"] = box(gx0, gx1, p.y_pi2_bot, p.y_pi2_bot + 6, gz0, gz1)
    zc = (p.pi2_z0 + p.pi2_z1) / 2
    c["microsd"] = box(p.pi_x1 - 12, p.pi_x1 + 2.3, p.y_pi2_bot + 0.2, p.y_pi2_bot + 1.6, zc - 5.5, zc + 5.5)
    hx = p.pi_x1 - p.pi_hdmi_from_sd_end
    c["hdmi-link"] = box(hx - 11, hx + 11, p.y_disp_back, p.y_pi2_top, p.pi2_z1, p.disp_z1 + p.hdmi_link_h)
    mx = p.pi_x1 - p.pi_musb_from_sd_end
    c["micro-usb-plug"] = box(mx - 5.5, mx + 5.5, p.y_pi2_top - 8, p.y_pi2_top, p.pi2_z1, p.pi2_z1 + p.musb_ra_h)
    # right-angle plug: the cable leaves toward the back, over the frame, to the bay
    c["micro-usb-cable"] = box(mx - 2.5, mx + 2.5, p.y_pi2_top, p.y_bank1, p.pi2_z1 + p.musb_ra_h - 6,
                               p.pi2_z1 + p.musb_ra_h)
    c["bank"] = rbox(p.bank_x0, p.bank_x1, p.bank_z0, p.bank_z1, p.y_bank0, p.y_bank1, 6.0)
    pz = p.bank_z0 + p.bank_port_z
    yb = (p.y_bank0 + p.y_bank1) / 2
    c["usb-a-plug"] = box(p.bank_x1, p.bank_x1 + p.usb_a_overmold, yb - 4, yb + 4, pz - p.usb_a_overmold_w / 2, pz + p.usb_a_overmold_w / 2)
    pz = p.bank_z0 + p.bank_usbc_z
    c["usb-c-plug"] = box(p.bank_x1, p.bank_x1 + p.usb_c_overmold, yb - 3.5, yb + 3.5, pz - 6, pz + 6)
    # Camera Module 3, ribbon edge toward +x
    cx, cz, y = p.cam_cx, p.cam_cz, p.y_cam_pcb
    cam = box(cx + p.cam_u0, cx + p.cam_u1, y - p.cam_pcb_t, y, cz - p.cam_v, cz + p.cam_v)
    h = p.cam_house / 2
    cam = cam.union(box(cx - h, cx + h, y, y + p.cam_house_h, cz - h, cz + h))
    cam = cam.union(cyl_y(cx, cz, p.cam_lens_r, y + p.cam_house_h, y + p.cam_lens_h))
    cam = cam.union(box(cx + p.cam_u1 - p.cam_conn_l, cx + p.cam_u1, y - p.cam_pcb_t - p.cam_conn_t,
                        y - p.cam_pcb_t, cz - p.cam_conn_w / 2, cz + p.cam_conn_w / 2))
    c["camera"] = to_screen_face(cam)
    c["flash-ring"] = to_screen_face(cyl_y(p.cam_cx, p.cam_cz, p.fring_od / 2, p.y_ring0, p.y_ring0 + p.fring_t).cut(
        cyl_y(p.cam_cx, p.cam_cz, p.fring_id / 2, p.y_ring0 - 1, p.y_ring0 + p.fring_t + 1)))
    c["button"] = cyl_z(p.btn_x, p.btn_y, 7.9, p.H - p.btn_depth, p.H).union(
        cyl_z(p.btn_x, p.btn_y, p.btn_bezel_d / 2, p.H, p.H + 2))
    c["usbc-panel"] = box(p.usbc_cx - p.usbc_body_w / 2, p.usbc_cx + p.usbc_body_w / 2, p.D - p.usbc_depth, p.D,
                          p.usbc_cz - p.usbc_body_h / 2, p.usbc_cz + p.usbc_body_h / 2).union(
        box(p.usbc_cx - p.usbc_flange_w / 2, p.usbc_cx + p.usbc_flange_w / 2, p.D, p.D + 1.5,
            p.usbc_cz - p.usbc_flange_h / 2, p.usbc_cz + p.usbc_flange_h / 2))
    return c


# ------------------------------------------------------------------ registry
# name -> (builder, material, colour name, rgb, print orientation, supports, explode dy)
# Filament plan 2026-11-11: owned black PETG + galaxy black PLA + galaxy green PLA, plus two
# bought rolls (black TPU 95A, and a white or natural PETG for the diffuser). Shells are black PETG. PLA is trim only: no PLA
# part carries an insert, a drop load, or an electronic part.
WHITE, BLACK, GBLACK, GGREEN, TPU = (0.92, 0.91, 0.87), (0.10, 0.10, 0.10), (0.13, 0.13, 0.17),     (0.10, 0.36, 0.24), (0.06, 0.06, 0.06)

SHELL = (0.17, 0.17, 0.18)

PARTS = {
    "back-shell": (back_shell, "PETG", "black", SHELL, "back face on the plate", "none", 55),
    "screen-shell": (screen_shell, "PETG", "black", SHELL, "screen face on the plate", "none", -55),
    "frame": (frame, "PETG", "black", BLACK, "Pi side on the plate, cradle rails up", "normal (grid) supports under the plate, which stands 4 mm up on the Pi standoffs; tree supports failed here", 0),
    "bank-clamp": (bank_clamp, "PETG", "black", BLACK, "long flat face that sits against the frame on the plate", "under the two screw tabs", 18),
    "display-bezel": (display_bezel, "PLA", "galaxy-black", GBLACK, "screen-side lip on the plate", "under the 4 screw ears", -95),
    "display-clips": (display_clips, "PETG", "black", BLACK, "flat, set of 4 in one file", "none", -30),
    "lens-insert": (lens_insert, "PETG", "black", BLACK, "front rim on the plate", "under the flange", -125),
    "ring-carrier": (ring_carrier, "PETG", "black", BLACK, "flat plate face (camera side) on the plate", "none", -30),
    "pi-riser": (pi_riser, "PETG", "black", BLACK, "flat back face on the plate, pads up", "none", 12),
    "diffuser": (diffuser, "PETG", "white", WHITE, "flat", "none", -105),
    "foot-tall": (lambda: foot("foot-tall"), "PETG", "black", BLACK, "on its side face", "none", -55),
    "foot-short": (lambda: foot("foot-short"), "PETG", "black", BLACK, "on its side face", "none", -55),
    "access-door": (access_door, "PLA", "galaxy-green", GGREEN, "outer face on the plate", "none", -85),
    "stripe-inlay": (stripe_inlay, "PLA", "galaxy-green", GGREEN, "flat", "none", 90),
    "grip-panel": (grip_panel, "TPU95A", "black", TPU, "flat, textured plate", "none", 90),
}
for _n in bumpers():
    PARTS[_n] = ((lambda n=_n: bumpers()[n]), "TPU95A", "black", TPU, "on its end, corner axis vertical", "none",
                 0)


def coupons():
    """Small test-fit prints cut from the real geometry."""
    ss, fr, bs = screen_shell(), frame(), back_shell()
    m = 6
    return {
        "coupon-display-opening_PETG": ss.intersect(
            box(p.nose_x0 - 3, p.nose_x1 + 5, -1, p.bez_boss_y1 + 1, p.wall + 0.2, p.nose_z1 + 10)),
        "coupon-lens-opening_PETG": ss.intersect(
            box(p.cam_cx - p.flange_r - 3, p.cam_cx + p.flange_r + 3, -1, p.wall + 0.01,
                p.cam_cz - p.flange_r - m, p.cam_cz + p.flange_r + m)),
        "coupon-foot-hinge_PETG": ss.intersect(
            box(p.foot_groove_x0 - 1.5, p.foot_groove_x1 + 1.3, -1, 34, -1, p.foot_ceiling + 1.6)),
        # lip + 1.5 mm of pocket wall: lay the display in face down
        "coupon-bezel-window_PLA": display_bezel().intersect(
            box(p.nose_x0 - 1, p.nose_x1 + 1, -p.bezel_proud - 1, p.bezel_lip_t - p.bezel_proud + 1.5,
                p.nose_z0 - 1, p.nose_z1 + 1)),
        # back shell is not printed yet: test the bought button and charge port first
        "coupon-button-hole_PETG": bs.intersect(
            box(p.btn_x - 13, p.btn_x + 13, p.btn_y - 13, p.btn_y + 13, p.H - p.wall - 0.5, p.H + 1)),
        "coupon-charge-port_PETG": bs.intersect(
            box(p.usbc_cx - 17, p.usbc_cx + 17, p.D - p.wall - 0.5, p.D + 1, p.usbc_cz - 10, p.usbc_cz + 10)),
        "coupon-bank-cradle_PETG": fr.intersect(
            box(p.bank_x0 - 3, p.bank_x1 + 3, p.y_f0, p.D, 0, p.clamp_z1 + 9)),
    }
