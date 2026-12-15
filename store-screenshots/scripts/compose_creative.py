#!/usr/bin/env python3
"""Compose an App Store header / search results / universal creative from the app's own brand.

Key art (icon or supplied artwork, plus an optional short phrase) stays inside Apple's
published art safe area; atmosphere fills the whole canvas. Writes final PNGs, a
*.guide.png with the safe area drawn (never upload that one), and a manifest.
Requires Pillow. No network, no upload.
"""
import argparse
import colorsys
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_store_asset import CATALOG, PROFILES, accepted_size, draw_safe_guide, fit_text, safe_area  # noqa: E402

CREATIVE = [k for k, v in PROFILES.items() if v["kind"] == "creative"]
OUTPUT_NAMES = {"apple-header": "header", "apple-search": "search", "apple-universal": "universal"}


def rgb(value):
    return ImageColor.getrgb(value)[:3]


def shift(color, lightness=None, saturation=None):
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in color))
    l = l if lightness is None else lightness
    s = s if saturation is None else min(1, s * saturation)
    return tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, l, s))


def luminance(color):
    def channel(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(v) for v in color)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def atmosphere(size, base, end, glows):
    """Full-canvas background: diagonal brand gradient plus soft glows (auxiliary art area)."""
    w, h = size
    small = (max(2, w // 16), max(2, h // 16))
    sw_, sh_ = small
    ramp = Image.new("L", small)
    ramp.putdata([round(255 * (0.55 * x / (sw_ - 1) + 0.45 * y / (sh_ - 1))) for y in range(sh_) for x in range(sw_)])
    image = Image.composite(Image.new("RGB", small, end), Image.new("RGB", small, base), ramp)
    for cx, cy, radius, glow_color, strength in glows:
        mask = Image.new("L", small, 0)
        r = radius * small[0]
        ImageDraw.Draw(mask).ellipse((cx * small[0] - r, cy * small[1] - r, cx * small[0] + r, cy * small[1] + r), fill=round(255 * strength))
        mask = mask.filter(ImageFilter.GaussianBlur(r * 0.55))
        image = Image.composite(Image.new("RGB", small, glow_color), image, mask)
    return image.resize(size, Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(w / 400))


def icon_tile(path, side, raw=False):
    """App icon at `side` px. Square opaque icons get the platform-style rounded mask."""
    with Image.open(path) as im:
        icon = ImageOps.exif_transpose(im).convert("RGBA")
    icon = ImageOps.contain(icon, (side, side), Image.Resampling.LANCZOS)
    opaque = icon.getchannel("A").getextrema()[0] > 250
    if opaque and not raw:
        scale = 4
        mask = Image.new("L", (icon.width * scale, icon.height * scale), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), radius=round(mask.width * 0.2237), fill=255)
        icon.putalpha(mask.resize(icon.size, Image.Resampling.LANCZOS))
    return icon


def paste_with_shadow(canvas, layer, xy, strength=0.28):
    pad = layer.width // 4
    shadow = Image.new("L", (layer.width + pad * 2, layer.height + pad * 2), 0)
    shadow.paste(layer.getchannel("A").point(lambda v: round(v * strength)), (pad, pad + layer.height // 28))
    shadow = shadow.filter(ImageFilter.GaussianBlur(layer.width / 22))
    canvas.paste((0, 0, 0), (xy[0] - pad, xy[1] - pad), shadow)
    canvas.paste(layer, xy, layer)


def cover_with_focus(art, size, focus, target):
    """Cover the canvas with artwork so that its focal point lands on the safe-area center."""
    w, h = size
    scale = max(w / art.width, h / art.height)
    scaled = art.resize((round(art.width * scale), round(art.height * scale)), Image.Resampling.LANCZOS)
    left = round(focus[0] * scaled.width - target[0])
    top = round(focus[1] * scaled.height - target[1])
    left = min(max(left, 0), scaled.width - w)
    top = min(max(top, 0), scaled.height - h)
    landed = ((focus[0] * scaled.width - left), (focus[1] * scaled.height - top))
    return scaled.crop((left, top, left + w, top + h)), landed


def add_layers(canvas, layers, safe_box):
    """Supporting art (real UI fragments, illustrations, motifs) for the auxiliary area, drawn under the key art."""
    w, h = canvas.size
    sx, sy, sw, sh = safe_box
    notes = []
    for path, cx, cy, width, rotation, opacity in layers or []:
        cx, cy, width, rotation, opacity = float(cx), float(cy), float(width), float(rotation), float(opacity)
        if not (0 < width <= 1.5 and 0 < opacity <= 1):
            raise ValueError("--layer WIDTH is a fraction of canvas width (0-1.5) and OPACITY is 0-1.")
        with Image.open(path) as im:
            layer = ImageOps.exif_transpose(im).convert("RGBA")
        target = round(w * width)
        layer = layer.resize((target, max(1, round(layer.height * target / layer.width))), Image.Resampling.LANCZOS)
        if rotation:
            layer = layer.rotate(rotation, expand=True, resample=Image.Resampling.BICUBIC)
        if opacity < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: round(v * opacity)))
        x, y = round(cx * w - layer.width / 2), round(cy * h - layer.height / 2)
        paste_with_shadow(canvas, layer, (x, y), 0.18 * opacity)
        overlap_w = min(x + layer.width, sx + sw) - max(x, sx)
        overlap_h = min(y + layer.height, sy + sh) - max(y, sy)
        if overlap_w > sw * 0.35 and overlap_h > sh * 0.35:
            notes.append(f"Layer {Path(path).name} covers much of the art safe area; check that the key art still reads.")
    return notes


def too_small(chosen, box_height, profile_id):
    if chosen.size < box_height * 0.11:
        raise ValueError(f"{profile_id}: the phrase only fits at an unreadable size. Use a short phrase.")


def compose(profile_id, size, args, brand):
    profile = PROFILES[profile_id]
    w, h = size
    sx, sy, sw, sh = safe_area(profile, size)
    accent = rgb(args.accent or brand.get("accent") or "#2F6BFF")
    notes = []
    if args.art:
        with Image.open(args.art) as im:
            art = ImageOps.exif_transpose(im).convert("RGB")
        canvas, landed = cover_with_focus(art, size, args.art_focus, (sx + sw / 2, sy + sh / 2))
        if not (sx <= landed[0] <= sx + sw and sy <= landed[1] <= sy + sh):
            notes.append("Artwork focal point could not be brought inside the art safe area; supply wider/taller artwork or change --art-focus.")
        if args.phrase or args.art_dim:
            dim = args.art_dim if args.art_dim is not None else 0.35
            canvas = Image.blend(canvas, Image.new("RGB", size, (0, 0, 0)), dim)
        base = canvas.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
    else:
        if args.background:
            base = rgb(args.background)
            end = rgb(args.background_end) if args.background_end else shift(base, lightness=max(0.04, colorsys.rgb_to_hls(*(v / 255 for v in base))[1] * 0.6))
        elif args.tone == "light":
            base, end = shift(accent, lightness=0.95, saturation=0.7), shift(accent, lightness=0.86, saturation=0.8)
        else:
            base, end = shift(accent, lightness=0.17, saturation=0.85), shift(accent, lightness=0.07, saturation=0.7)
        dark = luminance(base) < 0.35
        glow = shift(accent, lightness=0.5 if dark else 0.78)
        second = rgb(args.accent2) if args.accent2 else shift(tuple(accent[i] for i in (2, 0, 1)), lightness=0.45 if dark else 0.8)
        cx, cy = (sx + sw / 2) / w, (sy + sh / 2) / h
        canvas = atmosphere(size, base, end, [(cx, cy, 0.30, glow, 0.55), (0.10, 0.12, 0.26, second, 0.35), (0.92, 0.90, 0.30, glow, 0.30)])
    notes += add_layers(canvas, args.layer, (sx, sy, sw, sh))
    text_color = rgb(args.text_color) if args.text_color else ((255, 255, 255) if luminance(base) < 0.4 else (17, 24, 39))
    draw = ImageDraw.Draw(canvas)
    icon_path = None if args.no_icon else (args.icon or brand.get("icon"))
    if not icon_path and not args.art:
        raise ValueError("No icon found. Pass --icon, --brand with an icon, or --art.")
    phrase = args.phrase or ""
    if len(phrase.splitlines()) > 2:
        raise ValueError("Use a short phrase of at most two lines.")
    pad_x, pad_y = round(sw * 0.04), round(sh * 0.07)
    bx, by, bw, bh = sx + pad_x, sy + pad_y, sw - pad_x * 2, sh - pad_y * 2
    side_by_side = bool(phrase) and bool(icon_path) and sw / sh >= 1.8
    placed = []
    if icon_path:
        if side_by_side:
            side = round(bh * 0.86)
        elif phrase:
            side = round(bh * 0.58)
        else:
            side = round(bh * 0.92)
        icon = icon_tile(icon_path, side, args.icon_raw)
    if side_by_side:
        gap = round(side * 0.22)
        text_w = bw - side - gap
        chosen = fit_text(draw, phrase, text_w, round(bh * 0.34), args.font, bh * 0.9)
        too_small(chosen, bh, profile_id)
        box = draw.multiline_textbbox((0, 0), phrase, font=chosen, spacing=chosen.size // 5)
        tw, th = box[2] - box[0], box[3] - box[1]
        left = bx + (bw - (side + gap + tw)) // 2
        icon_xy = (left, by + (bh - side) // 2)
        paste_with_shadow(canvas, icon, icon_xy)
        text_xy = (left + side + gap - box[0], by + (bh - th) // 2 - box[1])
        draw.multiline_text(text_xy, phrase, font=chosen, fill=text_color, spacing=chosen.size // 5)
        placed = [(icon_xy[0], icon_xy[1], side, side), (left + side + gap, by + (bh - th) // 2, tw, th)]
    else:
        text_h = 0
        if phrase:
            max_text_h = bh * (0.30 if icon_path else 0.9)
            chosen = fit_text(draw, phrase, bw, round(bh * (0.20 if icon_path else 0.36)), args.font, max_text_h)
            too_small(chosen, bh, profile_id)
            box = draw.multiline_textbbox((0, 0), phrase, font=chosen, spacing=chosen.size // 5, align="center")
            tw, text_h = box[2] - box[0], box[3] - box[1]
        gap = round(bh * 0.08) if phrase and icon_path else 0
        block = (side if icon_path else 0) + gap + text_h
        top = by + (bh - block) // 2
        if icon_path:
            icon_xy = (sx + (sw - side) // 2, top)
            paste_with_shadow(canvas, icon, icon_xy)
            placed.append((icon_xy[0], icon_xy[1], side, side))
            top += side + gap
        if phrase:
            tx = sx + (sw - tw) // 2
            draw.multiline_text((tx - box[0], top - box[1]), phrase, font=chosen, fill=text_color, spacing=chosen.size // 5, align="center")
            placed.append((tx, top, tw, text_h))
    for x, y, pw, ph in placed:
        if x < sx or y < sy or x + pw > sx + sw or y + ph > sy + sh:
            raise ValueError(f"{profile_id}: key art left the art safe area. Shorten the phrase.")
    if phrase and contrast(text_color, base) < 4.5:
        notes.append(f"Phrase contrast against the background is {contrast(text_color, base):.1f}:1; check legibility.")
    return canvas, [sx, sy, sw, sh], notes, {"accent": "#%02X%02X%02X" % accent, "icon": str(icon_path) if icon_path else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand", help="brand.json from app_brand.py (name, icon, accent)")
    parser.add_argument("--profile", choices=CREATIVE + ["all"], default="all")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--icon", help="App icon PNG (overrides brand.json)")
    parser.add_argument("--no-icon", action="store_true", help="Artwork/phrase only")
    parser.add_argument("--icon-raw", action="store_true", help="Do not round an opaque square icon")
    parser.add_argument("--art", help="Finished key art to fill the canvas instead of the generated background")
    parser.add_argument("--art-focus", nargs=2, type=float, default=[0.5, 0.5], metavar=("X", "Y"), help="Focal point of --art, 0-1; it is moved onto the safe-area center")
    parser.add_argument("--art-dim", type=float, help="Darken --art by 0-1 (default 0.35 when a phrase is set)")
    parser.add_argument("--layer", nargs=6, action="append", metavar=("PATH", "X", "Y", "WIDTH", "ROTATION", "OPACITY"), help="Supporting art under the key art: image, center x/y (0-1 of canvas), width (fraction of canvas width), rotation degrees, opacity 0-1. Repeatable, drawn in order")
    parser.add_argument("--phrase", help="Optional short phrase (max two lines). Leave out when the artwork speaks for itself")
    parser.add_argument("--accent", help="Brand color (overrides brand.json)")
    parser.add_argument("--accent2", help="Second glow color")
    parser.add_argument("--background", help="Background start color (overrides accent-derived tone)")
    parser.add_argument("--background-end")
    parser.add_argument("--tone", choices=["dark", "light"], default="dark")
    parser.add_argument("--text-color")
    parser.add_argument("--font", help="App's own font file, if it ships one")
    parser.add_argument("--search-size", nargs=2, type=int, metavar=("WIDTH", "HEIGHT"))
    parser.add_argument("--design-mode", choices=["auto", "simple", "brief"], help="Which design route the user picked; recorded in the manifest")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    try:
        brand = json.loads(Path(args.brand).expanduser().read_text()) if args.brand else {}
        out_dir = Path(args.output_dir).expanduser().resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        results = []
        for profile_id in (CREATIVE if args.profile == "all" else [args.profile]):
            profile = PROFILES[profile_id]
            size = tuple(args.search_size) if profile_id == "apple-search" and args.search_size else tuple(profile["size"])
            if not accepted_size(profile, size, False):
                raise ValueError(f"Unsupported size {size} for {profile_id}.")
            output = out_dir / f"{OUTPUT_NAMES[profile_id]}.png"
            guide = out_dir / f"{OUTPUT_NAMES[profile_id]}.guide.png"
            manifest_path = output.with_suffix(".manifest.json")
            if not args.overwrite and (output.exists() or manifest_path.exists()):
                raise ValueError(f"{output} already exists. Use a new folder or --overwrite.")
            canvas, box, notes, used = compose(profile_id, size, args, brand)
            canvas.save(output, "PNG")
            with Image.open(output) as check:
                if check.size != size or check.mode != "RGB" or "transparency" in check.info:
                    raise ValueError("Rendered output validation failed.")
            preview = canvas.copy()
            draw_safe_guide(preview, box, args.font)
            preview.save(guide, "PNG")
            manifest = {"schema_version": 1, "profile": profile_id, "placement": "creative", "dimensions": list(size), "mode": "RGB", "format": "png", "safe_area": box, "guide_preview_not_for_upload": str(guide), "app": brand.get("name"), "brand_source": str(Path(args.brand).expanduser().resolve()) if args.brand else None, "accent": used["accent"], "icon": used["icon"], "art": str(Path(args.art).resolve()) if args.art else None, "layers": [l[0] for l in args.layer or []], "design_mode": args.design_mode, "phrase": args.phrase, "notes": notes, "requires_visual_review": True, "review_required": "Open the PNG and the guide, then check App Store Connect Preview on every device and orientation.", "output_sha256": hashlib.sha256(output.read_bytes()).hexdigest(), "spec_checked_on": CATALOG["checked_on"], "spec_source": CATALOG["creative_source"]}
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
            results.append({"output": str(output), "guide": str(guide), "dimensions": list(size), "safe_area": box, "notes": notes})
        print(json.dumps(results, ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
