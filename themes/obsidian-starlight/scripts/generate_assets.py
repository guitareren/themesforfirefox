#!/usr/bin/env python3
"""Deterministic asset generator for the Obsidian Starlight Firefox theme.

Generates:
  - theme/images/header.png  (2560x200 Firefox theme_frame banner)
  - theme/images/header.svg  (2560x200 vector source for the header banner)
  - theme/icons/icon-96.png  (96x96 add-on manager icon)
  - assets/preview.png       (1440x560 Firefox UI preview mockup)
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
THEME_IMAGES_DIR = ROOT_DIR / "theme" / "images"
THEME_ICONS_DIR = ROOT_DIR / "theme" / "icons"
ASSETS_DIR = ROOT_DIR / "assets"

SEED = 20260417

HEADER_WIDTH = 2560
HEADER_HEIGHT = 200

# Core palette tokens
COL_OBSIDIAN = (16, 16, 17)         # #101011
COL_PURPLE_GLOW = (28, 17, 40)      # #1c1128
COL_TOOLBAR = (20, 20, 23)          # #141417
COL_TAB_SELECTED = (24, 22, 29)     # #18161d
COL_GOLD = (168, 123, 45)           # #a87b2d
COL_GOLD_BRIGHT = (196, 145, 52)    # #c49134
COL_PURPLE_BORDER = (62, 37, 89)    # #3e2559
COL_PURPLE_HOVER = (91, 56, 130)    # #5b3882
COL_URL_BG = (18, 17, 22)           # #121116
COL_URL_BORDER = (39, 28, 54)       # #271c36
COL_SEP_TOP = (29, 23, 38)          # #1d1726
COL_SEP_BOTTOM = (28, 23, 36)       # #1c1724
COL_TEXT_PRIMARY = (232, 228, 218)  # #e8e4da
COL_TEXT_TOOLBAR = (230, 226, 216)  # #e6e2d8
COL_TEXT_MUTED = (158, 158, 172)    # #9e9eac
COL_ICONS = (200, 197, 188)         # #c8c5bc
COL_NTP_CARD = (23, 22, 28)         # #17161c

STAR_SILVER_BRIGHT = (216, 216, 230)  # #d8d8e6
STAR_SILVER_SOFT = (180, 180, 196)    # #b4b4c4
STAR_WARM_GOLD = (200, 150, 62)       # #c8963e


@dataclass(frozen=True)
class Star:
    x: float
    y: float
    radius: float
    color: Tuple[int, int, int]
    opacity: float
    halo: bool = False


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if x <= edge0:
        return 0.0
    if x >= edge1:
        return 1.0
    t = (x - edge0) / (edge1 - edge0)
    return t * t * (3.0 - 2.0 * t)


def lerp_rgb(
    c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float
) -> Tuple[int, int, int]:
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
    )


def generate_stars(
    width: int, height: int, count: int, seed: int
) -> list[Star]:
    """Generate sparse, naturally distributed starlight dots."""
    rng = random.Random(seed)
    stars: list[Star] = []
    min_dist = 36.0
    attempts = 0
    max_attempts = count * 40

    while len(stars) < count and attempts < max_attempts:
        attempts += 1
        x = rng.uniform(18.0, width - 18.0)
        y = rng.uniform(10.0, height - 10.0)

        if any(math.hypot(x - s.x, y - s.y) < min_dist for s in stars):
            continue

        roll = rng.random()
        if roll < 0.55:
            # Tiny faint star speck (~1px)
            radius = rng.uniform(0.65, 1.05)
            opacity = rng.uniform(0.24, 0.56)
            halo = False
        elif roll < 0.86:
            # Medium star dot (~1.5px - 2px)
            radius = rng.uniform(1.1, 1.65)
            opacity = rng.uniform(0.42, 0.76)
            halo = False
        else:
            # Subtle brighter star dot (~2px - 2.6px)
            radius = rng.uniform(1.7, 2.35)
            opacity = rng.uniform(0.58, 0.86)
            halo = True

        color_roll = rng.random()
        if color_roll < 0.54:
            color = STAR_SILVER_BRIGHT
        elif color_roll < 0.85:
            color = STAR_SILVER_SOFT
        else:
            color = STAR_WARM_GOLD
            opacity = min(opacity, rng.uniform(0.26, 0.46))

        stars.append(Star(x=x, y=y, radius=radius, color=color, opacity=opacity, halo=halo))

    return stars


def build_header_gradient(width: int, height: int) -> Image.Image:
    """Create the obsidian (#101011) -> dark purple (#1c1128) right-edge banner."""
    strip = Image.new("RGB", (width, 1))
    pixels = strip.load()
    start_frac = 0.70
    for x in range(width):
        frac = x / max(1, width - 1)
        t = smoothstep(start_frac, 1.0, frac)
        pixels[x, 0] = lerp_rgb(COL_OBSIDIAN, COL_PURPLE_GLOW, t)
    return strip.resize((width, height), Image.Resampling.NEAREST).convert("RGBA")


def draw_stars_overlay(
    width: int, height: int, stars: Iterable[Star], scale: int = 2
) -> Image.Image:
    """Render antialiased star dots at supersampled resolution."""
    overlay = Image.new("RGBA", (width * scale, height * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    for star in stars:
        cx = star.x * scale
        cy = star.y * scale
        r = star.radius * scale

        if star.halo:
            hr = r * 2.2
            halo_alpha = int(round(255 * star.opacity * 0.16))
            draw.ellipse(
                (cx - hr, cy - hr, cx + hr, cy + hr),
                fill=(*star.color, halo_alpha),
            )

        core_alpha = int(round(255 * star.opacity))
        draw.ellipse(
            (cx - r, cy - r, cx + r, cy + r),
            fill=(*star.color, core_alpha),
        )

    if scale > 1:
        overlay = overlay.resize((width, height), Image.Resampling.LANCZOS)
    return overlay


def generate_header() -> Image.Image:
    """Generate theme/images/header.png and theme/images/header.svg."""
    THEME_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    stars = generate_stars(HEADER_WIDTH, HEADER_HEIGHT, count=56, seed=SEED)

    base = build_header_gradient(HEADER_WIDTH, HEADER_HEIGHT)
    stars_layer = draw_stars_overlay(HEADER_WIDTH, HEADER_HEIGHT, stars, scale=2)
    header_img = Image.alpha_composite(base, stars_layer).convert("RGB")

    png_path = THEME_IMAGES_DIR / "header.png"
    header_img.save(png_path, format="PNG", optimize=True)

    # Generate matching vector SVG source
    svg_lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{HEADER_WIDTH}" height="{HEADER_HEIGHT}" '
        f'viewBox="0 0 {HEADER_WIDTH} {HEADER_HEIGHT}">',
        "  <defs>",
        '    <linearGradient id="obsidian-twilight" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="{rgb_to_hex(COL_OBSIDIAN)}" />',
        f'      <stop offset="70%" stop-color="{rgb_to_hex(COL_OBSIDIAN)}" />',
        f'      <stop offset="82%" stop-color="{rgb_to_hex(lerp_rgb(COL_OBSIDIAN, COL_PURPLE_GLOW, smoothstep(0.70, 1.0, 0.82)))}" />',
        f'      <stop offset="92%" stop-color="{rgb_to_hex(lerp_rgb(COL_OBSIDIAN, COL_PURPLE_GLOW, smoothstep(0.70, 1.0, 0.92)))}" />',
        f'      <stop offset="100%" stop-color="{rgb_to_hex(COL_PURPLE_GLOW)}" />',
        "    </linearGradient>",
        "  </defs>",
        f'  <rect width="{HEADER_WIDTH}" height="{HEADER_HEIGHT}" fill="url(#obsidian-twilight)" />',
        '  <g id="starlight">',
    ]

    for star in stars:
        hex_col = rgb_to_hex(star.color)
        if star.halo:
            svg_lines.append(
                f'    <circle cx="{star.x:.1f}" cy="{star.y:.1f}" r="{star.radius * 2.2:.2f}" '
                f'fill="{hex_col}" fill-opacity="{star.opacity * 0.16:.3f}" />'
            )
        svg_lines.append(
            f'    <circle cx="{star.x:.1f}" cy="{star.y:.1f}" r="{star.radius:.2f}" '
            f'fill="{hex_col}" fill-opacity="{star.opacity:.3f}" />'
        )

    svg_lines.extend(["  </g>", "</svg>", ""])
    svg_path = THEME_IMAGES_DIR / "header.svg"
    svg_path.write_text("\n".join(svg_lines), encoding="utf-8")

    return header_img


def draw_four_point_star(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    outer_r: float,
    inner_r: float,
    fill: Tuple[int, int, int, int],
) -> None:
    points = []
    for i in range(8):
        angle = math.radians(i * 45.0 - 90.0)
        r = outer_r if i % 2 == 0 else inner_r
        points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    draw.polygon(points, fill=fill)


def generate_icon() -> None:
    """Generate a crisp 96x96 theme icon at theme/icons/icon-96.png."""
    THEME_ICONS_DIR.mkdir(parents=True, exist_ok=True)
    size = 96
    scale = 4
    w = size * scale

    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))

    # Diagonal obsidian -> dark purple gradient fill
    grad = Image.new("RGBA", (w, w))
    px = grad.load()
    for y in range(w):
        for x in range(w):
            t = smoothstep(0.25, 1.0, (x * 0.72 + y * 0.28) / w)
            r, g, b = lerp_rgb(COL_OBSIDIAN, COL_PURPLE_GLOW, t)
            px[x, y] = (r, g, b, 255)

    mask = Image.new("L", (w, w), 0)
    mask_draw = ImageDraw.Draw(mask)
    pad = 12
    mask_draw.rounded_rectangle((pad, pad, w - pad, w - pad), radius=76, fill=255)
    img.paste(grad, (0, 0), mask)

    overlay = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Soft dark-gold glow behind center star
    glow = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse((w * 0.24, w * 0.24, w * 0.76, w * 0.76), fill=(*COL_GOLD, 65))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=28))
    img = Image.alpha_composite(img, glow)

    # Sparse decorative specks
    specks = [
        (0.24, 0.28, 5.5, STAR_SILVER_BRIGHT, 190),
        (0.75, 0.25, 4.5, STAR_SILVER_SOFT, 165),
        (0.28, 0.74, 4.0, STAR_WARM_GOLD, 150),
        (0.76, 0.70, 6.0, STAR_SILVER_BRIGHT, 185),
        (0.64, 0.34, 3.2, STAR_WARM_GOLD, 135),
    ]
    for fx, fy, sr, scol, sa in specks:
        sx, sy = fx * w, fy * w
        draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(*scol, sa))

    # Central 4-point starlight emblem
    draw_four_point_star(draw, w / 2, w / 2, outer_r=92, inner_r=22, fill=(*COL_GOLD_BRIGHT, 235))
    draw_four_point_star(draw, w / 2, w / 2, outer_r=62, inner_r=14, fill=(*COL_TEXT_PRIMARY, 245))

    # Crisp 1.5px (6px at 4x) dark gold border
    draw.rounded_rectangle(
        (pad + 3, pad + 3, w - pad - 3, w - pad - 3),
        radius=74,
        outline=(*COL_GOLD, 235),
        width=6,
    )

    final = Image.alpha_composite(img, overlay).resize((size, size), Image.Resampling.LANCZOS)
    final.save(THEME_ICONS_DIR / "icon-96.png", format="PNG", optimize=True)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/usr/share/fonts/truetype/Roboto-Medium.ttf",
            "/usr/share/fonts/truetype/Roboto-Bold.ttf",
            "/usr/share/fonts/truetype/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/Roboto-Regular.ttf",
            "/usr/share/fonts/truetype/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def generate_preview(header_img: Image.Image) -> None:
    """Generate a high-craft Firefox UI preview mockup at assets/preview.png."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    canvas_w, canvas_h = 1440, 560
    pad = 26
    win_x0, win_y0 = pad, pad
    win_x1, win_y1 = canvas_w - pad, canvas_h - pad
    win_w = win_x1 - win_x0
    win_h = win_y1 - win_y0

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (9, 9, 11, 255))

    # Soft shadow under browser window
    shadow = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle(
        (win_x0, win_y0 + 6, win_x1, win_y1 + 6),
        radius=14,
        fill=(0, 0, 0, 170),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=14))
    canvas = Image.alpha_composite(canvas, shadow)

    # Browser window surface
    win = Image.new("RGBA", (win_w, win_h), (*COL_OBSIDIAN, 255))
    wdraw = ImageDraw.Draw(win)

    tab_strip_h = 48
    toolbar_h = 48

    # 1. Tab strip header using the actual generated header banner (resized horizontally to preserve gradient)
    header_strip = header_img.resize((win_w, 108), Image.Resampling.LANCZOS).crop(
        (0, 0, win_w, tab_strip_h)
    )
    win.paste(header_strip.convert("RGBA"), (0, 0))

    font_tab = load_font(13, bold=False)
    font_tab_active = load_font(13, bold=True)
    font_url = load_font(14, bold=False)
    font_title = load_font(30, bold=True)
    font_sub = load_font(15, bold=False)
    font_card_title = load_font(14, bold=True)
    font_card_hex = load_font(13, bold=False)
    font_footer = load_font(12, bold=False)

    # Tabs: Active + 3 inactive (one hovered)
    tabs = [
        {"title": "Obsidian Starlight — GitHub", "state": "active", "dot": COL_GOLD_BRIGHT},
        {"title": "MDN Web Docs", "state": "inactive", "dot": (122, 106, 146)},
        {"title": "Firefox Add-ons (Hover)", "state": "hover", "dot": (146, 114, 186)},
        {"title": "New Tab", "state": "inactive", "dot": (110, 110, 124)},
    ]

    tab_x = 12
    tab_y = 7
    tab_w = 228
    tab_h = 34

    for tab in tabs:
        box = (tab_x, tab_y, tab_x + tab_w, tab_y + tab_h)
        if tab["state"] == "active":
            # Subtle outer glow around active tab
            wdraw.rounded_rectangle(
                (box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1),
                radius=8,
                outline=(*COL_GOLD, 60),
                width=1,
            )
            wdraw.rounded_rectangle(
                box,
                radius=7,
                fill=(*COL_TAB_SELECTED, 255),
                outline=(*COL_GOLD, 255),
                width=1,
            )
            text_col = (*COL_TEXT_PRIMARY, 255)
            tfont = font_tab_active
        elif tab["state"] == "hover":
            wdraw.rounded_rectangle(
                box,
                radius=7,
                fill=(40, 27, 56, 118),
                outline=(*COL_PURPLE_HOVER, 255),
                width=1,
            )
            text_col = (214, 210, 224, 255)
            tfont = font_tab
        else:
            wdraw.rounded_rectangle(
                box,
                radius=7,
                fill=(18, 17, 21, 95),
                outline=(*COL_PURPLE_BORDER, 255),
                width=1,
            )
            text_col = (*COL_TEXT_MUTED, 255)
            tfont = font_tab

        # Mini favicon dot
        dot_x = tab_x + 14
        dot_y = tab_y + tab_h // 2
        wdraw.ellipse((dot_x - 4, dot_y - 4, dot_x + 4, dot_y + 4), fill=(*tab["dot"], 255))

        # Tab title
        wdraw.text((tab_x + 28, tab_y + 9), tab["title"], font=tfont, fill=text_col)

        # Close 'x' icon on right of tab
        cx, cy = tab_x + tab_w - 15, tab_y + tab_h // 2
        xcol = (180, 176, 186, 210) if tab["state"] == "active" else (126, 122, 138, 170)
        wdraw.line((cx - 3, cy - 3, cx + 3, cy + 3), fill=xcol, width=1)
        wdraw.line((cx - 3, cy + 3, cx + 3, cy - 3), fill=xcol, width=1)

        tab_x += tab_w + 7

    # '+' New Tab button
    plus_x = tab_x + 12
    plus_y = tab_y + tab_h // 2
    wdraw.line((plus_x - 5, plus_y, plus_x + 5, plus_y), fill=(*COL_ICONS, 220), width=2)
    wdraw.line((plus_x, plus_y - 5, plus_x, plus_y + 5), fill=(*COL_ICONS, 220), width=2)

    # Right-side window controls (Minimize, Maximize, Close)
    ctrl_y = tab_strip_h // 2
    ctrl_x = win_w - 108
    # Minimize
    wdraw.line((ctrl_x - 5, ctrl_y + 2, ctrl_x + 5, ctrl_y + 2), fill=(*COL_ICONS, 210), width=1)
    # Maximize
    ctrl_x += 34
    wdraw.rectangle((ctrl_x - 5, ctrl_y - 4, ctrl_x + 5, ctrl_y + 4), outline=(*COL_ICONS, 210), width=1)
    # Close
    ctrl_x += 34
    wdraw.line((ctrl_x - 5, ctrl_y - 5, ctrl_x + 5, ctrl_y + 5), fill=(*COL_ICONS, 220), width=1)
    wdraw.line((ctrl_x - 5, ctrl_y + 5, ctrl_x + 5, ctrl_y - 5), fill=(*COL_ICONS, 220), width=1)

    # 2. Top toolbar separator
    wdraw.line((0, tab_strip_h, win_w, tab_strip_h), fill=(*COL_SEP_TOP, 255), width=1)

    # 3. Navigation Toolbar
    tb_y0 = tab_strip_h + 1
    tb_y1 = tb_y0 + toolbar_h
    wdraw.rectangle((0, tb_y0, win_w, tb_y1), fill=(*COL_TOOLBAR, 255))

    mid_y = tb_y0 + toolbar_h // 2
    icon_c = (*COL_ICONS, 235)

    # Back arrow
    bx = 24
    wdraw.line((bx + 6, mid_y, bx - 5, mid_y), fill=icon_c, width=2)
    wdraw.line((bx - 1, mid_y - 5, bx - 6, mid_y), fill=icon_c, width=2)
    wdraw.line((bx - 1, mid_y + 5, bx - 6, mid_y), fill=icon_c, width=2)

    # Forward arrow (muted)
    fx = 56
    muted_icon = (122, 120, 128, 175)
    wdraw.line((fx - 6, mid_y, fx + 5, mid_y), fill=muted_icon, width=2)
    wdraw.line((fx + 1, mid_y - 5, fx + 6, mid_y), fill=muted_icon, width=2)
    wdraw.line((fx + 1, mid_y + 5, fx + 6, mid_y), fill=muted_icon, width=2)

    # Reload circular arc with subtle hover pill
    rx = 90
    wdraw.rounded_rectangle(
        (rx - 14, mid_y - 14, rx + 14, mid_y + 14),
        radius=6,
        fill=(35, 27, 46, 255),
    )
    wdraw.arc((rx - 6, mid_y - 6, rx + 6, mid_y + 6), start=35, end=325, fill=icon_c, width=2)

    # Focused URL Bar
    url_x0 = 126
    url_x1 = win_w - 150
    url_y0 = tb_y0 + 7
    url_y1 = tb_y1 - 7
    # Soft focus ring
    wdraw.rounded_rectangle(
        (url_x0 - 1, url_y0 - 1, url_x1 + 1, url_y1 + 1),
        radius=8,
        outline=(*COL_GOLD, 72),
        width=1,
    )
    wdraw.rounded_rectangle(
        (url_x0, url_y0, url_x1, url_y1),
        radius=7,
        fill=(*COL_URL_BG, 255),
        outline=(*COL_GOLD, 255),
        width=1,
    )

    # Lock icon inside URL bar
    lx = url_x0 + 16
    wdraw.rounded_rectangle((lx - 4, mid_y - 1, lx + 4, mid_y + 5), radius=1, outline=icon_c, width=1)
    wdraw.arc((lx - 3, mid_y - 6, lx + 3, mid_y), start=180, end=360, fill=icon_c, width=1)

    # URL text (protocol muted, domain crisp)
    wdraw.text((url_x0 + 34, url_y0 + 8), "https://", font=font_url, fill=(*COL_TEXT_MUTED, 230))
    wdraw.text(
        (url_x0 + 84, url_y0 + 8),
        "github.com/obsidian-starlight-firefox",
        font=font_url,
        fill=(*COL_TEXT_TOOLBAR, 255),
    )

    # Bookmark star inside URL bar (right side) in dark gold attention color
    draw_four_point_star(
        wdraw, url_x1 - 18, mid_y, outer_r=7, inner_r=2.8, fill=(*COL_GOLD_BRIGHT, 230)
    )

    # Right toolbar icons (downloads, puzzle/extensions, menu)
    menu_x = win_w - 30
    for dy in (-5, 0, 5):
        wdraw.line((menu_x - 7, mid_y + dy, menu_x + 7, mid_y + dy), fill=icon_c, width=2)

    ext_x = win_w - 66
    wdraw.rounded_rectangle((ext_x - 6, mid_y - 6, ext_x + 6, mid_y + 6), radius=2, outline=icon_c, width=2)

    dl_x = win_w - 102
    wdraw.line((dl_x, mid_y - 6, dl_x, mid_y + 3), fill=icon_c, width=2)
    wdraw.line((dl_x - 4, mid_y - 1, dl_x, mid_y + 4), fill=icon_c, width=2)
    wdraw.line((dl_x + 4, mid_y - 1, dl_x, mid_y + 4), fill=icon_c, width=2)
    wdraw.line((dl_x - 6, mid_y + 6, dl_x + 6, mid_y + 6), fill=icon_c, width=2)

    # 4. Bottom toolbar separator
    wdraw.line((0, tb_y1, win_w, tb_y1), fill=(*COL_SEP_BOTTOM, 255), width=1)

    # 5. New Tab Page Content Area (#101011)
    ntp_y0 = tb_y1 + 1
    wdraw.rectangle((0, ntp_y0, win_w, win_h), fill=(*COL_OBSIDIAN, 255))

    # Subtle ambient starlight specks in NTP background
    ntp_stars = generate_stars(win_w, win_h - ntp_y0, count=26, seed=SEED + 99)
    ntp_overlay = draw_stars_overlay(win_w, win_h - ntp_y0, ntp_stars, scale=2)
    win.alpha_composite(ntp_overlay, dest=(0, ntp_y0))

    # Centered Emblem + Title
    cx = win_w // 2
    emblem_y = ntp_y0 + 58
    draw_four_point_star(wdraw, cx, emblem_y, outer_r=18, inner_r=4.5, fill=(*COL_GOLD_BRIGHT, 235))
    draw_four_point_star(wdraw, cx, emblem_y, outer_r=11, inner_r=2.5, fill=(*COL_TEXT_PRIMARY, 245))

    title_text = "Obsidian Starlight"
    tb = wdraw.textbbox((0, 0), title_text, font=font_title)
    wdraw.text((cx - (tb[2] - tb[0]) // 2, ntp_y0 + 90), title_text, font=font_title, fill=(*COL_TEXT_PRIMARY, 255))

    sub_text = "Minimalist obsidian dark theme for Mozilla Firefox with subtle starlight & refined contours"
    sb = wdraw.textbbox((0, 0), sub_text, font=font_sub)
    wdraw.text((cx - (sb[2] - sb[0]) // 2, ntp_y0 + 132), sub_text, font=font_sub, fill=(*COL_TEXT_MUTED, 235))

    # Palette Cards Row (simulating NTP shortcut cards)
    cards = [
        ("Obsidian Frame", "#101011", COL_OBSIDIAN, COL_URL_BORDER),
        ("Right-Edge Glow", "#1c1128", COL_PURPLE_GLOW, COL_PURPLE_BORDER),
        ("Active Gold Contour", "#a87b2d", COL_GOLD, COL_GOLD),
        ("Inactive Purple Contour", "#3e2559", COL_PURPLE_BORDER, COL_PURPLE_HOVER),
    ]
    card_w = 228
    card_h = 112
    card_gap = 22
    total_w = len(cards) * card_w + (len(cards) - 1) * card_gap
    start_x = cx - total_w // 2
    card_y = ntp_y0 + 186

    for idx, (label, hex_code, swatch_rgb, border_rgb) in enumerate(cards):
        x0 = start_x + idx * (card_w + card_gap)
        y0 = card_y
        x1 = x0 + card_w
        y1 = y0 + card_h

        wdraw.rounded_rectangle(
            (x0, y0, x1, y1),
            radius=10,
            fill=(*COL_NTP_CARD, 255),
            outline=(*border_rgb, 210),
            width=1,
        )
        # Color swatch bar
        wdraw.rounded_rectangle(
            (x0 + 16, y0 + 16, x1 - 16, y0 + 50),
            radius=6,
            fill=(*swatch_rgb, 255),
            outline=(255, 255, 255, 22),
            width=1,
        )
        wdraw.text((x0 + 16, y0 + 62), label, font=font_card_title, fill=(*COL_TEXT_PRIMARY, 245))
        wdraw.text((x0 + 16, y0 + 84), hex_code, font=font_card_hex, fill=(*COL_TEXT_MUTED, 230))

    # Subtle footer legend
    footer_text = "WebExtension Theme (MV2)  •  Companion userChrome.css  •  2560x200 Starlight Header"
    fb = wdraw.textbbox((0, 0), footer_text, font=font_footer)
    wdraw.text(
        (cx - (fb[2] - fb[0]) // 2, win_h - 38),
        footer_text,
        font=font_footer,
        fill=(136, 134, 150, 200),
    )

    # Mask browser window with rounded corners & paste onto canvas
    win_mask = Image.new("L", (win_w, win_h), 0)
    ImageDraw.Draw(win_mask).rounded_rectangle((0, 0, win_w, win_h), radius=12, fill=255)
    canvas.paste(win, (win_x0, win_y0), win_mask)

    # Crisp subtle window outline
    cdraw = ImageDraw.Draw(canvas)
    cdraw.rounded_rectangle(
        (win_x0, win_y0, win_x1, win_y1),
        radius=12,
        outline=(*COL_URL_BORDER, 255),
        width=1,
    )

    canvas.convert("RGB").save(ASSETS_DIR / "preview.png", format="PNG", optimize=True)


def main() -> None:
    header_img = generate_header()
    generate_icon()
    generate_preview(header_img)
    print("Generated assets:")
    print(f"  - {THEME_IMAGES_DIR / 'header.png'} ({HEADER_WIDTH}x{HEADER_HEIGHT})")
    print(f"  - {THEME_IMAGES_DIR / 'header.svg'}")
    print(f"  - {THEME_ICONS_DIR / 'icon-96.png'} (96x96)")
    print(f"  - {ASSETS_DIR / 'preview.png'} (1440x560)")


if __name__ == "__main__":
    main()
