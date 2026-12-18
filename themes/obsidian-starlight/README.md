# Obsidian Starlight for Mozilla Firefox

A minimalist, obsidian-dark Mozilla Firefox theme featuring a sparse starlight header banner that smoothly transitions into a deep purple right-edge glow, paired with soft smoke white accents and dark purple details.

<a href="https://addons.mozilla.org/firefox/addon/obsidian-starlight/"><img src="../../assets/badges/get-the-addon.png" alt="Get the Add-on for Firefox" height="60"></a>

[![Version on Firefox Add-ons](https://img.shields.io/amo/v/obsidian-starlight?label=Firefox%20Add-ons&color=3e2559)](https://addons.mozilla.org/firefox/addon/obsidian-starlight/)

![Obsidian Starlight Preview](assets/preview.png)

## Features

- **Obsidian Starlight Header (`2560x200`)**: Deep `#101011` obsidian sky across the left ~72% of the tab strip, smoothly blending into a dark purple (`#1c1128`) glow on the right edge, accented with sparse, softly rendered silver and smoke white starlight specks.
- **Harmonized Dark Palette**: Carefully balanced contrast across the tab strip, toolbar, URL bar, popups, sidebar, and New Tab Page (`color_scheme: "dark"`).
- **Smoke White Accents**: Muted off-white (`#cfcbc4`) active tab line and URL bar focus border instead of a stark pure white, with a soft lavender (`#a68bd0`) attention color so notifications stay distinguishable from regular icons.
- **Reproducible Asset Pipeline**: Deterministic Python scripts generate the PNG/SVG header, theme icon, preview mockup, and `.xpi` package.

## Color Palette

| Role | Token | Hex |
| --- | --- | --- |
| Primary Obsidian Frame / NTP | `frame`, `ntp_background` | `#101011` |
| Right-Edge Header Glow | Header gradient endpoint | `#1c1128` |
| Toolbar Surface | `toolbar` | `#141417` |
| Active Tab Surface | `tab_selected` | `#18161d` |
| Active Tab Accent | `tab_line` | `#cfcbc4` |
| URL Bar Focus Border | `toolbar_field_border_focus` | `#b8b4ad` |
| Loading Indicator | `tab_loading` | `#e4e1da` |
| Attention Icons | `icons_attention` | `#a68bd0` |
| Popup Border | `popup_border` | `#3e2559` |
| URL Bar Surface | `toolbar_field` | `#0d0d0f` |
| URL Bar Border | `toolbar_field_border` | `#271c36` |
| Primary UI Text | `tab_text`, `toolbar_text` | `#e8e4da` / `#e6e2d8` |
| Secondary Tab Text | `tab_background_text` | `#9e9eac` |
| New Tab Card Surface | `ntp_card_background` | `#17161c` |

## Installation

### Firefox Add-ons (Recommended)

Install the signed theme with one click from [addons.mozilla.org](https://addons.mozilla.org/firefox/addon/obsidian-starlight/). Updates are delivered automatically.

<a href="https://addons.mozilla.org/firefox/addon/obsidian-starlight/"><img src="../../assets/badges/get-the-addon.png" alt="Get the Add-on for Firefox" height="60"></a>

### Quick Local Test (Temporary Add-on)

Works identically on Linux, Windows, and macOS without signing:

1. Open Firefox and navigate to `about:debugging#/runtime/this-firefox`.
2. Click **Load Temporary Add-on...**.
3. Browse to this repository and select `theme/manifest.json`.

> Temporary add-ons remain active until Firefox is restarted.

### Build From Source (`.xpi`)

1. Build the `.xpi` archive from `themes/obsidian-starlight/`:

   ```bash
   python3 scripts/build.py
   ```

   This validates `theme/manifest.json` and creates `dist/obsidian-starlight-firefox.xpi`.
2. The locally built archive is unsigned, so standard Firefox releases only accept it as a temporary add-on (see above). For a permanent install, use the signed version from [Firefox Add-ons](https://addons.mozilla.org/firefox/addon/obsidian-starlight/).
3. **Firefox Developer Edition / Nightly / ESR**: Open `about:config`, set `xpinstall.signatures.required` to `false`, then install the archive via `about:addons` -> gear icon -> **Install Add-on From File...**.

## Customization & Rebuild

Requires **Python 3.9+** and **Pillow** (`pip install pillow`).

```bash
# Regenerate header.png, header.svg, icon-96.png, and assets/preview.png
python3 scripts/generate_assets.py

# Validate theme/manifest.json and build dist/obsidian-starlight-firefox.xpi
python3 scripts/build.py
```

- Edit color tokens in `theme/manifest.json` (and the matching constants in `scripts/generate_assets.py` for the icon and preview).
- Adjust star density, seed, or gradient stop positions in `scripts/generate_assets.py`.

## Project Structure

```text
obsidian-starlight/
├── assets/
│   └── preview.png            # Firefox UI preview mockup
├── scripts/
│   ├── generate_assets.py     # Deterministic PNG/SVG asset & preview generator
│   └── build.py               # Manifest validator & .xpi packager
├── theme/
│   ├── icons/
│   │   └── icon-96.png        # Add-on manager icon
│   ├── images/
│   │   ├── header.png         # 2560x200 Firefox theme_frame banner
│   │   └── header.svg         # Vector source for the header banner
│   └── manifest.json          # Firefox WebExtension theme manifest (MV2)
└── README.md
```

## License

This theme is licensed under the [MIT License](../../LICENSE).
