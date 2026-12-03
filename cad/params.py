"""Parameter table for the digital instant camera enclosure (brief section 8).

Everything in the model is driven from this file. All units are mm.

Axes (looking at the screen, which is on the same face as the lens since 2026-11-11):
    X = width,  0 at the viewer's left,  W at the viewer's right (shutter side)
    Y = depth,  0 at the screen face (screen + lens, faces the subject),  D at the back face
    Z = height, 0 at the bottom (standing base),  H at the top

The lens parameters below (y_ring0, y_lens_tip, y_turret, y_cam_pcb) are still
written as if the turret were on the y = D face. parts.py mirrors the turret
parts onto the y = 0 face, so read them as distances, not positions.

Values listed in PLACEHOLDER are stand-ins for MEASURE rows that have not been
measured off the purchased part yet. Replace the value, delete the name from
PLACEHOLDER, and re-run build.py.
"""

PLACEHOLDER = {
    "hdmi_plug_w/hdmi_plug_t/hdmi_plug_len": "flat ribbon HDMI with right-angle plugs chosen, plug not measured yet. "
                                             "len = how far the plug stands out past the board edge",
    "active_off_x": "left/right margins given as 0.1 in each do not add up to the 85.5 mm board, kept centred",
    "active_off_z": "narrow 0.1 in margin assumed to be on the header edge of the display board",
    "usb_c_overmold": "panel lead plug at the bank end not measured",
}

# ---------------------------------------------------------------- shell basics
wall = 3.0            # shell wall (brief: 2.6 to 3.0)
corner_r = 10.0       # external corner radius (brief: 8 to 12)
fit_slide = 0.3       # sliding clearance per side
fit_press = 0.1       # press clearance per side

# ---------------------------------------------------------------- fasteners
ins_m3_od, ins_m3_len = 5.0, 4.0      # measured, KTEHLOY kit
ins_m25_od, ins_m25_len = 3.5, 4.0
m3_hole = ins_m3_od - 0.6        # insert pilot hole
m25_hole = ins_m25_od - 0.4
m3_clear, m3_head = 3.4, 6.4
m25_clear = 2.9
boss_r = 5.0                     # M3 closure boss radius (OD >= 2 x insert OD)
closure_screw_len = 12.0         # M3 x 12, 6 mm in each half

# ---------------------------------------------------------------- Pi 3B+ (verified)
pi_l, pi_w, pi_pcb_t = 85.0, 56.0, 1.4
pi_hole_dx, pi_hole_dz, pi_hole_edge = 58.0, 49.0, 3.5
pi_standoff = 4.0                # frame to Pi underside, clears the microSD slot
pi_musb_from_sd_end = 10.6
pi_hdmi_from_sd_end = 32.0
pi_csi_from_sd_end = 45.0

# ---------------------------------------------------------------- display MPI3508
disp_l, disp_w = 85.5, 60.6      # verified
disp_board_t = 5.6               # LCD + PCB, glass face to PCB back
active_w, active_h = 75.4, 50.8  # measured lit area (2.968 x 2.0 in)
active_margin_narrow = 2.54                         # measured, lit area to board edge on the narrow side
active_off_x, active_off_z = 0.0, disp_w / 2 - active_margin_narrow - active_h / 2
disp_overhang_hdmi = disp_w - pi_w
# The display is NOT stacked on the Pi. It mounts in the bezel on its own and is
# wired to the shim with 7 jumpers plus an HDMI cable (design update 2026-11-11).
pi_shim_h = 24.5                 # measured
hdmi_plug_w, hdmi_plug_t, hdmi_plug_len = 20.0, 8.0, 14.0
disp_hdr_len, disp_hdr_h, jumper_len = 33.0, 8.5, 12.0   # measured, header centred on its edge
disp_hdr_x0 = (disp_l - disp_hdr_len) / 2
disp_hdmi_x = 32.0               # confirmed
shim_overhang = 1.2              # measured

# ---------------------------------------------------------------- camera OV5647
cam_w, cam_h, cam_pcb_t = 25.0, 24.0, 1.6
cam_hole_dx, cam_hole_dz = 17.5, 17.5   # measured, 2.2 mm holes (M2)
cam_lens_d, cam_lens_h = 12.5, 14.5     # measured
ins_m2_od, ins_m2_len = 3.2, 3.0        # M2 heat-set inserts for the camera
cam_post_r, cam_screw_pilot = 3.0, ins_m2_od - 0.4

# ---------------------------------------------------------------- flash ring
ring_od, ring_id, ring_t = 35.0, 23.0, 3.2   # measured, pigtail exits radially at the rim
diffuser_t, diffuser_gap = 0.8, 1.0    # thin, printed in white PETG so the LEDs shine through
lens_rim_proud = 2.0             # bezel rim ahead of the lens front (brief: >= 2)

# ---------------------------------------------------------------- power bank
# measured: Anker 10,000 mAh, 5.727 x 2.7 x 0.65 in. Ports are on one short end.
# Mounted on its long edge, port end toward the bay, LED face toward the front
# wall, button side up. Port heights are then measured up from the bank's lower edge.
bank_l, bank_w, bank_t = 145.5, 68.6, 16.5
bank_port_z = 15.85            # USB-A centre
bank_usbc_z = 36.2             # USB-C in/out centre (to the panel charge port)
bank_usbc_out_z = 54.2         # USB-C out, unused
bank_btn_from_port_end = 17.8  # button on the long thin side, also the LED row position
usb_a_overmold, micro_usb_overmold, usb_c_overmold = 22.0, 22.0, 20.0
usb_a_overmold_w = 18.4        # measured, widest part of the bank-end plug
cable_bend_r = 25.0

# ---------------------------------------------------------------- panel USB-C
usbc_flange_w, usbc_flange_h, usbc_ear_spacing = 25.4, 10.4, 17.15   # measured (13.39 inner edge to inner edge + 3.76 hole)
usbc_hole_d, usbc_depth = 3.76, 34.5                                  # measured
usbc_body_w, usbc_body_h = 12.1, 10.4                                # measured
usbc_cut_w, usbc_cut_h = usbc_body_w + 0.3, usbc_body_h + 0.3

# ---------------------------------------------------------------- shutter button
btn_hole_d, btn_bezel_d, btn_depth = 16.2, 20.0, 28.5   # depth measured

# ================================================================= derived layout
# --- depth stack, rear to front
bezel_proud = 1.0
bezel_lip_t = 2.0
y_glass = bezel_lip_t - bezel_proud + 0.3          # LCD glass face
y_disp_back = y_glass + disp_board_t                # display PCB back face
disp_back_clear = max(hdmi_plug_t + 1.0, 8.5)      # HDMI plug or rear solder joints, whichever is taller
#               # room for the display HDMI plug over the Pi
y_pi_bot = y_disp_back + disp_back_clear + pi_shim_h   # Pi PCB underside
frame_t = 3.0
y_f0 = y_pi_bot + pi_standoff                      # frame plate rear face
y_f1 = y_f0 + frame_t
y_bank0 = y_f1 + 0.5
y_bank1 = y_bank0 + bank_t
cradle_lip_t = 1.5
y_lip1 = y_bank1 + 0.3 + cradle_lip_t
D = y_lip1 + 0.3 + wall
y_seam = 34.0                                      # clamshell split plane

# --- width
left_strip = 13.0                                  # closure bosses + frame tabs
bank_x0 = wall + left_strip
bank_x1 = bank_x0 + bank_l
bay_w = usb_a_overmold + cable_bend_r              # plug + bend bay, user's right
W = bank_x1 + bay_w + wall

# --- height
rail_t = 2.0
bank_z0 = wall + 0.6 + rail_t
bank_z1 = bank_z0 + bank_w
clamp_z1 = bank_z1 + rail_t
ring_r = ring_od / 2 + fit_slide                   # ring pocket radius
barrel_r = ring_r + 2.5
flange_r = barrel_r + 4.0
lobe_r, lobe_off = 3.6, barrel_r + 1.5             # 2 screw lobes, left and right
H = 118.0                                          # set by the micro-USB plug + bend above the Pi
# lens + flash turret: on the screen face, left of the display, level with its centre
cam_cx, cam_cz = 42.0, H / 2

# --- Pi stack position (SD end toward the bay, GPIO edge down)
pi_x1 = bank_x1 - 2.0                              # SD-card end
pi_x0 = pi_x1 - pi_l
pi_z0 = wall + 10.0
pi_z1 = pi_z0 + pi_w
disp_cx = (pi_x0 + pi_x1) / 2
disp_x0, disp_x1 = disp_cx - disp_l / 2, disp_cx + disp_l / 2
# header edge up and above the Pi's top edge, HDMI port down with room for its plug
# and centred on the rear face when those two allow it
disp_z0 = max(pi_z1 + 7.0 - disp_w, wall + hdmi_plug_len + 2.5, H / 2 - disp_w / 2)
disp_z1 = disp_z0 + disp_w
pi_holes = [(pi_x1 - pi_hole_edge - dx, pi_z0 + pi_hole_edge + dz)
            for dx in (0, pi_hole_dx) for dz in (0, pi_hole_dz)]

# --- lens / flash insert depth stack (front)
y_ring0 = D - 0.5                                  # ring back face, carrier disc front
y_dif0 = y_ring0 + ring_t + diffuser_gap
y_lens_tip = y_dif0 + diffuser_t                   # lens front = diffuser front
y_turret = y_lens_tip + lens_rim_proud             # bezel rim front
y_cam_pcb = y_lens_tip - cam_lens_h                # camera PCB lens-side face
baffle_od = ring_id - 0.8
baffle_id = baffle_od - 2.4

# --- display bezel
bez_pocket = 0.3
bez_wall = 2.0
nose_x0, nose_x1 = disp_x0 - bez_pocket - bez_wall, disp_x1 + bez_pocket + bez_wall
nose_z0, nose_z1 = disp_z0 - bez_pocket - bez_wall, disp_z1 + bez_pocket + bez_wall
bez_ear_y0, bez_ear_y1 = 8.3, 10.5
bez_boss_y1 = 8.0
bez_ears = [(disp_cx - 36, nose_z0 - 4.5), (disp_cx + 25, nose_z0 - 4.5),
            (disp_cx - 30, nose_z1 + 4.5), (disp_cx + 34, nose_z1 + 4.5)]

# --- closure screws (M3, from the rear) and frame posts
closure = [(8, 8), (W - 8, 8), (8, H - 8), (W - 8, H - 8),
           (8.5, 57), (W - 8.5, 57), (45, H - 8.5), (cam_cx + 40, H - 8.5)]
frame_posts = [(7, 24, 5.0), (7, 72, 5.0), (bank_x1 + 3.5, 8, 5.0), (bank_x1 + 6.2, 80, 5.0)]
clamp_bosses = [(bank_x0 + 8, clamp_z1 + 5.4), (bank_x1 - 4, clamp_z1 + 5.4)]

# --- access door on the screen face (microSD + bank port end) and charge port
door_x0, door_x1 = bank_x1 + 6, W - 17
door_z0, door_z1 = 32.0, 68.0
door_lap_x, door_lap_z, door_t = 3.0, 8.0, 1.5
door_screws = [((door_x0 + door_x1) / 2, door_z0 - 4), ((door_x0 + door_x1) / 2, door_z1 + 4)]
# charge port: back face, upper right, clear of the bank plugs, the grip panel and the bumper
usbc_cx, usbc_cz = W - 16.5, 87.0

# --- shutter button (top face, viewer's right, in the back shell)
btn_x, btn_y = W - 38.0, D - wall - 11.0

# --- bumpers
bump_t, bump_leg, bump_lip = 1.5, 24.0, 12.0

# --- back face trim
stripe_x0, stripe_x1, stripe_z0, stripe_z1, trim_depth = 14.0, W - 46.0, 54.0, 58.0, 1.2
grip_x0, grip_x1, grip_z0, grip_z1 = W - 40.0, W - 8.0, 28.0, 80.0

# --- fold-out tilt feet under the front (screen) edge of the base
# Each foot swings down 90 degrees on a shared 1.75 mm filament pin and lifts the
# front edge, so the camera leans back on its two rear bumpers.
foot_w, foot_t = 32.0, 4.0
foot_y, foot_z = 6.0, 2.2                           # pivot axis
foot_pin_d = 1.75
foot_ceiling = foot_z + foot_t / 2 + 0.4            # pocket roof, also the 90 degree stop
foot_heel = foot_ceiling - foot_z
feet = {"foot-tall": (31.0, 15.0), "foot-short": (69.0, 8.0)}   # name: (x0, tilt in degrees)


def foot_len(tilt_deg):
    """Pivot to tip, for the wanted lean about the rear bumper edge."""
    from math import tan, radians
    return foot_z + bump_t + (D - foot_y - foot_t / 2) * tan(radians(tilt_deg))


foot_groove_x0, foot_groove_x1 = 25.0, 106.5

# --- vents (slot 2.5 x 22 in the screen shell)
vent_w, vent_y0, vent_y1 = 2.5, 6.0, 28.0
vents_left_z = [31, 37, 43, 49]
vents_bottom_x = [disp_cx - 7.5 + 7 * i for i in range(4)]
vents_top_x = [disp_cx - 17.5 + 7 * i for i in range(6)]
lanyard_z0, lanyard_z1 = 81.0, 88.0

TARGET = ((150, 160), (105, 115), (55, 65))        # brief envelope target W, H, D
