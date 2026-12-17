# Obsidian Starlight for Mozilla Firefox

A minimalist, obsidian-dark Mozilla Firefox theme featuring a sparse starlight header banner that smoothly transitions into a deep purple right-edge glow, paired with refined dark gold/amber and dark purple UI contours.

![Obsidian Starlight Preview](assets/preview.png)

## Features

- **Obsidian Starlight Header (`2560x200`)**: Deep `#101011` obsidian sky across the left ~72% of the tab strip, smoothly blending into a dark purple (`#1c1128`) glow on the right edge, accented with sparse, softly rendered cool silver and warm amber starlight specks.
- **Harmonized Dark Palette**: Carefully balanced contrast across the tab strip, toolbar, URL bar, popups, sidebar, and New Tab Page (`color_scheme: "dark"`).
- **Companion `userChrome.css`**: Optional CSS stylesheet that adds crisp `1px` dark gold/amber (`#a87b2d`) contours to the active tab and focused URL bar, and subtle `1px` dark purple (`#3e2559`) contours with smooth hover states to inactive tabs.
- **Reproducible Asset Pipeline**: Deterministic Python scripts generate the PNG/SVG header, theme icon, preview mockup, and `.xpi` package.

## Color Palette

| Role | Token | Hex |
| --- | --- | --- |
| Primary Obsidian Frame / NTP | `frame`, `ntp_background` | `#101011` |
| Right-Edge Header Glow | Header gradient endpoint | `#1c1128` |
| Toolbar Surface | `toolbar` | `#141417` |
| Active Tab Surface | `tab_selected` | `#18161d` |
| Active Tab & Focus Accent | `tab_line`, `toolbar_field_border_focus` | `#a87b2d` |
| Loading / Attention Accent | `tab_loading`, `icons_attention` | `#c49134` |
| Inactive Tab / Popup Contour | `popup_border`, `userChrome.css` | `#3e2559` |
| Inactive Tab Hover Contour | `userChrome.css` hover | `#5b3882` |
| URL Bar Surface | `toolbar_field` | `#0d0d0f` |
| URL Bar Border | `toolbar_field_border` | `#271c36` |
| Primary UI Text | `tab_text`, `toolbar_text` | `#e8e4da` / `#e6e2d8` |
| Secondary Tab Text | `tab_background_text` | `#9e9eac` |
| New Tab Card Surface | `ntp_card_background` | `#17161c` |

## Installation

The theme consists of two parts: the **WebExtension theme** (colors and starlight header banner) and an optional **companion `userChrome.css`** (active dark gold and inactive dark purple tab contours).

### Part 1 — Installing the Theme Extension (`manifest.json` / `.xpi`)

#### Quick Local Test (Temporary Add-on)

Works identically on Linux, Windows, and macOS without signing:

1. Open Firefox and navigate to `about:debugging#/runtime/this-firefox`.
2. Click **Load Temporary Add-on...**.
3. Browse to this repository and select `theme/manifest.json`.

> Temporary add-ons remain active until Firefox is restarted.

#### Permanent Installation (`.xpi`)

1. Build the `.xpi` archive from `themes/obsidian-starlight/`:

   ```bash
   python3 scripts/build.py
   ```

   This validates `theme/manifest.json` and creates `dist/obsidian-starlight-firefox.xpi`.
2. **Standard Firefox Release**: Release builds of Firefox require add-ons to be signed by Mozilla before permanent installation. Submit `dist/obsidian-starlight-firefox.xpi` to the [Mozilla Add-ons Developer Hub (AMO)](https://addons.mozilla.org/developers/) (either publicly listed or self-distributed) to download a signed `.xpi`, then drag and drop it into Firefox or install it via `about:addons` -> gear icon -> **Install Add-on From File...**.
3. **Firefox Developer Edition / Nightly / Unbranded ESR**: Open `about:config`, set `xpinstall.signatures.required` to `false`, then install `dist/obsidian-starlight-firefox.xpi` via `about:addons` -> gear icon -> **Install Add-on From File...**.

### Part 2 — Installing `userChrome.css` (Active Gold & Inactive Purple Tab Contours)

Static Firefox WebExtension themes cannot style individual tab borders. To enable the `1px` dark gold (`#a87b2d`) active tab and URL bar focus contours along with the `1px` dark purple (`#3e2559`) inactive tab contours:

#### Step 1: Enable User Stylesheets

1. Open `about:config` in Firefox and accept the risk warning if prompted.
2. Search for `toolkit.legacyUserProfileCustomizations.stylesheets`.
3. Set its value to `true`.

#### Step 2: Locate Your Firefox Profile Directory

**Universal method (recommended on all operating systems):**

1. Open `about:support` in Firefox.
2. Under **Application Basics**, find **Profile Directory** (Linux) or **Profile Folder** (Windows / macOS).
3. Click **Open Directory** (Linux), **Open Folder** (Windows), or **Show in Finder** (macOS).

**Default profile paths by operating system:**

- **Linux**:
  - Modern XDG layout: `~/.config/mozilla/firefox/<profile>/chrome/`
  - Classic layout: `~/.mozilla/firefox/<profile>/chrome/`
  - Flatpak: `~/.var/app/org.mozilla.firefox/.mozilla/firefox/<profile>/chrome/`
- **Windows**:
  - `%APPDATA%\Mozilla\Firefox\Profiles\<profile>\chrome\`
- **macOS**:
  - `~/Library/Application Support/Firefox/Profiles/<profile>/chrome/`

*(Replace `<profile>` with your active profile folder name, typically ending in `.default-release`.)*

#### Step 3: Copy (or Symlink) `userChrome.css` and Restart Firefox

1. Inside your profile directory, create a `chrome` folder if it does not already exist.
2. Copy `chrome/userChrome.css` from this repository into that `chrome/` directory:
   - **Windows**: Copy `chrome\userChrome.css` to `%APPDATA%\Mozilla\Firefox\Profiles\<profile>\chrome\userChrome.css`.
   - **Linux / macOS (copy)**:

     ```bash
     mkdir -p "<profile-directory>/chrome"
     cp chrome/userChrome.css "<profile-directory>/chrome/userChrome.css"
     ```

   - **Linux / macOS (symlink, optional — stays synced with repository updates)**:

     ```bash
     mkdir -p "<profile-directory>/chrome"
     ln -sf "$(pwd)/chrome/userChrome.css" "<profile-directory>/chrome/userChrome.css"
     ```

3. Completely quit and restart Firefox for the stylesheet to take effect.

## Customization & Rebuild

Requires **Python 3.9+** and **Pillow** (`pip install pillow`).

```bash
# Regenerate header.png, header.svg, icon-96.png, and assets/preview.png
python3 scripts/generate_assets.py

# Validate theme/manifest.json and build dist/obsidian-starlight-firefox.xpi
python3 scripts/build.py
```

- Edit color tokens in `theme/manifest.json` and CSS variables in `chrome/userChrome.css`.
- Adjust star density, seed, or gradient stop positions in `scripts/generate_assets.py`.

## Project Structure

```text
obsidian-starlight/
├── assets/
│   └── preview.png            # Firefox UI preview mockup
├── chrome/
│   └── userChrome.css         # Companion tab & URL bar contour styles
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
