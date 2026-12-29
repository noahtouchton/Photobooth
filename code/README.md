# Camera app

Pygame app for the camera: live preview on the 480 x 320 touch screen, shutter
button on GPIO 17, WS2812 flash ring on GPIO 18, Pi camera (OV5647).

## How it works

| Screen | What you do |
|---|---|
| Live view (`scenes/camera_view.py`) | Shutter button takes a photo. **Menu** bottom left, last-photo thumbnail bottom right opens the gallery. |
| Shoot (`scenes/shoot.py`) | Countdown over the live view (the ring fills as it counts), then the screen goes white and the ring flashes while the photo is saved. Strip mode repeats this 4 times and stacks the frames into one image. Press the shutter again to skip the countdown, **Cancel** to stop. |
| Review (`scenes/review.py`) | Shows the result. **Keep**, the shutter button, or waiting 10 s goes back. **Delete** removes it. |
| Menu (`scenes/menu.py`) | Tap a row to change it: mode (single / strip), self-timer (off, 3, 5, 10 s), flash on/off, gallery, power off. Saved to `user_settings.json`. |
| Gallery (`scenes/gallery.py`) | Tap the left/right third or swipe to browse. **Delete** asks twice. |

Photos go to `photos/` (full size), with screen-size copies in `photos/.previews/`
and the single frames of each strip in `photos/.parts/`.

Code map: `main.py` starts it, `app.py` runs the loop and switches scenes,
`hardware/` wraps the button, camera and flash ring, `storage.py` saves and
loads photos, `ui.py` has the touch button and drawing helpers, `settings.py`
holds every fixed number (pins, sizes, colours, timings).

## Run it on a laptop

```bash
python -m venv .venv
.venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py              # add --camera fake for the test pattern
```

Space or Enter is the shutter button, the mouse is the touch screen, M opens the
menu, G the gallery, arrow keys browse the gallery, Esc or Q quits. With
`opencv-python` installed it uses your webcam, otherwise a moving test pattern.

## Set it up on the Pi

Do the display, touch and camera steps in the assembly guide (section E) first.
Then, logged in as `photobooth` (change `/home/photobooth` in `deploy/` if your user
name is different):

```bash
sudo apt update
sudo apt install -y python3-picamera2 python3-gpiozero python3-pip git
git clone <this repo> ~/Photobooth
cd ~/Photobooth/code
python3 -m venv --system-site-packages .venv   # so the venv sees picamera2 and gpiozero
.venv/bin/pip install pygame
.venv/bin/python main.py
```

`--system-site-packages` matters: picamera2 only installs through apt.

If the picture shows red and blue swapped, or upside down, change
`CAMERA_HFLIP` / `CAMERA_VFLIP` (orientation) in `settings.py`. Colour order is
handled in `hardware/camera.py`. If the camera fails to open, make sure the
**legacy** camera option in raspi-config is **off**: picamera2 needs the
libcamera stack (`rpicam-hello` or `libcamera-hello` should show a preview).

### Flash ring

The ring needs root, so a small helper drives it and the app talks to it over
UDP. GPIO 18's PWM is shared with analog audio, so turn audio off:

```bash
sudo pip3 install rpi_ws281x        # Bookworm or later: add --break-system-packages
echo "dtparam=audio=off" | sudo tee -a /boot/config.txt   # /boot/firmware/config.txt on Bookworm
sudo cp deploy/flashd.service /etc/systemd/system/
sudo systemctl enable --now flashd
```

Test: `echo -n on | nc -u -w0 127.0.0.1 5005`, then `off`. Brightness is
capped at 30% in `settings.py` (`RING_BRIGHTNESS`) to stay inside what the
power bank can supply. Without the helper the app still works, just with no ring.

### Start on boot

```bash
mkdir -p ~/.config/autostart
cp deploy/photobooth.desktop ~/.config/autostart/
```

The Pi must boot to the desktop with auto-login (raspi-config, System Options,
Boot / Auto Login, Desktop Autologin). The app starts fullscreen on the Pi.
**Power off** in the menu shuts the Pi down cleanly. Do that before switching
off the bank, or the SD card can corrupt.

To get out of the app on the Pi, plug in a keyboard and press Esc, or SSH in
and run `pkill -f main.py`.
