#!/usr/bin/env python3
"""Generate the articulated Tholu Bommala clip with a public Wan 2.2 I2V Space."""

from __future__ import annotations

import base64
from pathlib import Path

from gradio_client import Client

SOURCE = Path(
    "/home/ubuntu/.cursor/projects/workspace/assets/"
    "3ae1ed21-0ee3-4475-97fc-ea45c15ebacf.png"
)
OUTPUT = Path("/opt/cursor/artifacts/tholu_bommala_articulated.mp4")

PROMPT = """
Traditional Andhra Pradesh Tholu Bommalata leather shadow-puppet performance.
Fixed camera and static decorative borders. Preserve every character, costume,
perforated leather texture, composition, and warm backlit folk-art style.
Balarama at far left angrily bobs on his central bamboo rod and leans forward.
His hinged right shoulder and elbow swing the mace forward toward the royal
pavilion, then return it to his shoulder; his free hand briefly points at the
cage. The cage and captive sway gently as one rigid leather piece while both
guards bob slightly with their spears remaining vertical. Duryodhana on the
right sways haughtily and makes a broad dismissive hinged-arm gesture toward
Balarama. The far-right attendant rhythmically waves the flywhisk up and down.
The umbrella bearer and umbrella sway gently together. Movements are limited,
angular, mechanical rotations around visible leather rivets, never natural
human motion. Rapid subtle orange oil-lamp flicker behind the cotton screen;
puppets occasionally soften slightly as they pull away and sharpen when pressed
back. No camera movement.
""".strip()

NEGATIVE_PROMPT = """
camera movement, zoom, pan, scene change, new characters, missing characters,
extra limbs, warped anatomy, photorealism, 3D CGI, smooth human motion, melting,
morphing, text, subtitles, watermark, cropped border, static image, blurry,
low quality, deformed hands, duplicate figures
""".strip()


def as_data_url(path: Path) -> str:
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    client = Client("prithivMLmods/Wan2.2-Fast", verbose=True)
    result = client.predict(
        image_b64=as_data_url(SOURCE),
        prompt=PROMPT,
        steps=6,
        negative_prompt=NEGATIVE_PROMPT,
        duration_seconds=5.0,
        guidance_scale=1.0,
        guidance_scale_2=1.0,
        seed=5182026,
        randomize_seed=False,
        api_name="/generate_video",
    )
    video_data = result["video"].split(",", 1)[1]
    OUTPUT.write_bytes(base64.b64decode(video_data))
    print(f"Saved {OUTPUT} (seed {result['seed']})")


if __name__ == "__main__":
    main()
