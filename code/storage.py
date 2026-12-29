"""Saving, listing, loading and deleting photos.

Every saved photo also gets a small copy in photos/.previews, sized for the
screen. The gallery and review screens load those: decoding a 5 MP JPEG on a
Pi 3 takes about half a second, the small copy is nearly instant.
"""

import time
from datetime import datetime

import pygame

import settings


def ensure_dirs():
    for folder in (settings.PHOTOS_DIR, settings.PREVIEWS_DIR, settings.PARTS_DIR):
        folder.mkdir(parents=True, exist_ok=True)


def new_photo_path(prefix="IMG", folder=None):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = folder or settings.PHOTOS_DIR
    path = folder / f"{prefix}_{stamp}.jpg"
    n = 2
    while path.exists():  # two shots in the same second
        path = folder / f"{prefix}_{stamp}_{n}.jpg"
        n += 1
    return path


def list_photos():
    """Saved photos, newest first."""
    photos = [p for p in settings.PHOTOS_DIR.glob("*.jpg") if p.is_file()]
    return sorted(photos, key=lambda p: p.stat().st_mtime, reverse=True)


def preview_path(photo):
    return settings.PREVIEWS_DIR / photo.name


def fit_size(size, box):
    """Largest size with the same aspect ratio as size that fits inside box."""
    scale = min(box[0] / size[0], box[1] / size[1])
    return max(1, int(size[0] * scale)), max(1, int(size[1] * scale))


def make_preview(photo, image=None):
    image = image or pygame.image.load(str(photo))
    small = pygame.transform.smoothscale(image, fit_size(image.get_size(), settings.SCREEN_SIZE))
    pygame.image.save(small, str(preview_path(photo)))
    return small


def load_preview(photo):
    """Screen-size Surface for a photo; builds the preview if it is missing."""
    small = preview_path(photo)
    try:
        if small.exists():
            return pygame.image.load(str(small))
        return make_preview(photo)
    except (pygame.error, OSError) as exc:
        print("Could not load", photo.name, exc)
        return None


def delete_photo(photo):
    for path in (photo, preview_path(photo)):
        try:
            path.unlink()
        except FileNotFoundError:
            pass


def compose_strip(parts, font_path=None):
    """Stack the strip frames into one tall image with a caption; return its path."""
    frame_w = 800
    margin = 40
    frames = []
    for part in parts:
        image = pygame.image.load(str(part))
        frames.append(pygame.transform.smoothscale(image, fit_size(image.get_size(), (frame_w, 10000))))
    frame_h = frames[0].get_height()
    caption_h = 120
    height = margin + len(frames) * (frame_h + margin) + caption_h
    strip = pygame.Surface((frame_w + 2 * margin, height))
    strip.fill(settings.WHITE)
    y = margin
    for frame in frames:
        strip.blit(frame, (margin, y))
        y += frame_h + margin
    font = pygame.font.Font(str(font_path) if font_path else None, 56)
    text = font.render(time.strftime("%d %B %Y").lstrip("0"), True, settings.BG_COLOR)
    strip.blit(text, text.get_rect(center=(strip.get_width() // 2, y + caption_h // 2 - margin // 2)))
    path = new_photo_path("STRIP")
    pygame.image.save(strip, str(path))
    make_preview(path, strip)
    return path
