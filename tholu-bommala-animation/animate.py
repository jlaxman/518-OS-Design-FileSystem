#!/usr/bin/env python3
"""
Tholu Bommala scene — whole-image atmospheric animation.

Subtle puppet-screen sway, oil-lamp flicker, and occasional soft-focus pull-back.
For full pivot-accurate limb motion, use gemini_motion_prompt.md with Gemini Omni.
"""

from __future__ import annotations

import math
import os

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from moviepy import ImageSequenceClip

SOURCE = "/home/ubuntu/.cursor/projects/workspace/assets/3ae1ed21-0ee3-4475-97fc-ea45c15ebacf.png"
OUTPUT = "/workspace/tholu-bommala-animation/output/tholu_bommala_scene.mp4"
FPS = 24
DURATION = 10.0
W, H = 1672, 942


def pad_source(img: Image.Image) -> Image.Image:
    if img.size == (W, H):
        return img.convert("RGB")
    out = Image.new("RGB", (W, H), (212, 168, 72))
    out.paste(img, (0, 0))
    return out


def render_frame(source: Image.Image, t: float) -> np.ndarray:
    # Puppet-screen sway: gentle zoom + pan mimics operator breathing behind screen
    sway_x = math.sin(t * 1.65) * 6 + math.sin(t * 2.4) * 2
    sway_y = math.sin(t * 2.4) * 5 + math.sin(t * 5.0) * 1.5
    zoom = 1.012 + 0.008 * math.sin(t * 1.8)
    tilt = math.sin(t * 3.6) ** 5 * 0.35

    nw, nh = int(W * zoom), int(H * zoom)
    scaled = source.resize((nw, nh), Image.Resampling.LANCZOS)
    cx = (nw - W) / 2 + sway_x
    cy = (nh - H) / 2 + sway_y
    x1, y1 = int(cx), int(cy)
    frame = scaled.crop((x1, y1, x1 + W, y1 + H))
    frame = frame.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=False)

    # Screen contact — puppets pull slightly off cotton screen
    if math.sin(t * 0.85) > 0.78:
        frame = frame.filter(ImageFilter.GaussianBlur(radius=1.0))

    # Oil-lamp backlight flicker
    lamp = 1.0 + 0.09 * math.sin(t * 9.1) + 0.06 * math.sin(t * 16.8)
    lamp += 0.04 * (math.sin(t * 24.2) ** 2)
    frame = ImageEnhance.Brightness(frame).enhance(lamp)
    frame = ImageEnhance.Color(frame).enhance(1.0 + 0.04 * math.sin(t * 11.3))

    rgba = frame.convert("RGBA")
    alpha = int(min(72, max(12, (0.12 + 0.06 * math.sin(t * 9.1)) * 255)))
    glow = Image.new("RGBA", (W, H), (255, 165, 45, alpha))
    rgba.alpha_composite(glow)
    return np.array(rgba.convert("RGB"))


def main() -> None:
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    source = pad_source(Image.open(SOURCE))

    total = int(FPS * DURATION)
    frames = []
    print(f"Rendering {total} frames...")
    for i in range(total):
        t = i / FPS
        frames.append(render_frame(source, t))
        if i % 48 == 0:
            print(f"  {i}/{total} ({t:.1f}s)")

    clip = ImageSequenceClip(frames, fps=FPS)
    clip.write_videofile(
        OUTPUT,
        codec="libx264",
        audio=False,
        preset="medium",
        ffmpeg_params=["-pix_fmt", "yuv420p", "-crf", "17"],
        logger=None,
    )
    print(f"Done: {OUTPUT}")


if __name__ == "__main__":
    main()
