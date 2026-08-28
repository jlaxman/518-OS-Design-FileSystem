#!/usr/bin/env python3
"""Restrained Tholu Bommalata motion from one flat illustration.

The scene stays fixed. Small, repetitive local rotations are applied around the
visible leather-puppet joints, avoiding generative morphing or cinematic acting.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import cv2
import numpy as np

SOURCE = Path(
    "/home/ubuntu/.cursor/projects/workspace/assets/"
    "3ae1ed21-0ee3-4475-97fc-ea45c15ebacf.png"
)
OUTPUT = Path("/opt/cursor/artifacts/tholu_bommala_simple_puppet_v2.mp4")

FPS = 24
DURATION = 8.0
WIDTH = 1672
HEIGHT = 942


@dataclass(frozen=True)
class Joint:
    """A softly bounded image region rotating around a puppet rivet."""

    name: str
    pivot: tuple[int, int]
    polygon: tuple[tuple[int, int], ...]
    angle: Callable[[float], float]
    feather: int = 24


def oscillate(t: float, speed: float, amplitude: float, phase: float = 0.0) -> float:
    """Deliberately simple rod-driven back-and-forth movement."""
    return amplitude * math.sin((t * speed + phase) * math.tau)


JOINTS = (
    # Balarama: forearms and lower legs only. The torso and head never move.
    Joint(
        "balarama_mace_arm",
        (182, 490),
        ((72, 275), (177, 275), (234, 430), (230, 535), (150, 545), (105, 430)),
        lambda t: oscillate(t, 0.42, 5.5),
        18,
    ),
    Joint(
        "balarama_free_arm",
        (297, 505),
        ((267, 465), (336, 458), (355, 648), (294, 660)),
        lambda t: oscillate(t, 0.58, 7.0),
        15,
    ),
    Joint(
        "balarama_left_leg",
        (205, 690),
        ((155, 675), (235, 675), (232, 835), (155, 845)),
        lambda t: oscillate(t, 0.48, 3.0),
        12,
    ),
    Joint(
        "balarama_right_leg",
        (304, 690),
        ((245, 675), (328, 675), (330, 845), (248, 840)),
        lambda t: oscillate(t, 0.48, -3.0),
        12,
    ),
    # Guards: tiny wrist/spear movements, with their bodies fixed.
    Joint(
        "left_guard_arm",
        (423, 475),
        ((390, 430), (458, 425), (461, 625), (405, 630)),
        lambda t: oscillate(t, 0.52, 2.0),
        12,
    ),
    Joint(
        "right_guard_arm",
        (704, 475),
        ((675, 430), (748, 425), (754, 625), (690, 630)),
        lambda t: oscillate(t, 0.52, -2.0),
        12,
    ),
    # Duryodhana's extended forearm makes one plain dismissive gesture.
    Joint(
        "duryodhana_hand",
        (875, 400),
        ((755, 350), (918, 345), (930, 480), (770, 500)),
        lambda t: oscillate(t, 0.46, 6.0),
        16,
    ),
    # The umbrella remains essentially vertical; only the hand shifts slightly.
    Joint(
        "umbrella_hand",
        (1065, 405),
        ((1015, 350), (1115, 345), (1120, 510), (1028, 515)),
        lambda t: oscillate(t, 0.38, 1.5),
        12,
    ),
    # Far-right forearm and flywhisk move as one rigid leather piece.
    Joint(
        "flywhisk_arm",
        (1410, 395),
        ((1360, 220), (1575, 120), (1595, 455), (1380, 485)),
        lambda t: oscillate(t, 0.62, 6.0),
        18,
    ),
)


def padded_source() -> np.ndarray:
    image = cv2.imread(str(SOURCE), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(SOURCE)
    canvas = np.full((HEIGHT, WIDTH, 3), (72, 168, 212), dtype=np.uint8)
    h, w = image.shape[:2]
    canvas[: min(h, HEIGHT), : min(w, WIDTH)] = image[:HEIGHT, :WIDTH]
    return canvas


def joint_mask(joint: Joint) -> np.ndarray:
    mask = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)
    points = np.array(joint.polygon, dtype=np.int32)
    cv2.fillPoly(mask, [points], 255)
    kernel = joint.feather * 2 + 1
    return cv2.GaussianBlur(mask, (kernel, kernel), 0).astype(np.float32) / 255.0


def rotate_local(image: np.ndarray, joint: Joint, mask: np.ndarray, angle: float) -> np.ndarray:
    """Rotate pixels locally while leaving the screen and body fixed."""
    matrix = cv2.getRotationMatrix2D(joint.pivot, angle, 1.0)
    moved = cv2.warpAffine(
        image,
        matrix,
        (WIDTH, HEIGHT),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REFLECT_101,
    )
    alpha = mask[..., None]
    return np.clip(image * (1.0 - alpha) + moved * alpha, 0, 255).astype(np.uint8)


def lamp_flicker(image: np.ndarray, t: float) -> np.ndarray:
    """Subtle oil-lamp variation; no dramatic cinematic lighting."""
    brightness = 1.0 + 0.018 * math.sin(t * 8.7) + 0.010 * math.sin(t * 15.3)
    warm = np.array([0.98, 1.00, 1.025], dtype=np.float32)
    return np.clip(image.astype(np.float32) * brightness * warm, 0, 255).astype(np.uint8)


def main() -> None:
    source = padded_source()
    masks = {joint.name: joint_mask(joint) for joint in JOINTS}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    writer = cv2.VideoWriter(
        str(OUTPUT),
        cv2.VideoWriter_fourcc(*"mp4v"),
        FPS,
        (WIDTH, HEIGHT),
    )
    if not writer.isOpened():
        raise RuntimeError("Could not open video writer")

    try:
        for frame_number in range(round(FPS * DURATION)):
            t = frame_number / FPS
            frame = source.copy()
            for joint in JOINTS:
                frame = rotate_local(frame, joint, masks[joint.name], joint.angle(t))
            writer.write(lamp_flicker(frame, t))
    finally:
        writer.release()

    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
