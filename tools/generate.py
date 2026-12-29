#!/usr/bin/env python3
"""Generate BokraLabs GitHub org profile README, Rockies-to-Alexandria banners, and avatars."""
from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BOKRA_SITE = Path("/home/egouda/workspace/home-server/services/bokralabs-site/site")
BOKRA_FONTS = BOKRA_SITE / "fonts"
EGOUDA_FONTS = Path("/home/egouda/deploy/egouda-site/site/fonts")
OUT_ROOT = Path("/home/egouda/workspace/bokralabs-dot-github")
ASSETS = OUT_ROOT / "assets"
PREVIEW = Path("/home/egouda/workspace/essamgouda97/preview")

BG_NIGHT = (7, 11, 34)        # #070b22
SKY_LOW_N = (29, 34, 80)      # #1d2250
BG_DAY = (156, 198, 232)      # #9cc6e8
SKY_LOW_D = (255, 220, 174)   # #ffdcae

GOLD = (255, 207, 122)        # #ffcf7a
SUN_WARM = (246, 174, 78)     # #f6ae4e
MTN_BACK = (44, 56, 102)
MTN_FRONT = (78, 96, 152)
MTN_RIDGE = (123, 139, 198)
SNOW = (224, 232, 255)
SEA_BG = (11, 24, 52)
SEA_LIGHT = (134, 224, 240)
SEA_MID = (92, 168, 214)


def rounded_border(img: Image.Image, border_color: tuple[int, int, int], radius: int = 16) -> Image.Image:
    w, h = img.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    out.paste(img.convert("RGBA"), (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle(
        [1, 1, w - 2, h - 2], radius=radius, outline=border_color + (255,), width=2
    )
    return out


def generate_favicon_svg() -> str:
    """16x16 pixel-crisp SVG: Calgary snow-capped Rockies (left) + golden sunrise (right) + Alexandrian waves (bottom)."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" shape-rendering="crispEdges">'
        '<rect width="16" height="16" fill="#070b22"/>'
        # Clean unobstructed rising sun over the Alexandrian sea (right)
        '<path fill="#ffcf7a" d="M10 5h3v1h1v1h1v3H8V7h1V6h1z"/>'
        # Calgary Rockies twin peaks (left-center)
        '<path fill="#38477d" d="M5 4h1v1h1v1h1v1h1v1h1v2H0V8h1V7h1V6h1V7h1V5h1z"/>'
        '<path fill="#7b8bc6" d="M6 5h1v1H6zm1 1h1v1H7zm1 1h1v1H8zm1 1h1v1H9zM1 7h1v1H1zM0 8h1v1H0z"/>'
        # Snow caps
        '<path fill="#eef1ff" d="M5 4h1v1H5zM4 5h2v1H4zM2 6h1v1H2z"/>'
        # Horizon line
        '<rect y="10" width="16" height="1" fill="#ffcf7a"/>'
        # Alexandrian sea + stepped cyan waves + warm sunrise reflection
        '<rect y="11" width="16" height="5" fill="#0b1834"/>'
        '<path fill="#86e0f0" d="M1 12h2v1H1zm3-1h2v1H4zm2 1h2v1H6zm7-1h2v1h-2zM2 14h3v1H2zm10 0h3v1h-3z"/>'
        '<path fill="#ffcf7a" d="M10 12h3v1h-3zm-1 1h3v1H9zm1 1h2v1h-2zm1 1h1v1h-1z"/>'
        "</svg>\n"
    )


def generate_avatars() -> None:
    """Generate 512x512 wordmark avatar (bokralabs-avatar.png) and pure pixel mark (bokralabs-avatar-mark.png)."""
    # 1. Pure 16x16 pixel mark upscaled cleanly to 512x512
    im16 = Image.new("RGB", (16, 16), BG_NIGHT)
    px = im16.load()

    def fill(rects, col):
        for x, y, w, h in rects:
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    if 0 <= xx < 16 and 0 <= yy < 16:
                        px[xx, yy] = col

    fill([(10, 5, 3, 1), (9, 6, 5, 1), (8, 7, 7, 3)], GOLD)
    fill([(5, 4, 1, 1), (4, 5, 3, 1), (3, 6, 5, 1), (2, 6, 1, 1), (1, 7, 8, 1), (0, 8, 10, 2)], (56, 71, 125))
    fill([(6, 5, 1, 1), (7, 6, 1, 1), (8, 7, 1, 1), (9, 8, 1, 1), (1, 7, 1, 1), (0, 8, 1, 1)], MTN_RIDGE)
    fill([(5, 4, 1, 1), (4, 5, 2, 1), (2, 6, 1, 1)], SNOW)
    fill([(0, 10, 16, 1)], GOLD)
    fill([(0, 11, 16, 5)], SEA_BG)
    fill([(1, 12, 2, 1), (4, 11, 2, 1), (6, 12, 2, 1), (13, 11, 2, 1), (2, 14, 3, 1), (12, 14, 3, 1)], SEA_LIGHT)
    fill([(10, 12, 3, 1), (9, 13, 3, 1), (10, 14, 2, 1), (11, 15, 1, 1)], GOLD)
    im16.resize((512, 512), Image.Resampling.NEAREST).save(ASSETS / "bokralabs-avatar-mark.png", optimize=True)

    # 2. Primary 512x512 GitHub avatar: glowing "بكرة" + Calgary Rockies (left) + Dawn Sun (right) + Alexandrian Sea (bottom)
    W = H = 512
    img = Image.new("RGBA", (W, H), BG_NIGHT + (255,))
    draw = ImageDraw.Draw(img)

    horizon_y = 352  # row 22 * 16
    for y in range(horizon_y):
        t = (y / horizon_y) ** 2.5
        c = tuple(int(BG_NIGHT[i] + (SKY_LOW_N[i] - BG_NIGHT[i]) * t) for i in range(3))
        draw.line([(0, y), (W, y)], fill=c + (255,))

    # Warm sunrise glow rising on right side over the open sea
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([160, 165, 500, 470], fill=(255, 196, 102, 76))
    halo = halo.filter(ImageFilter.GaussianBlur(radius=42))
    img = Image.alpha_composite(img, halo)
    draw = ImageDraw.Draw(img)

    U = 16

    def pgrid(gx, gy, gw, gh, col):
        draw.rectangle([gx * U, gy * U, (gx + gw) * U - 1, (gy + gh) * U - 1], fill=col)

    # Clean golden sunrise dome on the right over the sea (gx=20..29, gy=16..22)
    pgrid(22, 16, 4, 1, GOLD + (240,))
    pgrid(21, 17, 6, 1, GOLD + (250,))
    pgrid(20, 18, 8, 4, GOLD + (255,))

    # Back Rockies shadow ridge (left-center)
    for gx, gy, gw in [(0, 19, 3), (3, 18, 3), (6, 17, 2), (8, 18, 2), (14, 18, 3), (17, 19, 3)]:
        pgrid(gx, gy, gw, 22 - gy, MTN_BACK + (255,))

    # Main Calgary Rockies range (left -> center-right slope meeting the sea)
    rockies = [
        (0, 19), (1, 18), (2, 17), (3, 16), (4, 16), (5, 15), (6, 16), (7, 17),
        (8, 16), (9, 15), (10, 14), (11, 13), (12, 14), (13, 15), (14, 16),
        (15, 17), (16, 16), (17, 17), (18, 18), (19, 19), (20, 20), (21, 21),
    ]
    for gx, top_gy in rockies:
        pgrid(gx, top_gy, 1, 22 - top_gy, MTN_FRONT + (255,))
        if gx in (0, 1, 2, 3, 4, 8, 9, 10, 15):
            pgrid(gx, top_gy + 1, 1, max(0, 22 - top_gy - 1), (42, 54, 96, 255))
        if gx in (6, 12, 13, 14, 17, 18, 19, 20):
            pgrid(gx, top_gy, 1, 1, MTN_RIDGE + (255,))

    # Crisp snow caps on Calgary Rockies peaks
    for gx, gy in [(11, 13), (10, 14), (11, 14), (12, 14), (5, 15), (4, 16), (5, 16), (16, 16)]:
        pgrid(gx, gy, 1, 1, SNOW + (255,))

    # Horizon & Alexandrian Mediterranean sea
    pgrid(0, 22, 32, 1, GOLD + (255,))
    pgrid(0, 23, 32, 9, SEA_BG + (255,))

    waves = [
        (1, 25, 3, SEA_LIGHT), (4, 24, 3, SEA_LIGHT), (7, 25, 3, SEA_MID),
        (11, 24, 3, SEA_LIGHT), (14, 25, 3, SEA_MID), (28, 24, 3, SEA_LIGHT),
        (2, 28, 3, SEA_MID), (5, 27, 4, SEA_LIGHT), (10, 28, 3, SEA_MID),
        (14, 27, 4, SEA_LIGHT), (28, 27, 3, SEA_MID),
        (1, 30, 4, SEA_MID), (8, 30, 4, SEA_LIGHT), (15, 30, 3, SEA_MID), (27, 30, 4, SEA_LIGHT),
        # Sun shimmer on the Mediterranean under the sun (gx=20..27)
        (21, 24, 6, GOLD), (20, 25, 7, SUN_WARM),
        (22, 27, 5, GOLD), (21, 28, 5, SUN_WARM),
        (23, 30, 3, GOLD),
    ]
    for gx, gy, gw, col in waves:
        pgrid(gx, gy, gw, 1, col + (255,))

    # Handjet Arabic "بكرة" in upper sky with warm sunrise glow
    font_ar = ImageFont.truetype(
        str(BOKRA_FONTS / "handjet-arabic-v2.woff2"), 176, layout_engine=ImageFont.Layout.RAQM
    )
    font_ar.set_variation_by_axes([700])
    word = "بكرة"
    bbox = draw.textbbox((0, 0), word, font=font_ar, direction="rtl", language="ar")
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (W - tw) / 2 - bbox[0]
    ty = 112 - th / 2 - bbox[1]

    glow_txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow_txt).text(
        (tx, ty), word, font=font_ar, fill=(255, 190, 90, 145), direction="rtl", language="ar"
    )
    glow_txt = glow_txt.filter(ImageFilter.GaussianBlur(radius=14))
    img = Image.alpha_composite(img, glow_txt)
    draw = ImageDraw.Draw(img)
    draw.text((tx, ty), word, font=font_ar, fill=GOLD + (255,), direction="rtl", language="ar")

    for gx, gy in [(2, 2), (4, 5), (27, 2), (29, 6), (25, 4)]:
        draw.rectangle([gx * U + 5, gy * U + 5, gx * U + 10, gy * U + 10], fill=(220, 228, 255, 180))

    img.convert("RGB").save(ASSETS / "bokralabs-avatar.png", optimize=True)


def render_org_banner(mode: str, out_path: Path) -> None:
    """Render 1600x480 BokraLabs Rockies-to-Alexandria First Light banner in night or morning look."""
    W, H = 1600, 480
    is_day = mode == "day"

    sky_top = BG_DAY if is_day else BG_NIGHT
    sky_low = SKY_LOW_D if is_day else SKY_LOW_N
    ground_col = (219, 230, 200) if is_day else (10, 20, 17)
    sea_col = (158, 202, 226) if is_day else (11, 24, 52)
    border_col = (120, 152, 182) if is_day else (44, 55, 98)

    ridge_c = (70, 83, 127) if is_day else (143, 159, 217)
    rock_c = (126, 138, 176) if is_day else (44, 56, 102)
    snow_c = (242, 246, 255) if is_day else (220, 230, 255)
    pine_c = (44, 118, 70) if is_day else (61, 138, 93)
    palm_c = (42, 122, 68) if is_day else (75, 151, 101)
    trunk_c = (122, 82, 50) if is_day else (138, 103, 68)
    wave_c = (32, 114, 156) if is_day else (134, 224, 240)
    wave_mid = (72, 144, 184) if is_day else (92, 168, 214)
    shimmer_c = (196, 112, 24) if is_day else (255, 207, 122)

    accent = (138, 58, 12) if is_day else (255, 207, 122)
    ink = (27, 32, 64) if is_day else (238, 241, 255)
    soft = (63, 69, 102) if is_day else (185, 194, 230)

    img = Image.new("RGBA", (W, H), sky_top + (255,))
    draw = ImageDraw.Draw(img)

    horizon_y = 338
    for y in range(horizon_y):
        t = (y / horizon_y) ** 2.2
        c = tuple(int(sky_top[i] + (sky_low[i] - sky_top[i]) * t) for i in range(3))
        draw.line([(0, y), (W, y)], fill=c + (255,))

    # Horizon ground on left (Alberta foothills) blending into Alexandrian Mediterranean sea on right
    for y in range(horizon_y, H):
        draw.line([(0, y), (W, y)], fill=sea_col + (255,))

    # Warm sun glow at x=64% on the horizon
    sx, sy = int(W * 0.65), horizon_y - (44 if is_day else 10)
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse(
        [sx - 230, sy - 190, sx + 230, sy + 190],
        fill=(255, 200, 110, 95 if is_day else 65),
    )
    halo = halo.filter(ImageFilter.GaussianBlur(radius=48))
    img = Image.alpha_composite(img, halo)
    draw = ImageDraw.Draw(img)

    mono = ImageFont.truetype(str(BOKRA_FONTS / "plex-mono-400.woff2"), 20)
    cell_w, cell_h = 12.2, 20.0
    cols = int(W / cell_w)
    h_row = int(horizon_y / cell_h)

    def put(cx: int, cy: int, ch: str, col: tuple[int, int, int]):
        if 0 <= cx < cols and 0 <= cy < int(H / cell_h):
            draw.text((cx * cell_w + 6, cy * cell_h), ch, font=mono, fill=col + (255,))

    # Stars (night only)
    if not is_day:
        rng = random.Random(42)
        for _ in range(55):
            stx = rng.randrange(cols)
            sty = rng.randrange(2, h_row - 5)
            if stx < 58 and sty < 11:
                continue
            put(stx, sty, "+" if rng.random() > 0.8 else ".", (210, 220, 255))

    # ASCII rising sun above horizon at col ~65%
    sun_cx, sun_cy = int(cols * 0.65), h_row - (2 if is_day else 0)
    for dy in range(-5, 1):
        for dx in range(-9, 10):
            d = math.hypot(dx * 0.56, dy)
            cy = sun_cy + dy
            if cy >= h_row:
                continue
            if d < 1.8:
                put(sun_cx + dx, cy, "@", (255, 246, 214) if not is_day else (255, 250, 232))
            elif d < 3.0:
                put(sun_cx + dx, cy, "#", (255, 210, 122) if not is_day else (255, 195, 90))
            elif d < 4.1:
                put(sun_cx + dx, cy, "*", (246, 174, 78) if not is_day else (238, 148, 46))
            elif d < 5.0 and ((dx * 7 + dy * 13) % 3 == 0):
                put(sun_cx + dx, cy, ":", (236, 154, 86))

    # Dramatic snow-capped Calgary Rockies (cols 0..57% of width)
    def ridge_h(x: int) -> float:
        f = x / cols
        if f > 0.57:
            return 0.0
        # Keep lower under left headline, soar high to the right of the tagline!
        env = math.sin(math.pi * min(1.0, f / 0.57)) ** 0.55
        boost = 0.38 if f < 0.37 else (0.38 + 0.62 * min(1.0, (f - 0.37) / 0.09))
        peaks = (
            0.55 * (0.65 + 0.35 * math.sin(x * 0.14 + 0.2))
            + 0.30 * abs(math.sin(x * 0.34))
            + 0.15 * abs(math.sin(x * 0.9))
        )
        return env * boost * 11.8 * peaks

    rng_m = random.Random(11)
    for cx in range(cols):
        mh = ridge_h(cx)
        if mh < 0.9:
            continue
        top = round(h_row - mh)
        slope = ridge_h(cx + 1) - ridge_h(cx - 1)
        for cy in range(top, h_row):
            if cy == top:
                ch = "/" if slope > 0.45 else ("\\" if slope < -0.45 else "^")
                put(cx, cy, ch, snow_c if mh > 5.8 else ridge_c)
            elif cy < top + 2 and mh > 5.0:
                put(cx, cy, "*" if (cx + cy) % 2 == 0 else "^", snow_c)
            else:
                put(cx, cy, "." if rng_m.random() > 0.45 else ":", rock_c)

    # Alberta pines along the Rockies foothills
    pine_art = ["  ^  ", " /^\\ ", "/ ^ \\", "  |  "]
    for px in range(2, int(cols * 0.48), 7):
        if (px * 17) % 5 < 3:
            for j, row_s in enumerate(pine_art):
                for k, ch in enumerate(row_s):
                    if ch != " ":
                        put(px + k, h_row - len(pine_art) + j, ch, trunk_c if ch == "|" else pine_c)

    # Alexandrian palms on the eastern coast (cols 74%..88%)
    palm_art = [" _\\|/_ ", " /\\|/\\ ", "   |   ", "   )   ", "   (   ", "   |   "]
    for frac, lift in [(0.74, 0), (0.79, 2), (0.84, 1), (0.89, 0)]:
        px = int(cols * frac)
        for j, row_s in enumerate(palm_art):
            for k, ch in enumerate(row_s):
                if ch != " ":
                    put(px + k, h_row - len(palm_art) - lift + j, ch, palm_c if j < 2 else trunk_c)

    # Horizon bar & Alexandrian Mediterranean ASCII waves + sunrise shimmer
    for cx in range(cols):
        put(cx, h_row, "_", shimmer_c if abs(cx - sun_cx) < 16 else wave_mid)
    for row_off, pattern in enumerate(["~  ≈  ~   ~  ≈  ", "  ~  ~  ≈   ~  ~", "~   ~  ≈  ~   ~ ", "  ≈  ~   ~  ~  ≈", "~  ~   ≈   ~  ~ "], start=1):
        cy = h_row + row_off
        for cx in range(cols):
            ch = pattern[(cx + row_off * 3) % len(pattern)]
            if ch == " ":
                continue
            near_sun = abs(cx - sun_cx) < max(3, 14 - row_off * 2)
            col = shimmer_c if near_sun else (wave_c if ch == "≈" or (cx + row_off) % 3 == 0 else wave_mid)
            put(cx, cy, "~" if ch == "≈" else ch, col)

    # Typography in upper-left sky: Handjet "بكرة" + "BokraLabs" + tagline
    f_ar = ImageFont.truetype(
        str(BOKRA_FONTS / "handjet-arabic-v2.woff2"), 126, layout_engine=ImageFont.Layout.RAQM
    )
    f_ar.set_variation_by_axes([700])
    f_en = ImageFont.truetype(str(BOKRA_FONTS / "handjet-latin.woff2"), 62)
    f_en.set_variation_by_axes([700])
    f_sub = ImageFont.truetype(str(BOKRA_FONTS / "plex-mono-400.woff2"), 22)
    f_tag = ImageFont.truetype(str(BOKRA_FONTS / "plex-mono-400.woff2"), 19)

    if not is_day:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((56, 22), "بكرة", font=f_ar, fill=(255, 190, 90, 120), direction="rtl", language="ar")
        g = g.filter(ImageFilter.GaussianBlur(radius=14))
        img = Image.alpha_composite(img, g)
        draw = ImageDraw.Draw(img)

    draw.text((56, 18), "بكرة", font=f_ar, fill=accent + (255,), direction="rtl", language="ar")
    draw.text((270, 58), "BokraLabs", font=f_en, fill=ink + (255,))
    draw.text((58, 150), "Foundry86 & tomorrow's Arabic tech.", font=f_sub, fill=ink + (255,))
    draw.text((58, 182), "From the Alexandrian sea to the Canadian Rockies.", font=f_tag, fill=soft + (255,))

    final = rounded_border(img, border_col, radius=16)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final.save(out_path, optimize=True)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    generate_avatars()
    render_org_banner("day", ASSETS / "hero-day.png")
    render_org_banner("night", ASSETS / "hero-night.png")

    # Save the new favicon preview SVG next to bokralabs assets
    (ASSETS / "favicon.svg").write_text(generate_favicon_svg(), encoding="utf-8")

    # Contact sheet for avatars
    sheet = Image.new("RGB", (700, 340), (240, 243, 246))
    for i, p in enumerate([ASSETS / "bokralabs-avatar.png", ASSETS / "bokralabs-avatar-mark.png"]):
        im = Image.open(p)
        x_off = 24 + i * 340
        sheet.paste(im.resize((220, 220), Image.Resampling.LANCZOS), (x_off, 20))
        sheet.paste(im.resize((64, 64), Image.Resampling.LANCZOS), (x_off, 256))
        sheet.paste(im.resize((32, 32), Image.Resampling.LANCZOS), (x_off + 84, 272))
        sheet.paste(im.resize((16, 16), Image.Resampling.NEAREST), (x_off + 136, 280))
    sheet.save(PREVIEW / "bokralabs-rockies-sea-v2.png")
    print("Generated BokraLabs Rockies+Sea avatars, favicon.svg, and day/night org banners.")


if __name__ == "__main__":
    main()
