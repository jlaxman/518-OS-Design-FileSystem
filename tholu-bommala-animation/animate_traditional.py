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
OUTPUT = Path("/opt/cursor/artifacts/tholu_bommala_simple_puppet.mp4")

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
    # Balarama: mace hand, free hand, and two hinged lower legs.
    Joint(
        "balarama_mace_arm",
        (286, 365),
        ((105, 170), (390, 150), (440, 330), (365, 515), (225, 485), (165, 330)),
        lambda t: oscillate(t, 0.42, 4.0),
        30,
    ),
    Joint(
        "balarama_free_arm",
        (184, 390),
        ((90, 320), (225, 305), (245, 570), (185, 675), (105, 625)),
        lambda t: oscillate(t, 0.58, 5.0, 0.2),
        22,
    ),
    Joint(
        "balarama_left_leg",
        (205, 690),
        ((145, 620), (240, 620), (252, 875), (150, 885)),
        lambda t: oscillate(t, 0.48, 2.2),
        18,
    ),
    Joint(
        "balarama_right_leg",
        (304, 690),
        ((248, 620), (350, 620), (370, 875), (260, 885)),
        lambda t: oscillate(t, 0.48, -2.2),
        18,
    ),
    # Guards: very small rod-like hand/spear movement.
    Joint(
        "left_guard_arm",
        (430, 455),
        ((390, 350), (500, 350), (520, 720), (405, 720)),
        lambda t: oscillate(t, 0.52, 1.5),
        18,
    ),
    Joint(
        "right_guard_arm",
        (725, 455),
        ((680, 350), (795, 350), (810, 720), (690, 720)),
        lambda t: oscillate(t, 0.52, -1.5),
        18,
    ),
    # Duryodhana's dismissive hand.
    Joint(
        "duryodhana_hand",
        (885, 390),
        ((745, 315), (1030, 300), (1050, 530), (820, 555), (750, 465)),
        lambda t: oscillate(t, 0.46, 4.5, 0.35),
        26,
    ),
    # Attendants: restrained umbrella-hand and flywhisk arcs.
    Joint(
        "umbrella_hand",
        (1090, 390),
        ((1020, 285), (1210, 270), (1230, 570), (1035, 580)),
        lambda t: oscillate(t, 0.38, 2.0, 0.1),
        22,
    ),
    Joint(
        "flywhisk_arm",
        (1345, 390),
        ((1220, 150), (1585, 135), (1600, 575), (1300, 590), (1220, 450)),
        lambda t: oscillate(t, 0.62, 5.0, 0.15),
        28,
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
