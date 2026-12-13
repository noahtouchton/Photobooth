"""Full build tutorial: the last section of the assembly guide PDF.

Content only. guide.py lays it out. Each section is (title, intro, blocks), where a
block is ("steps", [str]), ("table", head, rows, widths_in_fractions), ("note", str)
or ("bullets", [str]). Wiring sources: design brief section 3 (button on GPIO 17,
flash ring data on GPIO 18, 5 V and GND from the shim) and the display vendor's
MPI3508-show driver (ads7846 touch, cs=1, penirq=25), checked 2026-12-06.
"""
import params as p

PRINT_PLATES = [
    ("1  Test pieces", "PETG black",
     "coupons/coupon-display-opening_PETG, coupons/coupon-lens-opening_PETG, coupons/coupon-foot-hinge_PETG, "
     "stl/foot-tall_PETG_black, stl/foot-short_PETG_black",
     "Coupons screen side (outside face) down; hinge coupon bottom face down; feet on a side face. No supports."),
    ("2  Frame and clamp", "PETG black",
     "stl/frame_PETG_black, stl/bank-clamp_PETG_black",
     "Frame: Pi standoffs down, cradle rails up. Clamp: long flat face down. NORMAL (grid) supports in black PETG, "
     "not tree. Brim on the frame."),
    ("3  Lens and display parts", "PETG black",
     "stl/lens-insert_PETG_black, stl/ring-carrier_PETG_black, stl/display-clips_PETG_black",
     "Lens insert front rim down, supports under the flange. Ring carrier camera posts up, supports under the "
     "disc. Clips flat."),
    ("4  Small trim", "PLA galaxy black / PLA galaxy green / PETG white",
     "stl/display-bezel_PLA_galaxy-black, stl/access-door_PLA_galaxy-green, stl/stripe-inlay_PLA_galaxy-green, "
     "stl/diffuser_PETG_white",
     "One material per plate is simplest. Bezel screen lip down with supports under the 4 ears. Door outer face "
     "down. Stripe and diffuser flat (diffuser 0.8 mm, 100% infill)."),
    ("5  Screen shell", "PETG black", "stl/screen-shell_PETG_black",
     "Screen face down. No supports. Print only after the test pieces fit."),
    ("6  Back shell", "PETG black", "stl/back-shell_PETG_black",
     "Back face down. No supports."),
    ("7  Soft parts", "TPU 95A black",
     "stl/bumper-left-bottom, bumper-left-top, bumper-right-bottom, bumper-right-top (all _TPU95A_black), "
     "stl/grip-panel_TPU95A_black",
     "Bumpers on end, corner axis vertical, one lip flat on the plate. The top lip overhangs 13.5 mm: support it, ideally with PLA or support filament from the second nozzle. Grip panel flat, no supports. Slow (about 30 mm/s), dry filament."),
]

DISPLAY_WIRES = [
    ("1", "3.3 V", "3V3", "touch controller power"),
    ("2", "5 V", "5V", "display power"),
    ("6", "GND", "GND", "ground"),
    ("19", "TP_SI (touch data in)", "GPIO 10 (MOSI)", "SPI"),
    ("21", "TP_SO (touch data out)", "GPIO 9 (MISO)", "SPI"),
    ("22", "TP_IRQ (touch pressed)", "GPIO 25", "driver: penirq=25"),
    ("23", "TP_SCK (touch clock)", "GPIO 11 (SCLK)", "SPI"),
    ("26", "TP_CS (touch select)", "GPIO 7 (CE1)", "driver: cs=1"),
]

OTHER_WIRES = [
    ("Shutter button", "switch NO (normally open)", "GPIO 17", "read with the internal pull-up; pressed = low"),
    ("Shutter button", "switch C (common)", "GND", ""),
    ("Shutter button", "LED +", "5V", "only if the button's LED is rated 5 V (see note)"),
    ("Shutter button", "LED -", "GND", ""),
    ("Flash ring", "DIN (data in)", "GPIO 18", "the pigtail on the IN side of the ring"),
    ("Flash ring", "5V / VCC", "5V", "never from a 3.3 V or logic pin"),
    ("Flash ring", "GND", "GND", ""),
]

CABLES = [
    ("Camera", "CSI ribbon", "camera board to the Pi CAMERA socket (between HDMI and the audio jack)"),
    ("Display picture", "HDMI ribbon", "display HDMI socket (bottom edge) to the Pi HDMI socket (top edge)"),
    ("Pi power", "USB-A to micro-USB", "bank USB-A port to the Pi micro-USB power socket"),
    ("Charging", "panel USB-C lead", "back-face charge port to the bank's USB-C port"),
]

SECTIONS = [
    ("A. Before you start", "Have everything on the bench before printing the shells.", [
        ("bullets", [
            "All purchased parts, screws and heat-set inserts listed on the hardware page.",
            "Filament: black PETG (about 500 g on the roll), a little white PETG, galaxy black PLA, galaxy green PLA, "
            "black TPU 95A.",
            "Tools: soldering iron with an insert tip, small Phillips and hex drivers, needle-nose pliers, tweezers, "
            "flush cutters, wire strippers, a 2 mm flat screwdriver for the shim terminals, a multimeter if you have one.",
            "A computer with Raspberry Pi Imager, a microSD card (16 GB or more) and a spare HDMI monitor or the "
            "display itself for the bench test.",
            f"Case size when built: {p.W:.1f} wide x {p.H:.0f} tall x {p.D:.1f} deep mm, plus a "
            f"{p.y_turret - p.D:.1f} mm lens turret.",
        ]),
    ]),
    ("B. Print the parts", "Files are in cad/out/. Every STL is saved the way the part sits in the camera, so rotate "
     "each one in the slicer to the orientation given. Do the plates in this order: the test pieces tell you if the "
     "shells will fit before you spend 12+ hours on them.", [
        ("table", ["Plate", "Material", "Files", "How to lay it out"],
         [list(r) for r in PRINT_PLATES], [0.14, 0.15, 0.36, 0.35]),
        ("steps", [
            "Bambu Studio: select each part and set its filament in the object list. An STL carries no material, "
            "so a part shows as whatever filament is first until you change it. Re-slice after changing.",
            "For PETG: 0.2 mm layers, 3 walls, 15-20% gyroid infill, textured PEI plate, glue stick if parts lift.",
            "Supports: use NORMAL (grid) where the table says supports. Tree supports broke under the frame plate. "
            "Set support and interface filament to the part's own filament unless you have a breakaway support "
            "filament for the interface.",
            "After each print, let the plate cool before removing parts. Pull supports with pliers.",
        ]),
    ]),
    ("C. Test-fit the test pieces", "Do this before printing plates 5 to 7.", [
        ("steps", [
            "Inserts: press one M3 and one M2.5 insert into the test pieces (see step D). They should go in "
            "straight and not spin. If a boss cracks or an insert spins, report it so the pilot hole can change.",
            "Display coupon: put the display bezel in, then the display. The lit area should be centred in the window. "
            "Note any offset in mm.",
            "Lens coupon: push the lens insert in from the outside. It should seat without force and sit centred.",
            "Hinge coupon: cut 80 mm of 1.75 mm filament, put both feet in their pockets, slide the filament through "
            "and snap it up into the groove. Feet should swing down to 90 degrees and stay folded when put away.",
            "If anything does not fit, stop and adjust the model before printing the shells.",
        ]),
    ]),
    ("D. Set the heat-set inserts", "Same as Step 1 earlier in this guide.", [
        ("steps", [
            "Soldering iron at about 230 C for PETG. Put the insert on the hole, press straight down slowly, "
            "stop when flush. Hold it flat with the back of the tip or a flat plate for 5 seconds.",
            "Screen shell: 4 x M3 (frame posts), 2 x M3 (access door), 4 x M2.5 (display bezel bosses).",
            "Back shell: 8 x M3 (closure bosses).  Frame: 2 x M3 (bank clamp), 4 x M2.5 (Pi standoffs).",
            "Lens insert: 2 x M2.5 (lobes).  Ring carrier: 4 x M2 (camera posts).",
        ]),
    ]),
    ("E. Set up the Raspberry Pi on the bench", "Get every electronic part working on the table before anything goes "
     "in the case. It is much easier to fix wiring now.", [
        ("steps", [
            "Write Raspberry Pi OS to the microSD card with Raspberry Pi Imager. In Imager's settings set the user "
            "name, password and Wi-Fi so you can log in over SSH.",
            "The display vendor's driver supports the older Raspberry Pi OS releases best. If touch does not work on "
            "the current release, use 'Raspberry Pi OS (Legacy)' from Imager's list.",
            "Boot the Pi on a normal monitor or on the display over HDMI and log in.",
            "Install the display and touch driver (needs internet): "
            "<font face='Courier'>git clone https://github.com/goodtft/LCD-show.git</font>, then "
            "<font face='Courier'>chmod -R 755 LCD-show</font>, <font face='Courier'>cd LCD-show</font>, "
            "<font face='Courier'>sudo ./MPI3508-show</font>. The Pi reboots by itself. This sets the screen to "
            "480 x 320, turns on SPI and loads the touch driver (ads7846, CS on CE1, interrupt on GPIO 25).",
            "Enable the camera if your OS release needs it (Legacy: <font face='Courier'>sudo raspi-config</font>, "
            "Interface Options, Camera). Shut down with <font face='Courier'>sudo shutdown now</font> before wiring.",
        ]),
        ("note", "Always unplug power before connecting or moving any wire."),
    ]),
    ("F. Wiring", "All field wiring lands on the screw-terminal shim, which plugs onto the Pi's 40-pin header. Its "
     "terminals are labelled with GPIO names. Use 22 AWG stranded wire, strip 5 mm, twist and tin the end (or crimp "
     "a ferrule), push it into the terminal and tighten. Tug each wire to check it is held.", [
        ("table", ["Display pin", "Signal", "Shim terminal", "Notes"],
         [list(r) for r in DISPLAY_WIRES], [0.14, 0.30, 0.26, 0.30]),
        ("note", "Display jumpers: 8 male Dupont jumpers. The male end goes into the display's 26-pin socket (the one "
         "that would normally plug onto the Pi), the stripped end into the shim. That socket is numbered like the "
         "Pi header: pin 1 is the square pad, odd pins on one row, even pins on the other, pin 2 in the corner next "
         "to pin 1. If the display's own printed labels disagree with this table, follow the labels. The display "
         "picture itself comes over HDMI, so the screen works even if a touch wire is wrong."),
        ("table", ["Part", "Wire", "Shim terminal", "Notes"],
         [list(r) for r in OTHER_WIRES], [0.17, 0.27, 0.18, 0.38]),
        ("note", "Shutter button LED: check the voltage printed on the button or its listing. A 5 V LED goes straight "
         "to 5V. A 12 V LED will be dim or dark on 5 V. A bare 3 V LED needs a 100 ohm resistor in series."),
        ("table", ["Link", "Cable", "From / to"], [list(r) for r in CABLES], [0.18, 0.22, 0.60]),
        ("steps", [
            "CSI ribbon at the Pi: lift the socket's latch, slide the ribbon in with its blue stiffener facing the "
            "USB and Ethernet ports, press the latch down. At the camera board the metal contacts face the board.",
            "Several wires share 5V and GND. Use a different shim terminal for each where you can. If two wires must "
            "share one terminal, twist them together before tightening.",
            "Flash ring power: 16 LEDs at full white draw about 1 A from the Pi's 5 V. Keep software brightness at "
            "about 30% to stay inside what the bank and the Pi's power path can supply.",
            "Label both ends of each wire with tape. It helps when the case is closed around them.",
        ]),
    ]),
    ("G. Bench test", "Power the Pi from the bank with the USB-A to micro-USB lead, everything still on the table.", [
        ("steps", [
            "Display: the desktop shows on the 3.5 in screen.",
            "Touch: tap an icon. If the pointer goes to the wrong place, check the TP_ wires, then run the vendor's "
            "rotate script (<font face='Courier'>cd LCD-show</font>, <font face='Courier'>sudo ./rotate.sh 90</font>, "
            "try 0, 90, 180 or 270) until the picture and touch match the way the display is mounted.",
            "Camera: <font face='Courier'>libcamera-hello -t 5000</font> shows a 5 second preview "
            "(<font face='Courier'>rpicam-hello</font> on newer releases).",
            "Button: <font face='Courier'>pinctrl get 17</font> (or <font face='Courier'>raspi-gpio get 17</font>) "
            "reads hi, and lo while the button is held, once the pull-up is set in your program or with "
            "<font face='Courier'>pinctrl set 17 ip pu</font>.",
            "Flash ring: run a short WS2812 test on GPIO 18 (for example the rpi_ws281x or Adafruit NeoPixel "
            "example, 16 LEDs, brightness 0.3). Run it with sudo.",
            "Charging: plug a USB-C charger into the panel port and check the bank's charge LEDs light.",
            "Fix anything that fails now. Then shut down and unplug the micro-USB lead.",
        ]),
    ]),
    ("H. Assemble", "Follow Steps 1 to 10 earlier in this guide (the pictures show each one). The wiring above goes "
     "in at these points.", [
        ("steps", [
            "Steps 1 to 3: inserts, lens module, lens into the screen shell. The flash ring pigtail points to the top.",
            "Step 4: display into the bezel, header edge toward the top of the camera. Plug the 8 jumpers and the "
            "HDMI ribbon into the display now, while you can see both. The small board on the HDMI plug points "
            "back, away from the screen.",
            "Step 5: tilt feet.",
            "Step 6: bank, clamp, Pi and shim on the frame. Leave the bank's USB-A lead plugged into the bank.",
            "Step 7: plug the CSI ribbon into the Pi, then lower the frame (Pi side toward the display). Before the "
            "frame screws go in, land the 8 display jumpers and the 3 flash ring wires on the shim, and plug the "
            "HDMI ribbon into the Pi. Fold the extra HDMI ribbon flat behind the display. Then screw the frame down "
            "and plug the micro-USB lead into the Pi.",
            "Step 8: button and panel USB-C into the back shell.",
            "Step 9: land the 4 button wires on the shim, plug the panel USB-C lead into the bank's USB-C port, "
            "then close the case. If the shells do not meet, a wire is caught: open it and look.",
            "Step 10: bumpers, microSD card through the access door, door screws.",
        ]),
    ]),
    ("I. First power-on in the case", "", [
        ("steps", [
            "Turn the bank on (press its button through the notch, case open) or plug in the charger. The Pi "
            "boots and the display lights.",
            "Repeat the bench test: touch, camera preview, shutter button, flash ring.",
            "Stand the camera on a table on one foot and press the shutter firmly. It should not tip.",
            "Software for the photobooth itself (preview, countdown, flash, saving photos) is a separate project. "
            "Mirror the preview so it feels like a mirror. Do not mirror the saved photo.",
        ]),
    ]),
    ("Troubleshooting", "", [
        ("table", ["Problem", "Check"], [
            ["Screen black", "HDMI ribbon seated at both ends; 5V and GND jumpers; the driver script ran and rebooted."],
            ["Screen works, touch does not", "TP_ jumpers (pins 19, 21, 22, 23, 26) and 3.3 V on pin 1; SPI on."],
            ["Touch is mirrored or rotated", "rotate.sh in the LCD-show folder, then re-test."],
            ["No camera", "CSI ribbon direction at both ends; latch fully closed; camera enabled."],
            ["Button does nothing", "NO and C wires on GPIO 17 and GND; pull-up set in software."],
            ["Ring dark or wrong colours", "Wire on DIN, not DOUT; 5V and GND; LED count 16; run as sudo."],
            ["Pi restarts when the flash fires", "Lower ring brightness; check the micro-USB lead is short and firm."],
        ], [0.32, 0.68]),
    ]),
]
