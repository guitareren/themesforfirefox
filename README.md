# themesforfirefox

A curated collection of handcrafted Mozilla Firefox themes, built as static WebExtension themes (`manifest.json` / `.xpi`).

## Themes

### Obsidian Starlight

A minimalist obsidian-dark theme featuring a sparse starlight header banner (`2560x200`) that transitions smoothly into a deep purple right-edge glow, paired with soft smoke white accents and subtle dark purple details.

![Obsidian Starlight Preview](themes/obsidian-starlight/assets/preview.png)

<a href="https://addons.mozilla.org/firefox/addon/obsidian-starlight/"><img src="assets/badges/get-the-addon.png" alt="Get the Add-on for Firefox" height="60"></a>

[![Version on Firefox Add-ons](https://img.shields.io/amo/v/obsidian-starlight?label=Firefox%20Add-ons&color=3e2559)](https://addons.mozilla.org/firefox/addon/obsidian-starlight/)

- [Obsidian Starlight Documentation & Installation](themes/obsidian-starlight/README.md)

### Starry Village

A Van Gogh *Starry Night* inspired theme featuring a panoramic painted header where glowing village houses rise behind a translucent address bar, flanked by pine trees, small cottages, and a golden crescent moon. The images were generated with AI.

![Starry Village Preview](themes/starry-village/assets/preview.png)

<!-- Uncomment once the Firefox Add-ons listing is live:
<a href="https://addons.mozilla.org/firefox/addon/starry-village/"><img src="assets/badges/get-the-addon.png" alt="Get the Add-on for Firefox" height="60"></a>

[![Version on Firefox Add-ons](https://img.shields.io/amo/v/starry-village?label=Firefox%20Add-ons&color=1c5091)](https://addons.mozilla.org/firefox/addon/starry-village/)
-->

- [Starry Village Documentation & Installation](themes/starry-village/README.md)

## Repository Structure

Each theme is self-contained under `themes/<theme-name>/` with its own manifest, assets, build scripts, and documentation:

```text
themesforfirefox/
├── assets/
│   └── badges/                # Official "Get the Add-on" button
├── themes/
│   ├── obsidian-starlight/
│   │   ├── assets/            # Preview mockups
│   │   ├── scripts/           # Asset generator and .xpi packager
│   │   ├── theme/             # Firefox WebExtension theme (manifest.json, images, icons)
│   │   └── README.md          # Theme-specific documentation & installation guide
│   └── starry-village/
│       ├── assets/            # Preview mockup and master artwork sources
│       ├── scripts/           # 4-layer asset generator and .xpi packager
│       ├── theme/             # Firefox WebExtension theme (manifest.json, layered images, icons)
│       └── README.md          # Theme-specific documentation & installation guide
├── .gitignore
├── LICENSE
└── README.md
```

## License

This collection is licensed under the MIT License. See [LICENSE](LICENSE) for details.
