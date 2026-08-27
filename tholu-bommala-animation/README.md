# Tholu Bommala Animation

Animate the Balarama / Kuru royals shadow-puppet scene in two ways:

## 1. Quick preview (this repo)

```bash
pip install -r requirements.txt
python animate.py
```

Output: `output/tholu_bommala_scene.mp4` — 10s, 24fps, full-image **depth parallax**
(Balarama / cage / pavilion bands sway independently) plus **oil-lamp flicker** and
occasional **screen soft-focus** when puppets “pull off” the cotton screen.

This preserves the intact artwork. It does **not** articulate individual limb pivots
from a single flat PNG.

## 2. Production pivot animation (Gemini Omni)

For the full mechanical puppet motion (mace arc, flywhisk fan, head snaps at neck
hinges), use `gemini_motion_prompt.md` with **Gemini Omni** `image_to_video` and your
source still. That matches the movement breakdown you provided.

## Why not pure code from one PNG?

True Tholu Bommala pivot motion needs either:

- **Separated leather layers** (torso, upper arm, forearm, head…) exported from the
  source art, or
- **Generative image-to-video** (Gemini Omni, Veo) guided by puppet-motion prompts.

A single flat illustration cannot rotate a mace at the elbow without inpainting gaps.
