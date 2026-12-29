#!/usr/bin/env python3
"""Generate bokralabs GitHub organization profile README and day/night banners in the egouda.xyz visual family."""
from __future__ import annotations

import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC_SITE = Path("/home/egouda/deploy/egouda-site")
OUT_ROOT = Path("/home/egouda/workspace/bokralabs-dot-github")
GEN_MOD_PATH = Path("/home/egouda/workspace/essamgouda97/tools/generate.py")

spec = importlib.util.spec_from_file_location("egouda_gen", GEN_MOD_PATH)
assert spec and spec.loader
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

scenes = gen.load_module(SRC_SITE / "tools/scenes.py", "egouda_scenes")
fonts_dir = SRC_SITE / "site/fonts"


def render_org_hero(mode: str, scene_markup: str, out_path: Path) -> None:
    w, h = 1600, 460
    pal = gen.DAY_PALETTE if mode == "day" else gen.NIGHT_PALETTE
    img = Image.new("RGBA", (w, h), pal["bg"] + (255,))
    draw = ImageDraw.Draw(img)

    cell_w, cell_h = 15.6, 17.5
    x0 = (w - cell_w * 100) / 2
    y0 = h - cell_h * 26 - 4

    mono = ImageFont.truetype(str(fonts_dir / "departure-mono.woff2"), 22)
    doto = ImageFont.truetype(str(fonts_dir / "doto.woff2"), 88)
    doto.set_variation_by_axes([900])
    small = ImageFont.truetype(str(fonts_dir / "departure-mono.woff2"), 24)
    sub_font = ImageFont.truetype(str(fonts_dir / "plex-mono-400.woff2"), 24)

    align_right = mode == "night"
    tx = (w - 68) if align_right else 64
    tag = "bokralabs.com / open source"
    title = "Bokra Labs"
    subtitle = "AI-native software, home-cloud infrastructure & engineering tools"

    if align_right:
        b1 = draw.textbbox((tx, 34), tag, font=small, anchor="ra")
        b2 = draw.textbbox((tx, 68), title, font=doto, anchor="ra")
        b3 = draw.textbbox((tx, 168), subtitle, font=sub_font, anchor="ra")
    else:
        b1 = draw.textbbox((tx, 34), tag, font=small)
        b2 = draw.textbbox((tx, 68), title, font=doto)
        b3 = draw.textbbox((tx, 168), subtitle, font=sub_font)

    cx0 = min(b1[0], b2[0], b3[0]) - 28
    cy0 = min(b1[1], b2[1], b3[1]) - 18
    cx1 = max(b1[2], b2[2], b3[2]) + 28
    cy1 = max(b1[3], b2[3], b3[3]) + 22

    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)

    for col, row, ch, cls in gen.parse_spans(scene_markup):
        px = x0 + col * cell_w
        py = y0 + row * cell_h
        if cx0 <= px <= cx1 and cy0 <= py <= cy1:
            continue
        color = pal.get(cls, pal[""])
        if mode == "night" and cls in ("l", "y"):
            glow_draw.text((px, py), ch, font=mono, fill=color + (210,))
        draw.text((px, py), ch, font=mono, fill=color + (255,))

    if mode == "night":
        glow = glow.filter(ImageFilter.GaussianBlur(radius=6))
        img = Image.alpha_composite(img, glow)
        draw = ImageDraw.Draw(img)
        for col, row, ch, cls in gen.parse_spans(scene_markup):
            if cls in ("l", "y"):
                px = x0 + col * cell_w
                py = y0 + row * cell_h
                if cx0 <= px <= cx1 and cy0 <= py <= cy1:
                    continue
                draw.text((px, py), ch, font=mono, fill=pal[cls] + (255,))

    anchor = "ra" if align_right else "la"
    draw.text((tx, 34), tag, font=small, fill=pal["soft"] + (255,), anchor=anchor)
    draw.text((tx, 68), title, font=doto, fill=pal["title"] + (255,), anchor=anchor)
    draw.text((tx, 168), subtitle, font=sub_font, fill=pal["mark"] + (255,), anchor=anchor)

    final = gen.rounded_border(img, pal["border"], radius=16)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final.save(out_path, optimize=True)


def main() -> None:
    day_s, night_s, meadow_s = scenes.day(), scenes.night(), scenes.meadow()
    assets = OUT_ROOT / "assets"
    render_org_hero("day", day_s, assets / "hero-day.png")
    render_org_hero("night", night_s, assets / "hero-night.png")
    gen.render_meadow("day", meadow_s, fonts_dir, assets / "meadow-day.png")
    gen.render_meadow("night", meadow_s, fonts_dir, assets / "meadow-night.png")

    # Copy shared icons used by bokralabs repos
    src_icons = Path("/home/egouda/workspace/essamgouda97/assets/icons")
    dst_icons = assets / "icons"
    dst_icons.mkdir(parents=True, exist_ok=True)
    for slug in ("mizan", "estimation-arena", "the-machine"):
        for suffix in ("day", "night"):
            (dst_icons / f"{slug}-{suffix}.png").write_bytes(
                (src_icons / f"{slug}-{suffix}.png").read_bytes()
            )

    readme = """<a href="https://bokralabs.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="../assets/hero-night.png"><source media="(prefers-color-scheme: light)" srcset="../assets/hero-day.png"><img alt="Bokra Labs — AI-native software, home-cloud infrastructure and engineering tools" src="../assets/hero-day.png"></picture></a>

<p align="center">
  <a href="https://bokralabs.com/">[bokralabs.com]</a> &nbsp;·&nbsp;
  <a href="https://egouda.xyz/">[egouda.xyz]</a> &nbsp;·&nbsp;
  <a href="https://github.com/essamgouda97">[@essamgouda97]</a> &nbsp;·&nbsp;
  <a href="mailto:egouda@bokralabs.com">[egouda@bokralabs.com]</a>
</p>

## Open source

<table>
  <tr>
    <td width="96" align="center" valign="middle"><picture><source media="(prefers-color-scheme: dark)" srcset="../assets/icons/mizan-night.png"><source media="(prefers-color-scheme: light)" srcset="../assets/icons/mizan-day.png"><img alt="Mizan icon" src="../assets/icons/mizan-day.png" width="76"></picture></td>
    <td><strong>Mizan (ميزان)</strong> &nbsp; <a href="https://mizanmasr.com/">[open mizanmasr.com]</a> · <a href="https://github.com/bokralabs/mizan">[repo]</a><br>Egypt's government and economy, made visible. Open-source civic transparency platform powered by official data and AI agents that cite every number.<br><sub>TypeScript, agents, open data, Lean</sub></td>
  </tr>
  <tr>
    <td width="96" align="center" valign="middle"><picture><source media="(prefers-color-scheme: dark)" srcset="../assets/icons/estimation-arena-night.png"><source media="(prefers-color-scheme: light)" srcset="../assets/icons/estimation-arena-day.png"><img alt="Estimation Arena icon" src="../assets/icons/estimation-arena-day.png" width="76"></picture></td>
    <td><strong>Estimation Arena</strong> &nbsp; <a href="https://bokralabs.github.io/estimation-arena/">[watch the ladder]</a> · <a href="https://github.com/bokralabs/estimation-arena">[repo]</a><br>Competition harness and nightly leaderboard for Estimation bots trained with self-play and search.<br><sub>self-play, search, PyTorch</sub></td>
  </tr>
  <tr>
    <td width="96" align="center" valign="middle"><picture><source media="(prefers-color-scheme: dark)" srcset="../assets/icons/the-machine-night.png"><source media="(prefers-color-scheme: light)" srcset="../assets/icons/the-machine-day.png"><img alt="Arch Actions icon" src="../assets/icons/the-machine-day.png" width="76"></picture></td>
    <td><strong>Arch Actions</strong> &nbsp; <a href="https://github.com/bokralabs/arch-actions">[repo]</a><br>Deterministic C4 architecture &amp; AST code projection extractor for Arch Atlas.<br><sub>Python, AST, C4 architecture</sub></td>
  </tr>
</table>

<p align="center"><code>. . ~ * ~ . .</code></p>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="../assets/meadow-night.png"><source media="(prefers-color-scheme: light)" srcset="../assets/meadow-day.png"><img alt="ASCII meadow" src="../assets/meadow-day.png"></picture></p>
"""
    profile_md = OUT_ROOT / "profile/README.md"
    profile_md.parent.mkdir(parents=True, exist_ok=True)
    profile_md.write_text(readme, encoding="utf-8")
    print("Generated bokralabs/.github profile README and banners.")


if __name__ == "__main__":
    main()
