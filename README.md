# themesforfirefox

A curated collection of handcrafted Mozilla Firefox themes combining static WebExtension themes (`manifest.json` / `.xpi`) with optional companion `userChrome.css` stylesheets for refined tab and toolbar styling.

## Themes

### Obsidian Starlight

A minimalist obsidian-dark theme featuring a sparse starlight header banner (`2560x200`) that transitions smoothly into a deep purple right-edge glow, paired with dark gold/amber active contours and subtle dark purple inactive tab contours.

![Obsidian Starlight Preview](themes/obsidian-starlight/assets/preview.png)

- [Obsidian Starlight Documentation & Installation](themes/obsidian-starlight/README.md)

## Repository Structure

Each theme is self-contained under `themes/<theme-name>/` with its own manifest, assets, companion stylesheet, build scripts, and documentation:

```text
themesforfirefox/
├── themes/
│   └── obsidian-starlight/
│       ├── assets/            # Preview mockups
│       ├── chrome/            # Companion userChrome.css
│       ├── scripts/           # Asset generator and .xpi packager
│       ├── theme/             # Firefox WebExtension theme (manifest.json, images, icons)
│       └── README.md          # Theme-specific documentation & installation guide
├── .gitignore
├── LICENSE
└── README.md
```

## License

This collection is licensed under the MIT License. See [LICENSE](LICENSE) for details.
