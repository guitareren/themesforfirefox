# Starry Village for Mozilla Firefox

A Van Gogh *Starry Night* inspired Mozilla Firefox theme featuring a panoramic painted header where glowing village houses rise behind a translucent address bar, flanked by pine trees, small cottages, and a golden crescent moon.

<a href="https://addons.mozilla.org/firefox/addon/starry-village/"><img src="../../assets/badges/get-the-addon.png" alt="Get the Add-on for Firefox" height="60"></a>

[![Version on Firefox Add-ons](https://img.shields.io/amo/v/starry-village?label=Firefox%20Add-ons&color=1c5091)](https://addons.mozilla.org/firefox/addon/starry-village/)

![Starry Village Preview](assets/preview.png)

> **AI-generated artwork:** The images in this theme were generated with AI.

## Features

- **Layered Starry Night Header (`136px` tall)**: Four image layers adapt to the window width. The moon stays on the right, the pine forest on the left, and the village in the center, while a seamless night sky tile fills the space between them.
- **Bookmarks Bar Reflection**: The village lights reflect softly below the houses when the Bookmarks Bar is open, fading into the midnight frame color (`#071a38`).
- **Midnight Glass Interface**: A nearly transparent toolbar and a translucent URL bar let the village show through. The URL bar darkens and gains a gold (`#f2e176`) border when focused.
- **Harmonized Dark Palette**: Matching midnight blue popups, sidebar, and New Tab Page (`color_scheme: "dark"`).
- **Reproducible Asset Pipeline**: Deterministic Python scripts build the header layers, theme icon, preview mockup, and `.xpi` package from the source artwork.

## Color Palette

| Role | Token | Value |
| --- | --- | --- |
| Primary Midnight Frame | `frame` | `#071a38` |
| Inactive Window Frame | `frame_inactive` | `#051329` |
| Toolbar Surface | `toolbar` | `rgba(5, 16, 38, 0.05)` |
| URL Bar Surface (Resting) | `toolbar_field` | `rgba(6, 18, 42, 0.30)` |
| URL Bar Surface (Focused) | `toolbar_field_focus` | `rgba(6, 18, 42, 0.88)` |
| Active Tab Surface | `tab_selected` | `rgba(6, 18, 42, 0.78)` |
| Active Tab & Focus Gold Accent | `tab_line`, `toolbar_field_border_focus` | `#f2e176` |
| Attention Icons Gold | `icons_attention` | `#f5e47a` |
| Selection Highlight Amber | `toolbar_field_highlight` | `#d8a113` |
| Active Tab Text | `tab_text` | `#fffbe6` |
| Toolbar Text | `toolbar_text` | `#f4f8ff` |
| Passive Tab Text, Icons & URL Text | `tab_background_text`, `icons`, `toolbar_field_text` | `#ffffff` |
| Popup Surface / Border | `popup` / `popup_border` | `#091e42` / `#275188` |
| Sidebar Surface / Border | `sidebar` / `sidebar_border` | `#071a38` / `#1a3d6e` |
| New Tab Background / Cards | `ntp_background` / `ntp_card_background` | `#071836` / `#0e2752` |

## Installation

### Firefox Add-ons (Recommended)

Install the signed theme with one click from [addons.mozilla.org](https://addons.mozilla.org/firefox/addon/starry-village/). Updates are delivered automatically.

<a href="https://addons.mozilla.org/firefox/addon/starry-village/"><img src="../../assets/badges/get-the-addon.png" alt="Get the Add-on for Firefox" height="60"></a>

### Quick Local Test (Temporary Add-on)

Works identically on Linux, Windows, and macOS without signing:

1. Open Firefox and navigate to `about:debugging#/runtime/this-firefox`.
2. Click **Load Temporary Add-on...**.
3. Browse to this repository and select `theme/manifest.json`.

> Temporary add-ons remain active until Firefox is restarted.

### Build From Source (`.xpi`)

1. Build the `.xpi` archive from `themes/starry-village/`:

   ```bash
   python3 scripts/build.py
   ```

   This validates `theme/manifest.json` and creates `dist/starry-village-firefox.xpi`.
2. The locally built archive is unsigned, so standard Firefox releases only accept it as a temporary add-on (see above). For a permanent install, use the signed version from [Firefox Add-ons](https://addons.mozilla.org/firefox/addon/starry-village/).
3. **Firefox Developer Edition / Nightly / ESR**: Open `about:config`, set `xpinstall.signatures.required` to `false`, then install the archive via `about:addons` -> gear icon -> **Install Add-on From File...**.

## Customization & Rebuild

Requires **Python 3.9+**, **Pillow**, and **NumPy** (`pip install pillow numpy`).

```bash
# Regenerate the header layers, icon-96.png, and assets/preview.png
python3 scripts/generate_assets.py

# Validate theme/manifest.json and build dist/starry-village-firefox.xpi
python3 scripts/build.py
```

- Edit color tokens in `theme/manifest.json` (and the matching constants in `scripts/generate_assets.py` for the icon and preview).
- Pass `--diagnostics <output-dir>` to `scripts/generate_assets.py` to also render mockups at `1366px`, `1920px`, and `2560px` widths.

## Project Structure

```text
starry-village/
├── assets/
│   ├── preview.png                      # Firefox UI preview mockup
│   └── sources/
│       ├── village-houses-source.jpg    # AI-generated village and church artwork
│       └── moonlit-cottages-source.jpg  # AI-generated cottages, pines and moon artwork
├── scripts/
│   ├── generate_assets.py               # Deterministic header, icon & preview generator
│   └── build.py                         # Manifest validator & .xpi packager
├── theme/
│   ├── icons/
│   │   └── icon-96.png                  # Add-on manager icon
│   ├── images/
│   │   ├── crescent-moon.png            # Right layer (theme_frame)
│   │   ├── pine-forest.png              # Left layer
│   │   ├── village-houses.png           # Center layer
│   │   └── night-sky-tile.png           # Repeating background layer
│   └── manifest.json                    # Firefox WebExtension theme manifest (MV2)
└── README.md
```

## License

This theme is licensed under the [MIT License](../../LICENSE).
