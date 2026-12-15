#!/usr/bin/env python3
"""Read an app project and write brand.json: name, icon, brand colors, fonts.

Looks at what the app actually ships (icon asset, accent color, theme files) so the
header / search results creative is designed from the app, not from generic defaults.
Read-only on the project. Requires Pillow. No network.
"""
import argparse
import colorsys
import json
import plistlib
import re
from pathlib import Path

from PIL import Image

SKIP = {"node_modules", ".git", "build", "Pods", "DerivedData", ".build", ".dart_tool", ".gradle", "dist", ".next", "vendor", "Carthage"}
HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6})\b")


def walk(root, depth=7):
    stack = [(root, 0)]
    while stack:
        folder, level = stack.pop()
        try:
            entries = sorted(folder.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.name in SKIP or entry.is_symlink() or (entry.is_dir() and entry.name.startswith(".")):
                continue
            if entry.is_dir():
                yield entry
                if level < depth:
                    stack.append((entry, level + 1))
            else:
                yield entry


def to_hex(rgb):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in rgb[:3])


def icon_candidates(paths):
    found = []
    for p in paths:
        if p.suffix.lower() != ".png":
            continue
        parts = "/".join(p.parts).lower()
        score = 0
        if ".appiconset/" in parts:
            score = 5
        elif p.name == "playstore-icon.png" or "ic_launcher-playstore" in p.name:
            score = 4
        elif re.search(r"mipmap-xxxhdpi/ic_launcher(_round)?\.png$", parts):
            score = 3
        elif re.search(r"(^|/)(app[-_]?icon|icon|logo)[^/]*\.png$", parts) and "/assets" in parts:
            score = 2
        if not score:
            continue
        try:
            with Image.open(p) as im:
                side = min(im.size)
                square = abs(im.width - im.height) <= 2
        except OSError:
            continue
        if square and side >= 256:
            found.append((score, side, str(p)))
    return sorted(found, reverse=True)


def icon_palette(path, count=5):
    """Dominant colors of the icon, most frequent first, plus the most vivid one."""
    with Image.open(path) as im:
        im = im.convert("RGBA").resize((96, 96))
    raw = im.tobytes()
    pixels = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 4) if raw[i + 3] > 200]
    if not pixels:
        return [], None
    flat = Image.new("RGB", (len(pixels), 1))
    flat.putdata(pixels)
    quant = flat.quantize(colors=8, method=Image.Quantize.MEDIANCUT)
    pal = quant.getpalette()
    ranked = sorted(quant.getcolors(), reverse=True)
    colors = [tuple(pal[i * 3:i * 3 + 3]) for _, i in ranked][:count]
    total = sum(n for n, _ in ranked)

    def vivid(item):
        n, i = item
        r, g, b = (v / 255 for v in pal[i * 3:i * 3 + 3])
        _, s, v = colorsys.rgb_to_hsv(r, g, b)
        return s * v * (0.35 + min(n / total, 0.4))

    n, i = max(ranked, key=vivid)
    accent = tuple(pal[i * 3:i * 3 + 3])
    r, g, b = (v / 255 for v in accent)
    if colorsys.rgb_to_hsv(r, g, b)[1] < 0.18:
        accent = None  # monochrome icon: no trustworthy accent
    return [to_hex(c) for c in colors], to_hex(accent) if accent else None


def colorset(path):
    try:
        data = json.loads((path / "Contents.json").read_text())
        comp = data["colors"][0]["color"]["components"]
    except (OSError, KeyError, IndexError, ValueError):
        return None
    out = []
    for key in ("red", "green", "blue"):
        raw = str(comp[key])
        value = int(raw, 16) if raw.lower().startswith("0x") else float(raw)
        out.append(value * 255 if value <= 1 and "." in raw else value)
    return to_hex(out)


def declared_colors(paths):
    found = {}
    for p in paths:
        name = p.name
        if p.is_dir() and name.endswith(".colorset"):
            value = colorset(p)
            if value:
                found[f"{name[:-9]} ({p.parent.name})"] = value
        elif p.is_file() and name == "colors.xml":
            for key, value in re.findall(r'<color name="([^"]+)">\s*(#[0-9a-fA-F]{6,8})', p.read_text(errors="replace")):
                found[f"{key} (colors.xml)"] = "#" + value[-6:].upper()
        elif p.is_file() and re.match(r"(tailwind\.config\.|theme\.|colors?\.|app_colors|tokens)", name) and p.suffix in {".js", ".ts", ".mjs", ".cjs", ".dart", ".json", ".css", ".swift", ".kt"}:
            if p.stat().st_size > 200_000:
                continue
            text = p.read_text(errors="replace")
            for match in re.finditer(r"([A-Za-z_][\w-]*)['\"]?\s*[:=]\s*(?:Color\(0x[fF]{2}([0-9a-fA-F]{6})\)|['\"]?(#[0-9a-fA-F]{6})\b)", text):
                found.setdefault(f"{match.group(1)} ({name})", "#" + (match.group(2) or match.group(3)[1:]).upper())
    return found


def app_name(paths, root):
    for p in paths:
        if p.is_file() and p.name == "Info.plist" and "Pods" not in p.parts:
            try:
                data = plistlib.loads(p.read_bytes())
            except Exception:
                continue
            for key in ("CFBundleDisplayName", "CFBundleName"):
                value = data.get(key)
                if isinstance(value, str) and "$(" not in value:
                    return value, str(p)
    for p in paths:
        if p.is_file() and (p.name == "project.pbxproj" or (p.name == "project.yml" and p.parent == root)):
            text = p.read_text(errors="replace")
            for key in ("CFBundleDisplayName", "PRODUCT_NAME"):
                m = re.search(key + r"\"?\s*[:=]\s*\"?([^\";\n$]+)", text)
                if m and m.group(1).strip():
                    return m.group(1).strip(), str(p)
    for p in paths:
        if p.is_file() and p.name == "strings.xml" and p.parent.name == "values":
            m = re.search(r'<string name="app_name">([^<]+)<', p.read_text(errors="replace"))
            if m:
                return m.group(1), str(p)
    for p in paths:
        if p.is_file() and p.name in {"app.json", "pubspec.yaml", "package.json"} and p.parent == root:
            m = re.search(r'"?(?:displayName|name)"?\s*:\s*"?([^",\n]+)', p.read_text(errors="replace"))
            if m:
                return m.group(1).strip(), str(p)
    return None, None


def fonts(paths):
    return sorted({str(p) for p in paths if p.is_file() and p.suffix.lower() in {".ttf", ".otf"}})[:12]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", help="App project root")
    parser.add_argument("--output", help="Where to write brand.json (default: print only)")
    args = parser.parse_args()
    root = Path(args.project).expanduser().resolve()
    if not root.is_dir():
        parser.exit(2, f"error: {root} is not a directory\n")
    paths = list(walk(root))
    icons = icon_candidates(paths)
    name, name_source = app_name(paths, root)
    declared = declared_colors(paths)
    palette, accent = icon_palette(icons[0][2]) if icons else ([], None)
    preferred = next((v for k, v in declared.items() if re.match(r"(accent|primary|brand|seed)", k, re.I)), None)
    brand = {
        "project": str(root),
        "name": name,
        "name_source": name_source,
        "icon": icons[0][2] if icons else None,
        "icon_candidates": [c[2] for c in icons[:6]],
        "accent": preferred or accent,
        "accent_source": "declared in project" if preferred else ("sampled from icon" if accent else None),
        "icon_palette": palette,
        "declared_colors": dict(list(declared.items())[:40]),
        "fonts": fonts(paths),
        "note": "Detected values are a starting point. Open the icon and real screens and correct accent/background before composing.",
    }
    text = json.dumps(brand, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        out = Path(args.output).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
