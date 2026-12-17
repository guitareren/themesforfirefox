# themesforfirefox

A curated collection of handcrafted Mozilla Firefox themes, built as static WebExtension themes (`manifest.json` / `.xpi`).

## Themes

### Obsidian Starlight

A minimalist obsidian-dark theme featuring a sparse starlight header banner (`2560x200`) that transitions smoothly into a deep purple right-edge glow, paired with soft smoke white accents and subtle dark purple details.

![Obsidian Starlight Preview](themes/obsidian-starlight/assets/preview.png)

- [Obsidian Starlight Documentation & Installation](themes/obsidian-starlight/README.md)

## Repository Structure

Each theme is self-contained under `themes/<theme-name>/` with its own manifest, assets, build scripts, and documentation:

```text
themesforfirefox/
├── themes/
│   └── obsidian-starlight/
│       ├── assets/            # Preview mockups
│       ├── scripts/           # Asset generator and .xpi packager
│       ├── theme/             # Firefox WebExtension theme (manifest.json, images, icons)
│       └── README.md          # Theme-specific documentation & installation guide
├── .gitignore
├── LICENSE
└── README.md
```

## License

This collection is licensed under the MIT License. See [LICENSE](LICENSE) for details.
