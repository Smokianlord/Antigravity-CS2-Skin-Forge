# Antigravity CS2 Skin Forge v1.3.3

Released November 30, 2026. Windows 10/11, 64-bit.

## Finer texture placement & slider precision

- Horizontal position, vertical position and scale now accept four decimal places and move in `0.0001` steps with the spin arrows, arrow keys or slider-track clicks (up from `0.01`/`0.05` in v1.3.1).
- Exact values retain all four decimals through settings collection and the Blender render command.
- Numeric placement fields are wider so all digits remain visible.
- Brightness, contrast and saturation keep fine `0.01` steps across typed values, spin arrows and slider clicks.
- Original weapon geometry and texture images are unchanged; smaller steps help align texture details at high export resolutions.

## Preview & export fixes

- Fixed Live Preview failing with `FileNotFoundError` when export **Format** was set to **JPEG** (`_preview_worker` now renders the cached preview as PNG).
- Fixed final PNG and JPEG exports ignoring the chosen **Background** color (`Dark Grey`, `Deep Blue`, `Pure White`, `Green Screen`) when **Transparent** was unchecked: Blender now renders an RGBA pass first so color grading and background compositing match the Live Preview.
- Fixed `SliderField.setValue(..., emit=False)` emitting `changed`, updated the preview quality label to match the 8-sample preview renderer, added automatic Cycles CPU fallback when no supported GPU device is detected, and hardened Pillow large-image limits and UTF-8 Blender output decoding.

## Install or upgrade

1. Download `Antigravity-CS2-Skin-Forge-v1.3.3-Windows.zip` and extract the entire ZIP into a new folder.
2. Keep `Assets/Textures` and `blender_headless_render.py` beside the executable. Do not run the app from inside the ZIP.
3. Run `Antigravity CS2 Skin Forge.exe`. Blender 4.0+ must be installed separately.
4. Select **Studio Pro** and reset the Color sliders to **1.0** for the intended appearance.

## Downloads

- Windows portable ZIP (`Antigravity-CS2-Skin-Forge-v1.3.3-Windows.zip`): includes the executable, renderer, docs and all 68 bundled weapon normal/roughness maps.
- SHA-256 checksums (`Antigravity-CS2-Skin-Forge-v1.3.3-SHA256SUMS.txt`): verify the ZIP and executable before running.
