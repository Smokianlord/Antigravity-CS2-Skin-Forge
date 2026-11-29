# Antigravity CS2 Skin Forge

A Windows app that puts your own 2D pattern images onto CS2 weapon models and renders them with Blender, so you can see what a skin looks like on the gun.


## Download v1.3.3 for Windows

[**Download the Windows ZIP**](https://github.com/Smokianlord/Antigravity-CS2-Skin-Forge/releases/download/v1.3.3/Antigravity-CS2-Skin-Forge-v1.3.3-Windows.zip) · [Release notes](https://github.com/Smokianlord/Antigravity-CS2-Skin-Forge/releases/tag/v1.3.3) · [SHA-256 checksums](https://github.com/Smokianlord/Antigravity-CS2-Skin-Forge/releases/download/v1.3.3/Antigravity-CS2-Skin-Forge-v1.3.3-SHA256SUMS.txt)

Extract the **entire ZIP**, then run `Antigravity CS2 Skin Forge.exe`. Keep the included `Assets/Textures` folder and renderer beside the app. [Blender](https://www.blender.org/download/) 4.0+ is required separately.

### New in v1.3.3: four-decimal placement precision and export fixes

- **0.0001 placement steps:** Horizontal offset, vertical offset and scale now support four decimal places with exact typed values and single-step arrow/track nudges.
- **0.01 color steps:** Brightness, contrast and saturation use fine 0.01 steps across typed entry, spin arrows and slider clicks.
- **Preview & background fixes:** Live preview now works when Format is set to JPEG, and final PNG/JPEG exports apply the selected solid background color instead of rendering black.
- Includes all v1.3.1 Studio Pro lighting, surface normal/roughness handling and bundled weapon maps. Select **Studio Pro** and reset Color sliders to **1.0** for the intended look.

<img src="docs/images/rendering_fix_comparison_v1.3.1.jpg" alt="Rendering comparison: previous flat lighting above, updated reflections and shadows below" width="950">

<img src="docs/images/app_interface.png" alt="Antigravity CS2 Skin Forge main window" width="950">

## What it does

- Takes your texture images and maps them onto any of the 35 bundled CS2 weapon models.
- Shows a live 3D preview next to the controls while you adjust placement, scale, flip and colour.
- Renders the final images in the background with Blender (Cycles or Eevee) and saves `.blend` project files.
- Can render many weapon/texture combinations in one batch.

<img src="docs/images/placement_tab.png" alt="Placement tab with the live preview" width="950">

## Example renders — v1.3.1

| AK-47 | AWP |
| :---: | :---: |
| <img src="docs/images/showcase_weapon_rif_ak47.png" width="450" alt="AK-47 render"> | <img src="docs/images/showcase_weapon_snip_awp.png" width="450" alt="AWP render"> |
| **Desert Eagle** | **M4A1-S** |
| <img src="docs/images/showcase_weapon_pist_deagle.png" width="450" alt="Desert Eagle render"> | <img src="docs/images/showcase_weapon_rif_m4a1_silencer.png" width="450" alt="M4A1-S render"> |

## Features

- Tabs for each step: Textures, Weapons, Placement, Color, Render, Output.
- Add textures with the button or by dragging files onto the window.
- Sliders you can drag, type into or nudge with the arrow keys, each with a reset.
- Brightness, contrast and saturation, applied the same way to the preview and the final render.
- Transparent background or a solid colour (dark grey, deep blue, black, white, green screen).
- Weapon search by category, plus Select all, Clear and Random 3.
- 4 lighting setups: Studio Pro, Soft Workbench, Bright Flat, Dark Cinematic.
- Make a resized copy of a texture (4096 / 2048 / 1024 / 512 or custom). The original is never changed.
- Cancel a running batch at any time.

## Requirements

- Windows
- [Blender](https://www.blender.org/download/) 4.0 or newer. The app finds it automatically (including the Steam version); otherwise set `blender.exe` in the **Output** tab.

## How to use

1. Extract the full Windows ZIP and run `Antigravity CS2 Skin Forge.exe`. The models are built in; the included `Assets/Textures` folder supplies surface maps.
2. **Textures:** add your images and click the ones to include.
3. **Weapons:** tick the weapons to render.
4. **Placement:** position the pattern while watching the preview.
5. **Color:** adjust brightness, contrast, saturation and background.
6. **Render:** choose lighting, quality, engine (Cycles GPU is best) and batch mode.
7. Click **Generate skins & renders**.

## Run from source

Python 3.12+:

```bash
pip install -r requirements.txt
python gui_app.py
```

Build the Windows release (requires the bundled models and normal/roughness maps in `Assets`):

```bash
python -m pip install pyinstaller
python build_release.py
```

The build writes the executable, complete portable ZIP and checksums to `dist/v<version>/`. Weapon maps are saved as lossless PNGs and checked for identical pixels before packaging.

## Lighting and materials

Studio Pro uses directional overhead reflections, an offset front softbox and
restrained fill to keep paint bright while defining edges, rivets and recesses.
The material reads the roughness map's red channel explicitly and uses a thin
paint topcoat that follows the weapon's normal map. Lights are placed relative
to the camera so differently oriented models receive consistent illumination.

Blender 4.2+ uses Khronos PBR Neutral to control highlights; Blender 4.0/4.1 falls
back to Standard. Select Studio Pro and reset the Color sliders to 1.0 to judge
the material without additional color adjustments. Both Cycles and Eevee were
checked with Blender 5.3.0.

The renderer lives in `blender_headless_render.py` beside the executable. Updating
this script applies the lighting changes without rebuilding the executable.
The executable also includes a fallback renderer, so the script cannot be missing from a clean installation. Distribute the full ZIP to include the weapon surface maps.

This remains a Blender paint preview. Exact CS2 appearance requires checking the
finish in the [CS2 Workshop Item Editor](https://www.counter-strike.net/workshop/workshopfinishes).
