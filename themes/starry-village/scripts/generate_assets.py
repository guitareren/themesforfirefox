#!/usr/bin/env python3
"""Deterministic asset generator for the Starry Village Firefox theme.

Generates:
  - theme/images/crescent-moon.png  (490x136 RGBA, theme_frame: shifted moon + dark sky/pines for right controls)
  - theme/images/pine-forest.png    (390x136 RGBA, left wing: pines + 1-story cottages + left nav scrim)
  - theme/images/village-houses.png (880x136 RGBA, centerpiece: 2-3 story houses + church spire)
  - theme/images/night-sky-tile.png (520x136 RGB, seamless horizontally tileable 1-story backdrop)
  - theme/icons/icon-96.png         (96x96 RGBA add-on manager icon)
  - assets/preview.png              (1440x560 RGB Firefox UI preview mockup)

Optional CLI flag:
  --diagnostics <dir>   Also render pixel-exact Firefox chrome verification mockups
                        at 1366px, 1920px, and 2560px widths into <dir>.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT_DIR / "assets" / "sources"
THEME_IMAGES_DIR = ROOT_DIR / "theme" / "images"
THEME_ICONS_DIR = ROOT_DIR / "theme" / "icons"
ASSETS_DIR = ROOT_DIR / "assets"

CENTER_SRC = SOURCES_DIR / "village-houses-source.jpg"
WINGS_SRC = SOURCES_DIR / "moonlit-cottages-source.jpg"

# Firefox Proton top-chrome vertical geometry (aligned to `top` so Bookmarks Bar never shifts it)
ART_HEIGHT = 84        # y = 0..44 tab bar, y = 44..84 nav bar (urlbar at y = 48..80)
REFLECT_HEIGHT = 52    # y = 84..136 smooth painterly reflection for Bookmarks Bar
TOTAL_HEIGHT = ART_HEIGHT + REFLECT_HEIGHT  # 136px

# Header layer widths
CENTER_WIDTH = 880
LEFT_WIDTH = 390
RIGHT_WIDTH = 490
BG_TILE_WIDTH = 520

# Palette constants matching theme/manifest.json (balanced midnight glass)
COL_FRAME = (7, 26, 56)             # #071a38
COL_FRAME_DARK = (5, 19, 41)        # #051329
COL_SCRIM = np.array([3.0, 13.0, 33.0], dtype=np.float32)     # #030d21
COL_TAB_FILM = np.array([3.0, 13.0, 33.0], dtype=np.float32)  # #030d21
COL_NTP_BG = (7, 24, 54)            # #071836
COL_NTP_CARD = (14, 39, 82)         # #0e2752
COL_SIDEBAR = (7, 26, 56)           # #071a38
COL_SIDEBAR_BORDER = (26, 61, 110)  # #1a3d6e
COL_SIDEBAR_HI = (28, 76, 133)      # #1c4c85
COL_TAB_SEL = (6, 18, 42, 199)      # rgba(6, 18, 42, 0.78)
COL_TOOLBAR = (5, 16, 38, 13)       # rgba(5, 16, 38, 0.05)
COL_URL_BG = (6, 18, 42, 77)        # rgba(6, 18, 42, 0.30)
COL_URL_BORDER = (234, 218, 103, 107)
COL_GOLD = (234, 218, 103)          # #eada67
COL_GOLD_BRIGHT = (242, 225, 118)   # #f2e176
COL_ATTENTION = (245, 228, 122)     # #f5e47a
COL_AMBER = (216, 161, 19)          # #d8a113
COL_SKY_COBALT = (28, 80, 145)      # #1c5091
COL_SWIRL_BLUE = (136, 176, 203)    # #88b0cb
COL_TEXT = (244, 248, 255)          # #f4f8ff
COL_TEXT_WARM = (255, 251, 230)     # #fffbe6
COL_ICONS = (255, 255, 255)         # #ffffff
COL_TEXT_MUTED = (182, 202, 224)


def cosine_ramp(length: int) -> np.ndarray:
    """Smooth S-curve ramp from 0.0 to 1.0 over `length` pixels."""
    if length <= 1:
        return np.ones(max(0, length), dtype=np.float32)
    t = np.linspace(0.0, 1.0, length, dtype=np.float32)
    return 0.5 - 0.5 * np.cos(np.pi * t)


def harmonize_source_tones(
    center_rgb: Image.Image, wings_rgb: Image.Image
) -> Tuple[Image.Image, Image.Image]:
    """Subtly harmonize luminance/color between center and wings while protecting golden highlights."""
    c_arr = np.asarray(center_rgb, dtype=np.float32)
    w_arr = np.asarray(wings_rgb, dtype=np.float32)

    # Identify warm golden highlights (moon & windows) so we never dull them
    w_warm = np.clip((w_arr[:, :, 0] - w_arr[:, :, 2] - 25.0) / 80.0, 0.0, 1.0)[..., None]

    # Deepen wings' cool sky/midtones slightly to match center's rich midnight cobalt
    cool_scale = np.array([0.84, 0.87, 0.96], dtype=np.float32)
    w_adj = w_arr * (cool_scale * (1.0 - w_warm) + 1.0 * w_warm)
    w_adj = np.clip(w_adj, 0, 255)

    # Gently lift center midtone sky brightness a touch (~5%) to meet wings seamlessly
    c_warm = np.clip((c_arr[:, :, 0] - c_arr[:, :, 2] - 25.0) / 80.0, 0.0, 1.0)[..., None]
    c_scale = np.array([1.05, 1.04, 1.02], dtype=np.float32)
    c_adj = c_arr * (c_scale * (1.0 - c_warm) + 1.0 * c_warm)
    c_adj = np.clip(c_adj, 0, 255)

    c_out = Image.fromarray(c_adj.astype(np.uint8), mode="RGB")
    w_out = Image.fromarray(w_adj.astype(np.uint8), mode="RGB")

    # Gentle crispness polish after downsampling
    c_out = ImageEnhance.Contrast(c_out).enhance(1.04)
    w_out = ImageEnhance.Contrast(w_out).enhance(1.04)
    return c_out, w_out


def horizontal_crossfade(left_img: np.ndarray, right_img: np.ndarray, overlap: int) -> np.ndarray:
    """Seamlessly stitch `left_img` and `right_img` horizontally with a cosine crossfade."""
    h, wl, c = left_img.shape
    _, wr, _ = right_img.shape
    out_w = wl + wr - overlap
    out = np.zeros((h, out_w, c), dtype=np.float32)

    out[:, : wl - overlap] = left_img[:, : wl - overlap]
    out[:, wl:] = right_img[:, overlap:]

    alpha = cosine_ramp(overlap)[None, :, None]
    out[:, wl - overlap : wl] = (
        left_img[:, wl - overlap :] * (1.0 - alpha) + right_img[:, :overlap] * alpha
    )
    return out


def make_seamless_tile(strip: np.ndarray, target_width: int, blend_w: int = 56) -> np.ndarray:
    """Turn a panoramic strip into a seamlessly horizontally tileable (repeat-x) texture."""
    h, w, c = strip.shape
    need_w = target_width + blend_w
    if w < need_w:
        extra = need_w - w + 48
        seg = strip[:, 40 : 40 + extra]
        strip = horizontal_crossfade(strip, seg, overlap=48)

    src = strip[:, :need_w].astype(np.float32)
    tile = src[:, :target_width].copy()
    tail = src[:, target_width : target_width + blend_w]

    alpha = cosine_ramp(blend_w)[None, :, None]
    tile[:, :blend_w] = tail * (1.0 - alpha) + tile[:, :blend_w] * alpha
    return np.clip(tile, 0, 255).astype(np.float32)


def apply_uniform_midnight_film(
    art: np.ndarray,
    protect_moon_x: Tuple[int, int] | None = None,
    protect_feather: int = 28,
) -> np.ndarray:
    """Apply a completely uniform 44% midnight film (#030d21) across y=0..84px (zero banding).

    Gently protects:
      - Warm glowing yellow/amber village windows in y=32..84px (film reduced smoothly to ~22%)
      - The golden crescent moon in crescent-moon.png (film softened smoothly to ~24%)
    """
    out = art.astype(np.float32).copy()
    h, w, _ = out.shape

    # Completely uniform 0.44 midnight film across the full painting height
    film = np.full((h, w), 0.44, dtype=np.float32)

    # 1. Warm glowing village window protection (strictly in village zone y=32..84px)
    r, g, b = out[:, :, 0], out[:, :, 1], out[:, :, 2]
    warm_hue = np.clip((r - b - 30.0) / 70.0, 0.0, 1.0)
    warm_lum = np.clip((r - 135.0) / 75.0, 0.0, 1.0)
    win_y = np.zeros(h, dtype=np.float32)
    win_y[28:36] = cosine_ramp(8)
    win_y[36:h] = 1.0
    win_protect = warm_hue * warm_lum * win_y[:, None]
    # Reduce film from 0.44 down to 0.22 over lit village windows
    film = film - 0.22 * win_protect

    # 2. Golden crescent moon gentle protection (crescent-moon.png only)
    if protect_moon_x is not None:
        px0, px1 = protect_moon_x
        xs = np.arange(w, dtype=np.float32)
        left_rise = np.clip((xs - (px0 - protect_feather)) / max(1, protect_feather), 0.0, 1.0)
        right_fall = np.clip(((px1 + protect_feather) - xs) / max(1, protect_feather), 0.0, 1.0)
        left_rise = 0.5 - 0.5 * np.cos(np.pi * left_rise)
        right_fall = 0.5 - 0.5 * np.cos(np.pi * right_fall)
        moon_mask = np.minimum(left_rise, right_fall)[None, :]
        # Soften film from 0.44 down to 0.24 over the crescent moon
        film = np.minimum(film, 0.44 - 0.20 * moon_mask)

    film = np.clip(film, 0.22, 0.44)
    out = out * (1.0 - film[..., None]) + COL_TAB_FILM[None, None, :] * film[..., None]
    return np.clip(out, 0, 255)


def apply_left_nav_scrim(art: np.ndarray) -> np.ndarray:
    """Apply a wide, softly feathered scrim behind left nav icons (x=0..180, y=44..84).

    Scaled over the 0.44 base film for ~0.56 total effective darkness (zero hard edges).
    """
    out = art.astype(np.float32).copy()
    h, w, _ = out.shape

    # Extra 0.22 over 0.44 base -> 1 - 0.56 * 0.78 = 0.563 total effective darkness
    x_prof = np.zeros(w, dtype=np.float32)
    solid_x = min(w, 115)
    end_x = min(w, 180)
    x_prof[:solid_x] = 0.22
    if end_x > solid_x:
        x_prof[solid_x:end_x] = 0.22 * cosine_ramp(end_x - solid_x)[::-1]

    y_prof = np.zeros(h, dtype=np.float32)
    y_prof[36:46] = cosine_ramp(10)
    y_prof[46:h] = 1.0

    alpha = y_prof[:, None] * x_prof[None, :]
    out = out * (1.0 - alpha[..., None]) + COL_SCRIM[None, None, :] * alpha[..., None]
    return np.clip(out, 0, 255)


def apply_right_controls_scrim(art: np.ndarray) -> np.ndarray:
    """Apply wide, invisible-feather scrim behind extended right extension bar & window controls.

    Covers:
      - Extended right extension-icon bar: x = W-260..W, y = 44..84
      - Top-right window controls:         x = W-150..W, y = 0..42
    Scaled over the 0.44 base film for ~0.56 total effective darkness, staying cleanly clear of moon.
    """
    out = art.astype(np.float32).copy()
    h, w, _ = out.shape

    # Top-right window controls (x = W-180..W, full by W-125, y = 0..46)
    x_top = np.zeros(w, dtype=np.float32)
    t_start, t_solid = max(0, w - 180), max(0, w - 125)
    if t_solid > t_start:
        x_top[t_start:t_solid] = cosine_ramp(t_solid - t_start)
    x_top[t_solid:] = 1.0
    y_top = np.ones(h, dtype=np.float32)
    y_top[40:50] = cosine_ramp(10)[::-1]
    y_top[50:] = 0.0

    # Extended right extension-icon bar (x = W-275..W, full by W-215, y = 36..84)
    x_bot = np.zeros(w, dtype=np.float32)
    b_start, b_solid = max(0, w - 275), max(0, w - 215)
    if b_solid > b_start:
        x_bot[b_start:b_solid] = cosine_ramp(b_solid - b_start)
    x_bot[b_solid:] = 1.0
    y_bot = np.zeros(h, dtype=np.float32)
    y_bot[36:46] = cosine_ramp(10)
    y_bot[46:] = 1.0

    # Smooth union of top window-control zone and extended bottom extension-icon zone
    alpha = 0.22 * np.maximum(y_top[:, None] * x_top[None, :], y_bot[:, None] * x_bot[None, :])
    out = out * (1.0 - alpha[..., None]) + COL_SCRIM[None, None, :] * alpha[..., None]
    return np.clip(out, 0, 255)


def append_painterly_reflection(art_rgb: Image.Image) -> Image.Image:
    """Extend an 84px-tall artwork strip to 136px with a painterly midnight reflection."""
    w, h = art_rgb.size
    assert h == ART_HEIGHT, f"Expected art height {ART_HEIGHT}, got {h}"
    arr = np.asarray(art_rgb, dtype=np.float32)

    # Vertically reflect the bottom 44px of the village (preserving glowing ground-floor windows)
    src_band_h = 44
    band = arr[ART_HEIGHT - src_band_h : ART_HEIGHT][::-1].copy()
    refl_pil = Image.fromarray(band.astype(np.uint8), mode="RGB").resize(
        (w, REFLECT_HEIGHT), Image.Resampling.BICUBIC
    )
    refl_arr = np.asarray(refl_pil, dtype=np.float32)

    # Subtle painterly horizontal ripple (water/cobblestone shimmer)
    rippled = np.zeros_like(refl_arr)
    xs = np.arange(w, dtype=np.float32)
    for y in range(REFLECT_HEIGHT):
        t = y / max(1, REFLECT_HEIGHT - 1)
        amp = 0.6 + 2.4 * t
        shift = amp * np.sin(y * 0.55 + xs * 0.035) + 0.5 * amp * np.cos(y * 0.9 - xs * 0.02)
        src_x = np.clip(np.round(xs + shift).astype(np.int32), 0, w - 1)
        rippled[y] = refl_arr[y, src_x]

    blur_soft = np.asarray(
        Image.fromarray(rippled.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=1.4)),
        dtype=np.float32,
    )
    blur_deep = np.asarray(
        Image.fromarray(rippled.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=3.2)),
        dtype=np.float32,
    )

    frame_rgb = np.array(COL_FRAME, dtype=np.float32)[None, None, :]
    out_refl = np.zeros((REFLECT_HEIGHT, w, 3), dtype=np.float32)

    for y in range(REFLECT_HEIGHT):
        t = y / max(1, REFLECT_HEIGHT - 1)
        row = blur_soft[y] * (1.0 - t) + blur_deep[y] * t
        warm = np.clip((row[:, 0] - row[:, 2] - 20.0) / 90.0, 0.0, 1.0)[:, None]
        fade_cool = 0.50 * ((1.0 - t) ** 1.65)
        fade_warm = 0.70 * ((1.0 - t) ** 1.35)
        keep = fade_cool * (1.0 - warm) + fade_warm * warm
        out_refl[y] = row * keep + frame_rgb[0] * (1.0 - keep)

    # Subtle grounding shadow along village baseline (y = 84)
    out_refl[0] = out_refl[0] * 0.62 + frame_rgb[0] * 0.38
    out_refl[1] = out_refl[1] * 0.80 + frame_rgb[0] * 0.20

    full = np.vstack([arr, out_refl])
    return Image.fromarray(np.clip(full, 0, 255).astype(np.uint8), mode="RGB")


def apply_horizontal_feather(
    img_rgb: Image.Image, left_feather: int = 0, right_feather: int = 0
) -> Image.Image:
    """Convert RGB layer to RGBA with smooth cosine horizontal alpha feathering."""
    w, h = img_rgb.size
    alpha = np.full((h, w), 255.0, dtype=np.float32)
    if left_feather > 0:
        ramp = cosine_ramp(left_feather) * 255.0
        alpha[:, :left_feather] = np.minimum(alpha[:, :left_feather], ramp[None, :])
    if right_feather > 0:
        ramp = cosine_ramp(right_feather)[::-1] * 255.0
        alpha[:, w - right_feather :] = np.minimum(alpha[:, w - right_feather :], ramp[None, :])

    rgba = img_rgb.convert("RGBA")
    rgba.putalpha(Image.fromarray(np.clip(np.round(alpha), 0, 255).astype(np.uint8), mode="L"))
    return rgba


def build_header_layers() -> dict[str, Image.Image]:
    """Generate all four coordinated Starry Village Firefox header PNG layers."""
    THEME_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load & cleanly crop the non-black artwork bands from the master panoramas
    center_raw = Image.open(CENTER_SRC).convert("RGB").crop((0, 264, 1344, 503))
    wings_raw = Image.open(WINGS_SRC).convert("RGB").crop((0, 271, 1344, 487))

    # Harmonize sky/midtone color balance across both master paintings
    center_raw, wings_raw = harmonize_source_tones(center_raw, wings_raw)

    # 2. Scale cleanly to ART_HEIGHT = 84px preserving natural Van Gogh proportions (~1.06x)
    c_scaled = center_raw.resize((500, ART_HEIGHT), Image.Resampling.LANCZOS)
    c_arr = np.asarray(c_scaled, dtype=np.float32)

    w_scaled = wings_raw.resize((554, ART_HEIGHT), Image.Resampling.LANCZOS)
    w_arr = np.asarray(w_scaled, dtype=np.float32)

    # --- A. CENTERPIECE (880x136 RGBA) ---
    # Church spire dead center at x = 440px, gently tapering outer flanks into 1-story wings
    left_flank = c_arr[:, 230:500][:, ::-1]   # 270px
    right_flank = c_arr[:, 290:500]           # 210px
    mid_stitched = horizontal_crossfade(left_flank, c_arr, overlap=50)
    full_center = horizontal_crossfade(mid_stitched, right_flank, overlap=50)
    assert full_center.shape[1] == CENTER_WIDTH

    # Apply uniform 20% midnight film across the entire artwork (zero banding; warm lit windows protected)
    full_center = apply_uniform_midnight_film(full_center)

    center_art = Image.fromarray(np.clip(full_center, 0, 255).astype(np.uint8), mode="RGB")
    center_full = append_painterly_reflection(center_art)
    header_center = apply_horizontal_feather(center_full, left_feather=68, right_feather=68)
    header_center.save(THEME_IMAGES_DIR / "village-houses.png", format="PNG", optimize=True)

    # --- B. LEFT WING (390x136 RGBA) ---
    left_arr = w_arr[:, :LEFT_WIDTH].copy()
    left_arr = apply_uniform_midnight_film(left_arr)
    left_arr = apply_left_nav_scrim(left_arr)

    left_art = Image.fromarray(np.clip(left_arr, 0, 255).astype(np.uint8), mode="RGB")
    left_full = append_painterly_reflection(left_art)
    header_left = apply_horizontal_feather(left_full, left_feather=0, right_feather=80)
    header_left.save(THEME_IMAGES_DIR / "pine-forest.png", format="PNG", optimize=True)

    # --- C. RIGHT WING (490x136 RGBA, theme_frame at right top) ---
    # Shift golden crescent moon ~270px inward from the right edge (2x clearance!) so the ENTIRE
    # wide Firefox extension-icon toolbar + right window controls sit over dark starry night sky,
    # 1-story cottages, and far-right evergreen pines while the moon shines cleanly to their left!
    #
    # 1. Moon block (210px): w_arr[:, 336:546] -> moon core at x = 139..202 (center 170 -> 320px from right!)
    moon_block = w_arr[:, 336:546].copy()  # 210px

    # 2. Seamless 328px right extension (stitched with 48px overlap -> 490px total, ~272px clear right of halo):
    #    - seg1 (92px): flipped halo-out transition into deep cobalt night sky (w_arr[:, 378:470])
    seg1 = w_arr[:, 378:470][:, ::-1].copy()  # 92px
    #    - seg2 (198px): continuous unrepeated swirling midnight sky + 1-story cottages (w_arr[:, 172:370])
    seg2 = w_arr[:, 172:370].copy()  # 198px
    #    - seg3 (78px): deep cobalt sky + far-right dark evergreen pines silhouette
    far_pines = w_arr[:, 0:56][:, ::-1].copy()  # 56px
    star_mask = (
        np.clip((far_pines[:, :, 0] - far_pines[:, :, 2] - 10.0) / 60.0, 0.0, 1.0)
        * (np.arange(ART_HEIGHT, dtype=np.float32)[:, None] < 50.0)
    )
    deep_sky_col = np.array([12.0, 36.0, 82.0], dtype=np.float32)
    far_pines = far_pines * (1.0 - 0.85 * star_mask[..., None]) + deep_sky_col[None, None, :] * (
        0.85 * star_mask[..., None]
    )
    dark_sky_pad = w_arr[:, 375:417].copy()  # 42px
    seg3 = horizontal_crossfade(dark_sky_pad, far_pines, overlap=20)  # 78px

    right_tail_a = horizontal_crossfade(seg1, seg2, overlap=20)      # 270px
    right_tail = horizontal_crossfade(right_tail_a, seg3, overlap=20)  # 328px

    right_arr = horizontal_crossfade(moon_block, right_tail, overlap=48)  # 210 + 328 - 48 = 490px!
    assert right_arr.shape[1] == RIGHT_WIDTH

    # Uniform 44% midnight film with warm windows (~22%) & golden crescent moon (x=120..215, ~24%) protected
    right_arr = apply_uniform_midnight_film(right_arr, protect_moon_x=(120, 215), protect_feather=26)
    # Smoothly darken extended right extension-icon zone (W-260..W) & top-right window controls (W-150..W)
    right_arr = apply_right_controls_scrim(right_arr)

    right_art = Image.fromarray(np.clip(right_arr, 0, 255).astype(np.uint8), mode="RGB")
    right_full = append_painterly_reflection(right_art)
    # 95px smooth left cosine feather (ends cleanly before moon halo at x~112)
    header_right = apply_horizontal_feather(right_full, left_feather=95, right_feather=0)
    header_right.save(THEME_IMAGES_DIR / "crescent-moon.png", format="PNG", optimize=True)

    # --- D. SEAMLESS BACKDROP TILE (520x136 RGB, center top, repeat-x) ---
    mid_strip = w_arr[:, 48:428]  # 380px
    ext_strip = w_arr[:, 140:386]  # 246px
    long_bg = horizontal_crossfade(mid_strip, ext_strip, overlap=50)  # 576px
    bg_tile_arr = make_seamless_tile(long_bg, target_width=BG_TILE_WIDTH, blend_w=56)
    bg_tile_arr = apply_uniform_midnight_film(bg_tile_arr)

    bg_art = Image.fromarray(np.clip(bg_tile_arr, 0, 255).astype(np.uint8), mode="RGB")
    header_bg = append_painterly_reflection(bg_art)
    header_bg.save(THEME_IMAGES_DIR / "night-sky-tile.png", format="PNG", optimize=True)

    return {
        "right": header_right,
        "left": header_left,
        "center": header_center,
        "bg": header_bg,
    }


def composite_firefox_header(layers: dict[str, Image.Image], width: int) -> Image.Image:
    """Composite the 4 theme layers in exact Firefox browser-shared.css stacking order."""
    canvas = Image.new("RGBA", (width, TOTAL_HEIGHT), (*COL_FRAME, 255))

    # Layer 3 (bottom): night-sky-tile.png tiled repeat-x centered at `center top`
    bg = layers["bg"].convert("RGBA")
    bw = bg.width
    start_x = (width - bw) // 2
    while start_x > 0:
        start_x -= bw
    x = start_x
    while x < width:
        canvas.alpha_composite(bg, dest=(x, 0))
        x += bw

    # Layer 2: village-houses.png (`center top`, `no-repeat`)
    center = layers["center"]
    cx = (width - center.width) // 2
    if cx < 0:
        crop = center.crop((-cx, 0, min(center.width, -cx + width), TOTAL_HEIGHT))
        canvas.alpha_composite(crop, dest=(0, 0))
    else:
        canvas.alpha_composite(center, dest=(cx, 0))

    # Layer 1: pine-forest.png (`left top`, `no-repeat`)
    left = layers["left"]
    crop_l = left.crop((0, 0, min(left.width, width), TOTAL_HEIGHT))
    canvas.alpha_composite(crop_l, dest=(0, 0))

    # Layer 0 (topmost): crescent-moon.png (`theme_frame`, `right top`, `no-repeat`)
    right = layers["right"]
    rx = width - right.width
    if rx < 0:
        crop_r = right.crop((-rx, 0, right.width, TOTAL_HEIGHT))
        canvas.alpha_composite(crop_r, dest=(0, 0))
    else:
        canvas.alpha_composite(right, dest=(rx, 0))

    return canvas


def generate_icon() -> None:
    """Generate a crisp 96x96 RGBA Starry Village add-on icon at theme/icons/icon-96.png."""
    THEME_ICONS_DIR.mkdir(parents=True, exist_ok=True)
    size = 96
    scale = 4
    w = size * scale

    wings_raw = Image.open(WINGS_SRC).convert("RGB").crop((0, 271, 1344, 487))
    sq = wings_raw.crop((1060, 0, 1344, 216)).resize((w, w), Image.Resampling.LANCZOS)
    sq = ImageEnhance.Contrast(sq).enhance(1.10)
    sq = ImageEnhance.Color(sq).enhance(1.12)

    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    pad = 12
    mask = Image.new("L", (w, w), 0)
    ImageDraw.Draw(mask).rounded_rectangle((pad, pad, w - pad, w - pad), radius=76, fill=255)
    img.paste(sq.convert("RGBA"), (0, 0), mask)

    overlay = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    grad_y0 = int(w * 0.65)
    for y in range(grad_y0, w):
        t = (y - grad_y0) / max(1, w - grad_y0)
        a = int(round(195 * (t ** 1.4)))
        draw.line((0, y, w, y), fill=(6, 18, 42, a))

    sil_col = (7, 20, 44, 245)
    draw.polygon([(46, w - 14), (72, 240), (98, w - 14)], fill=sil_col)
    draw.polygon([(92, 294), (132, 266), (172, 294), (172, w - 14), (92, w - 14)], fill=sil_col)
    draw.polygon([(176, 286), (206, 208), (236, 286), (242, w - 14), (170, w - 14)], fill=sil_col)
    draw.polygon([(240, 300), (278, 276), (316, 300), (316, w - 14), (240, w - 14)], fill=sil_col)
    draw.polygon([(304, w - 14), (328, 248), (350, w - 14)], fill=sil_col)

    win_glow = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(win_glow)
    windows = [
        (110, 306, 126, 322),
        (138, 306, 154, 322),
        (110, 332, 126, 348),
        (138, 332, 154, 348),
        (196, 298, 216, 322),
        (196, 334, 216, 356),
        (258, 312, 274, 328),
        (282, 312, 298, 328),
    ]
    for wx0, wy0, wx1, wy1 in windows:
        gdraw.rectangle((wx0 - 6, wy0 - 6, wx1 + 6, wy1 + 6), fill=(*COL_GOLD, 110))
        draw.rectangle((wx0, wy0, wx1, wy1), fill=(*COL_GOLD_BRIGHT, 255))

    win_glow = win_glow.filter(ImageFilter.GaussianBlur(radius=8))

    comp = Image.alpha_composite(img, win_glow)
    comp = Image.alpha_composite(comp, overlay)

    border = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle(
        (pad + 5, pad + 5, w - pad - 5, w - pad - 5),
        radius=71,
        outline=(*COL_GOLD, 220),
        width=7,
    )
    comp = Image.alpha_composite(comp, border)

    comp.putalpha(Image.composite(comp.split()[3], Image.new("L", (w, w), 0), mask))
    final = comp.resize((size, size), Image.Resampling.LANCZOS)
    final.save(THEME_ICONS_DIR / "icon-96.png", format="PNG", optimize=True)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/usr/share/fonts/truetype/Roboto-Medium.ttf",
            "/usr/share/fonts/truetype/Roboto-Bold.ttf",
            "/usr/share/fonts/truetype/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/Roboto-Regular.ttf",
            "/usr/share/fonts/truetype/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def draw_firefox_chrome_header(
    layers: dict[str, Image.Image],
    width: int,
    show_bookmarks: bool = True,
    focused_urlbar: bool = False,
) -> Image.Image:
    """Render a pixel-exact Firefox Proton top chrome using the actual theme layers & RGBA colors."""
    chrome_h = 116 if show_bookmarks else 84
    header_bg = composite_firefox_header(layers, width).crop((0, 0, width, chrome_h))
    win = header_bg.copy()

    # Apply toolbar veil (`toolbar`: rgba(5, 16, 38, 0.30)) on nav bar + bookmarks bar first
    # so urlbar alpha composites over toolbar accurately just like Firefox!
    tb_overlay = Image.new("RGBA", (width, chrome_h), (0, 0, 0, 0))
    ImageDraw.Draw(tb_overlay).rectangle((0, 44, width, chrome_h), fill=COL_TOOLBAR)
    win = Image.alpha_composite(win, tb_overlay)

    overlay = Image.new("RGBA", (width, chrome_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font_tab = load_font(12, bold=False)
    font_tab_active = load_font(12, bold=True)
    font_url = load_font(13, bold=False)
    font_bm = load_font(12, bold=False)

    # 1. Tabs (y = 6..39 inside 0..44 tab bar)
    tabs = [
        {"title": "Starry Village — Firefox Theme", "active": True, "dot": COL_GOLD_BRIGHT},
        {"title": "Van Gogh Museum", "active": False, "dot": COL_SWIRL_BLUE},
        {"title": "MDN Theme API", "active": False, "dot": (165, 195, 203)},
    ]
    tab_x = 12
    tab_y = 6
    tab_w = 234
    tab_h = 33
    for idx, tab in enumerate(tabs):
        box = (tab_x, tab_y, tab_x + tab_w, tab_y + tab_h)
        if tab["active"]:
            draw.rounded_rectangle(
                box, radius=7, fill=COL_TAB_SEL, outline=(*COL_GOLD_BRIGHT, 115), width=1
            )
            draw.line(
                (tab_x + 7, tab_y + 1, tab_x + tab_w - 7, tab_y + 1),
                fill=(*COL_GOLD_BRIGHT, 245),
                width=2,
            )
            tcol = (*COL_TEXT_WARM, 255)
            tfont = font_tab_active
        else:
            if idx > 1:
                draw.line(
                    (tab_x - 3, tab_y + 8, tab_x - 3, tab_y + tab_h - 8),
                    fill=(210, 228, 244, 66),
                    width=1,
                )
            tcol = (*COL_ICONS, 255)  # tab_background_text: #ffffff
            tfont = font_tab

        dx, dy = tab_x + 14, tab_y + tab_h // 2
        draw.ellipse((dx - 4, dy - 4, dx + 4, dy + 4), fill=(*tab["dot"], 255))
        draw.text((tab_x + 26, tab_y + 9), tab["title"], font=tfont, fill=tcol)
        cx, cy = tab_x + tab_w - 14, tab_y + tab_h // 2
        xc = (255, 255, 255, 225) if tab["active"] else (238, 244, 255, 190)
        draw.line((cx - 3, cy - 3, cx + 3, cy + 3), fill=xc, width=1)
        draw.line((cx - 3, cy + 3, cx + 3, cy - 3), fill=xc, width=1)
        tab_x += tab_w + 6

    # '+' New Tab button
    px, py = tab_x + 12, tab_y + tab_h // 2
    draw.line((px - 5, py, px + 5, py), fill=(*COL_ICONS, 255), width=2)
    draw.line((px, py - 5, px, py + 5), fill=(*COL_ICONS, 255), width=2)

    # Window controls (right side of tab strip)
    ctrl_y = 22
    ctrl_x = width - 104
    draw.line((ctrl_x - 5, ctrl_y + 2, ctrl_x + 5, ctrl_y + 2), fill=(*COL_ICONS, 255), width=1)
    ctrl_x += 34
    draw.rectangle(
        (ctrl_x - 5, ctrl_y - 4, ctrl_x + 5, ctrl_y + 4), outline=(*COL_ICONS, 255), width=1
    )
    ctrl_x += 34
    draw.line((ctrl_x - 5, ctrl_y - 5, ctrl_x + 5, ctrl_y + 5), fill=(*COL_ICONS, 255), width=1)
    draw.line((ctrl_x - 5, ctrl_y + 5, ctrl_x + 5, ctrl_y - 5), fill=(*COL_ICONS, 255), width=1)

    # 2. Navigation Bar Icons (`icons`: #ffffff)
    mid_y = 64
    ic = (*COL_ICONS, 255)
    bx = 22
    draw.line((bx + 6, mid_y, bx - 5, mid_y), fill=ic, width=2)
    draw.line((bx - 1, mid_y - 5, bx - 6, mid_y), fill=ic, width=2)
    draw.line((bx - 1, mid_y + 5, bx - 6, mid_y), fill=ic, width=2)

    fx = 52
    muted_ic = (205, 220, 238, 175)
    draw.line((fx - 6, mid_y, fx + 5, mid_y), fill=muted_ic, width=2)
    draw.line((fx + 1, mid_y - 5, fx + 6, mid_y), fill=muted_ic, width=2)
    draw.line((fx + 1, mid_y + 5, fx + 6, mid_y), fill=muted_ic, width=2)

    rx = 84
    draw.rounded_rectangle(
        (rx - 13, mid_y - 13, rx + 13, mid_y + 13), radius=6, fill=(189, 215, 229, 61)
    )
    draw.arc((rx - 6, mid_y - 6, rx + 6, mid_y + 6), start=35, end=325, fill=ic, width=2)

    # Centered Frosted Midnight Glass Address Bar (`#urlbar` at y = 48..80)
    url_w = max(580, min(920, int(width * 0.50)))
    url_x0 = (width - url_w) // 2
    url_x1 = url_x0 + url_w
    url_y0, url_y1 = 48, 80

    if focused_urlbar:
        url_fill = (6, 18, 42, 224)  # rgba(6, 18, 42, 0.88)
        url_border = (*COL_GOLD_BRIGHT, 255)
    else:
        url_fill = COL_URL_BG        # rgba(6, 18, 42, 0.30)
        url_border = COL_URL_BORDER  # rgba(234, 218, 103, 0.42)

    draw.rounded_rectangle(
        (url_x0, url_y0, url_x1, url_y1), radius=7, fill=url_fill, outline=url_border, width=1
    )

    lx = url_x0 + 16
    draw.rounded_rectangle((lx - 4, mid_y - 1, lx + 4, mid_y + 5), radius=1, outline=ic, width=1)
    draw.arc((lx - 3, mid_y - 6, lx + 3, mid_y), start=180, end=360, fill=ic, width=1)
    draw.text((url_x0 + 34, url_y0 + 8), "https://", font=font_url, fill=(215, 229, 248, 225))
    draw.text(
        (url_x0 + 82, url_y0 + 8),
        "github.com/guitareren/themesforfirefox",
        font=font_url,
        fill=(255, 255, 255, 255),
    )

    # Bookmark star in golden attention accent (`icons_attention`: #f5e47a)
    sx, sy = url_x1 - 18, mid_y
    pts = []
    for i in range(10):
        ang = math.radians(i * 36.0 - 90.0)
        rad = 6.5 if i % 2 == 0 else 2.8
        pts.append((sx + math.cos(ang) * rad, sy + math.sin(ang) * rad))
    draw.polygon(pts, fill=(*COL_ATTENTION, 250))

    # Right toolbar icons (downloads, extensions, hamburger menu)
    menu_x = width - 26
    for dy in (-5, 0, 5):
        draw.line((menu_x - 7, mid_y + dy, menu_x + 7, mid_y + dy), fill=ic, width=2)
    ext_x = width - 60
    draw.rounded_rectangle((ext_x - 6, mid_y - 6, ext_x + 6, mid_y + 6), radius=2, outline=ic, width=2)
    dl_x = width - 94
    draw.line((dl_x, mid_y - 6, dl_x, mid_y + 3), fill=ic, width=2)
    draw.line((dl_x - 4, mid_y - 1, dl_x, mid_y + 4), fill=ic, width=2)
    draw.line((dl_x + 4, mid_y - 1, dl_x, mid_y + 4), fill=ic, width=2)
    draw.line((dl_x - 6, mid_y + 6, dl_x + 6, mid_y + 6), fill=ic, width=2)

    # 3. Optional Bookmarks Bar (`y = 84..116`)
    if show_bookmarks:
        bookmarks = [
            ("Starry Night Gallery", COL_GOLD_BRIGHT),
            ("Mozilla Add-ons", COL_SWIRL_BLUE),
            ("GitHub", (226, 236, 248)),
            ("MDN Web Docs", COL_GOLD),
            ("Design Tokens", (165, 195, 203)),
        ]
        bm_x = 18
        bm_y = 100
        for label, dot_col in bookmarks:
            draw.ellipse((bm_x, bm_y - 4, bm_x + 8, bm_y + 4), fill=(*dot_col, 240))
            draw.text((bm_x + 14, bm_y - 7), label, font=font_bm, fill=(*COL_TEXT, 245))
            tb = draw.textbbox((0, 0), label, font=font_bm)
            bm_x += (tb[2] - tb[0]) + 34

    draw.line((0, chrome_h - 1, width, chrome_h - 1), fill=(*COL_GOLD, 64), width=1)

    return Image.alpha_composite(win, overlay)


def generate_preview(layers: dict[str, Image.Image]) -> None:
    """Generate a high-craft 1440x560 Firefox UI preview mockup at assets/preview.png."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    canvas_w, canvas_h = 1440, 560
    pad = 24
    win_x0, win_y0 = pad, pad
    win_x1, win_y1 = canvas_w - pad, canvas_h - pad
    win_w = win_x1 - win_x0
    win_h = win_y1 - win_y0

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (4, 14, 30, 255))

    shadow = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (win_x0, win_y0 + 6, win_x1, win_y1 + 6), radius=14, fill=(0, 0, 0, 185)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=14))
    canvas = Image.alpha_composite(canvas, shadow)

    win = Image.new("RGBA", (win_w, win_h), (*COL_NTP_BG, 255))
    wdraw = ImageDraw.Draw(win)

    chrome = draw_firefox_chrome_header(layers, win_w, show_bookmarks=True, focused_urlbar=False)
    win.alpha_composite(chrome, dest=(0, 0))

    content_y0 = chrome.height  # 116px

    # Left Sidebar
    sidebar_w = 216
    wdraw.rectangle((0, content_y0, sidebar_w, win_h), fill=(*COL_SIDEBAR, 255))
    wdraw.line((sidebar_w, content_y0, sidebar_w, win_h), fill=(*COL_SIDEBAR_BORDER, 255), width=1)

    font_sb_head = load_font(12, bold=True)
    font_sb = load_font(12, bold=False)
    font_title = load_font(28, bold=True)
    font_sub = load_font(14, bold=False)
    font_card_title = load_font(13, bold=True)
    font_card_hex = load_font(12, bold=False)
    font_footer = load_font(11, bold=False)

    wdraw.text((18, content_y0 + 18), "BOOKMARKS", font=font_sb_head, fill=(*COL_SWIRL_BLUE, 215))
    sb_items = [
        ("Starry Village Theme", True),
        ("Obsidian Starlight", False),
        ("Van Gogh Masterworks", False),
        ("Firefox Theme Docs", False),
        ("Color Palette Notes", False),
    ]
    sy = content_y0 + 46
    for label, selected in sb_items:
        if selected:
            wdraw.rounded_rectangle(
                (10, sy - 6, sidebar_w - 10, sy + 22),
                radius=6,
                fill=(*COL_SIDEBAR_HI, 255),
                outline=(*COL_GOLD, 95),
                width=1,
            )
            tcol = (*COL_TEXT_WARM, 255)
            dcol = (*COL_GOLD_BRIGHT, 255)
        else:
            tcol = (*COL_TEXT, 225)
            dcol = (*COL_SWIRL_BLUE, 180)
        wdraw.ellipse((20, sy + 4, 27, sy + 11), fill=dcol)
        wdraw.text((36, sy), label, font=font_sb, fill=tcol)
        sy += 34

    # New Tab Page Area
    ntp_x0 = sidebar_w + 1
    ntp_w = win_w - ntp_x0
    cx = ntp_x0 + ntp_w // 2

    glow = Image.new("RGBA", (win_w, win_h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((cx - 320, content_y0 - 40, cx + 320, content_y0 + 260), fill=(28, 80, 145, 38))
    gdraw.ellipse((cx - 110, content_y0 + 25, cx + 110, content_y0 + 165), fill=(234, 218, 103, 18))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=42))
    win = Image.alpha_composite(win, glow)

    ey = content_y0 + 46
    moon_box = 48
    moon_layer = Image.new("RGBA", (moon_box, moon_box), (0, 0, 0, 0))
    moon_mask = Image.new("L", (moon_box, moon_box), 0)
    mdraw = ImageDraw.Draw(moon_mask)
    mdraw.ellipse((8, 8, 40, 40), fill=255)
    mdraw.ellipse((16, 4, 46, 34), fill=0)
    moon_layer.paste((*COL_GOLD_BRIGHT, 250), (0, 0, moon_box, moon_box), moon_mask)
    win.alpha_composite(moon_layer, dest=(cx - moon_box // 2, ey - moon_box // 2))
    wdraw = ImageDraw.Draw(win)

    title_text = "Starry Village"
    tb = wdraw.textbbox((0, 0), title_text, font=font_title)
    wdraw.text(
        (cx - (tb[2] - tb[0]) // 2, content_y0 + 74),
        title_text,
        font=font_title,
        fill=(*COL_TEXT_WARM, 255),
    )

    sub_text = "Van Gogh Starry Night panoramic Firefox theme • 4-layer responsive architecture"
    sb = wdraw.textbbox((0, 0), sub_text, font=font_sub)
    wdraw.text(
        (cx - (sb[2] - sb[0]) // 2, content_y0 + 114),
        sub_text,
        font=font_sub,
        fill=(*COL_TEXT_MUTED, 235),
    )

    cards = [
        ("Midnight Frame", "#071a38", COL_FRAME, COL_SIDEBAR_BORDER),
        ("Cobalt Sky Swirl", "#1c5091", COL_SKY_COBALT, (62, 111, 160)),
        ("Crescent Moon Gold", "#f2e176", COL_GOLD_BRIGHT, COL_AMBER),
        ("Warm Window Glow", "#d8a113", COL_AMBER, COL_GOLD),
    ]
    card_w = 212
    card_h = 104
    card_gap = 18
    total_cw = len(cards) * card_w + (len(cards) - 1) * card_gap
    start_cx = cx - total_cw // 2
    card_y = content_y0 + 166

    for idx, (label, hex_code, swatch_rgb, border_rgb) in enumerate(cards):
        x0 = start_cx + idx * (card_w + card_gap)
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
        wdraw.rounded_rectangle(
            (x0 + 14, y0 + 14, x1 - 14, y0 + 46),
            radius=6,
            fill=(*swatch_rgb, 255),
            outline=(255, 255, 255, 32),
            width=1,
        )
        wdraw.text((x0 + 14, y0 + 56), label, font=font_card_title, fill=(*COL_TEXT, 245))
        wdraw.text((x0 + 14, y0 + 76), hex_code, font=font_card_hex, fill=(*COL_TEXT_MUTED, 230))

    footer_text = "WebExtension Theme (MV2)  •  136px Layered Starry Panorama (1366px – 3840px)"
    fb = wdraw.textbbox((0, 0), footer_text, font=font_footer)
    wdraw.text(
        (cx - (fb[2] - fb[0]) // 2, win_h - 32),
        footer_text,
        font=font_footer,
        fill=(152, 180, 210, 210),
    )

    win_mask = Image.new("L", (win_w, win_h), 0)
    ImageDraw.Draw(win_mask).rounded_rectangle((0, 0, win_w, win_h), radius=12, fill=255)
    canvas.paste(win, (win_x0, win_y0), win_mask)

    ImageDraw.Draw(canvas).rounded_rectangle(
        (win_x0, win_y0, win_x1, win_y1), radius=12, outline=(*COL_SIDEBAR_BORDER, 255), width=1
    )

    canvas.convert("RGB").save(ASSETS_DIR / "preview.png", format="PNG", optimize=True)


def generate_diagnostics(layers: dict[str, Image.Image], diag_dir: Path) -> None:
    """Render pixel-exact Firefox chrome composites at 1366px, 1920px, and 2560px."""
    diag_dir.mkdir(parents=True, exist_ok=True)
    for w in (1366, 1920, 2560):
        raw_hdr = composite_firefox_header(layers, w).convert("RGB")
        sim_chrome = draw_firefox_chrome_header(
            layers, w, show_bookmarks=True, focused_urlbar=False
        ).convert("RGB")

        gap = 28
        sheet = Image.new("RGB", (w, raw_hdr.height + gap + sim_chrome.height + 24), (8, 12, 20))
        draw = ImageDraw.Draw(sheet)
        font = load_font(12, bold=True)

        draw.text(
            (12, 5),
            f"Simulated Firefox Proton Chrome @ {w}px (tabs 0..44 | nav 44..84 | urlbar 48..80 | bookmarks 84..116)",
            font=font,
            fill=COL_GOLD_BRIGHT,
        )
        sheet.paste(sim_chrome, (0, 24))

        y_raw_label = 24 + sim_chrome.height + 6
        draw.text(
            (12, y_raw_label),
            f"Raw Composited Theme Layers @ {w}x{TOTAL_HEIGHT}px (y=0..84 artwork, y=84..136 reflection)",
            font=font,
            fill=COL_SWIRL_BLUE,
        )
        sheet.paste(raw_hdr, (0, y_raw_label + 20))

        out_path = diag_dir / f"firefox_header_{w}px.png"
        sheet.save(out_path, format="PNG", optimize=True)
        print(f"  - Diagnostic: {out_path} ({sheet.size[0]}x{sheet.size[1]})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Starry Village Firefox theme assets.")
    parser.add_argument(
        "--diagnostics",
        type=Path,
        default=None,
        help="Optional directory to output 1366px/1920px/2560px Firefox verification renders.",
    )
    args = parser.parse_args()

    layers = build_header_layers()
    generate_icon()
    generate_preview(layers)

    print("Generated assets:")
    for fname in ("crescent-moon.png", "pine-forest.png", "village-houses.png", "night-sky-tile.png"):
        p = THEME_IMAGES_DIR / fname
        with Image.open(p) as im:
            print(f"  - {p} ({im.size[0]}x{im.size[1]} {im.mode}, {p.stat().st_size:,} bytes)")
    icon_p = THEME_ICONS_DIR / "icon-96.png"
    with Image.open(icon_p) as im:
        print(f"  - {icon_p} ({im.size[0]}x{im.size[1]} {im.mode}, {icon_p.stat().st_size:,} bytes)")
    prev_p = ASSETS_DIR / "preview.png"
    with Image.open(prev_p) as im:
        print(f"  - {prev_p} ({im.size[0]}x{im.size[1]} {im.mode}, {prev_p.stat().st_size:,} bytes)")

    if args.diagnostics is not None:
        generate_diagnostics(layers, args.diagnostics)


if __name__ == "__main__":
    main()
