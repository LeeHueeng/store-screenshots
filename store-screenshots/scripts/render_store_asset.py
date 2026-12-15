#!/usr/bin/env python3
"""Render a store-sized neutral layout; optionally composite an unmodified local bezel.
Requires Pillow. Makes no network calls and never uploads assets.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "assets/profiles.json").read_text())
PROFILES = CATALOG["profiles"]


def color(value):
    try:
        rgb = ImageColor.getrgb(value)
        if len(rgb) != 3:
            raise ValueError("Use an opaque RGB color, e.g. #16385D")
        return rgb
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def font(size, explicit=None):
    candidates = [explicit] if explicit else []
    candidates += ["/System/Library/Fonts/AppleSDGothicNeo.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    raise ValueError("No font found. Supply --font /absolute/path/font.ttf")


def fit_text(draw, text, max_width, start_size, explicit=None, max_height=None):
    size = start_size
    while size >= 16:
        chosen = font(size, explicit)
        box = draw.multiline_textbbox((0, 0), text, font=chosen, spacing=size // 5)
        if box[2] - box[0] <= max_width and (max_height is None or box[3] - box[1] <= max_height):
            return chosen
        size -= 2
    raise ValueError("Text is too long for the canvas; shorten it.")


def centered_text(draw, text, center_x, y, max_width, size, fill, explicit=None, max_height=None):
    chosen = fit_text(draw, text, max_width, size, explicit, max_height)
    box = draw.multiline_textbbox((0, 0), text, font=chosen, spacing=chosen.size // 5)
    width = box[2] - box[0]
    draw.multiline_text((round(center_x - width / 2), y - box[1]), text, font=chosen, fill=fill, spacing=chosen.size // 5, align="center")
    return box[3] - box[1]


def gradient(size, first, second):
    w, h = size
    strip = Image.new("RGB", (1, h))
    strip.putdata([tuple(round(a + (b - a) * y / max(h - 1, 1)) for a, b in zip(first, second)) for y in range(h)])
    return strip.resize((w, h))


def contain(source, box, background=(245, 247, 252)):
    result = Image.new("RGB", box, background)
    fitted = ImageOps.contain(source, box, Image.Resampling.LANCZOS)
    result.paste(fitted, ((box[0] - fitted.width) // 2, (box[1] - fitted.height) // 2))
    return result


def placeholder(size, label, explicit=None, creative=False):
    image = gradient(size, (230, 236, 248), (244, 246, 251))
    draw = ImageDraw.Draw(image)
    w, h = size
    # Visible template instructions, never fabricated app UI.
    centered_text(draw, "브랜드 아트워크 자리" if creative else "실제 앱 화면 자리", w / 2, round(h * .36), w * .86, round(min(w, h) * .075), (28, 45, 76), explicit)
    centered_text(draw, label, w / 2, round(h * .47), w * .86, round(min(w, h) * .042), (76, 91, 119), explicit)
    centered_text(draw, "TEMPLATE · 업로드용 아님", w / 2, round(h * .57), w * .86, round(min(w, h) * .037), (76, 91, 119), explicit)
    return image


def accepted_size(profile, size, landscape):
    if profile["kind"] == "screenshot":
        choices = profile["accepted_portrait"]
        return size in [tuple(reversed(s)) if landscape else tuple(s) for s in choices]
    if "accepted" in profile:
        return list(size) in profile["accepted"]
    min_w, min_h = profile["min"]
    max_w, max_h = profile["max"]
    a, b = profile["ratio"]
    return min_w <= size[0] <= max_w and min_h <= size[1] <= max_h and size[0] * b == size[1] * a


def safe_area(profile, size):
    """Apple's published art safe area [x, y, w, h], scaled when the canvas is smaller than the published one."""
    box = profile.get("safe_area")
    if not box:
        return None
    base = profile.get("max") or profile["size"]
    k = size[0] / base[0]
    return [round(v * k) for v in box]


def draw_safe_guide(canvas, box, explicit=None):
    draw = ImageDraw.Draw(canvas)
    x, y, w, h = box
    line = max(4, canvas.width // 480)
    for i in range(line):
        draw.rectangle((x - i, y - i, x + w + i, y + h + i), outline=(255, 59, 48))
    label = font(max(18, canvas.width // 90), explicit)
    draw.text((x, y - label.size * 1.5), "ART SAFE AREA · 확인용, 업로드 금지", font=label, fill=(255, 59, 48))


def validate_source(args, profile, source):
    if profile["kind"] != "screenshot":
        return
    if args.profile.startswith("iphone-duo") and args.source_device != args.profile:
        raise ValueError("Duo requires --source-device matching the inner/outer target, with a capture from that actual device or simulator.")
    native = profile.get("native_portrait", [])
    if native:
        ratios = [s[1] / s[0] if args.landscape else s[0] / s[1] for s in native]
        ratio = source.width / source.height
        if min(abs(ratio / target - 1) for target in ratios) > .005:
            raise ValueError(f"Source {source.width}×{source.height} has the wrong screen ratio for {args.profile}. Recapture the correct layout; cropping/stretching or using an iPad substitute is unsupported.")


def local_bezel(source, config_path, profile_id, landscape):
    conf_path = Path(config_path).resolve()
    conf = json.loads(conf_path.read_text())
    if not isinstance(conf, dict) or not isinstance(conf.get("image"), str):
        raise ValueError("Bezel config requires a local image path and matching profile.")
    box = conf.get("screen_box")
    if not isinstance(box, list) or len(box) != 4 or any(type(value) is not int for value in box):
        raise ValueError("Bezel screen_box must be [x, y, width, height] with integer values.")
    if box[0] < 0 or box[1] < 0 or box[2] <= 0 or box[3] <= 0:
        raise ValueError("Bezel screen_box requires nonnegative x/y and positive width/height.")
    if conf["profile"] != profile_id or bool(conf.get("landscape", False)) != landscape:
        raise ValueError("Bezel config does not match the target profile/orientation.")
    bezel_path = (conf_path.parent / conf["image"]).resolve()
    bezel = Image.open(bezel_path).convert("RGBA")
    x, y, width, height = conf["screen_box"]
    if not (0 <= x < bezel.width and 0 <= y < bezel.height and x + width <= bezel.width and y + height <= bezel.height):
        raise ValueError("Bezel screen_box lies outside the official image.")
    if abs((source.width / source.height) / (width / height) - 1) > .005:
        raise ValueError("Source ratio does not match the official screen aperture.")
    # Put content UNDER original PNG; transparent aperture retains native rounded corners/camera cutouts.
    content = Image.new("RGBA", bezel.size)
    content.paste(contain(source, (width, height)), (x, y))
    content.alpha_composite(bezel)
    return content, {"config":str(conf_path), "image":str(bezel_path), "source_url":conf.get("source_url"), "image_sha256":hashlib.sha256(bezel_path.read_bytes()).hexdigest()}


def render(args):
    profile = PROFILES[args.profile]
    if len(args.headline.splitlines()) > 2 or len(args.subhead.splitlines()) > 1:
        raise ValueError("Headline supports at most two lines; subhead supports one line. Shorten copy before rendering.")
    size = tuple(args.size or profile["size"])
    if args.landscape:
        if profile["kind"] != "screenshot":
            raise ValueError("--landscape is only for screenshot profiles; creative placements have fixed aspect ratios.")
        if not args.size:
            size = tuple(reversed(size))
    if not accepted_size(profile, size, args.landscape):
        raise ValueError(f"Unsupported output size {size} for {args.profile}.")
    output = Path(args.output).resolve()
    manifest_path = output.with_suffix(".manifest.json")
    if output.suffix.lower() != ".png":
        raise ValueError("Output must be a .png file.")
    if not args.overwrite and (output.exists() or manifest_path.exists()):
        raise ValueError("Output already exists. Choose a new name or explicitly pass --overwrite.")
    source_path = Path(args.image).resolve() if args.image else None
    if source_path and source_path == output:
        raise ValueError("Output cannot overwrite the source image.")
    if args.template:
        native = profile.get("native_portrait", [profile["size"]]) or [profile["size"]]
        display_size = tuple(reversed(native[0])) if args.landscape else tuple(native[0])
        source = placeholder(display_size, profile["label"], args.font, profile["kind"] == "creative")
    else:
        if not source_path:
            raise ValueError("Supply --image with an actual app screenshot/artwork or --template for a non-uploadable layout preview.")
        with Image.open(source_path) as input_image:
            # Preserve screenshot content and its orientation; do not invent safe areas or hardware.
            source = ImageOps.exif_transpose(input_image).convert("RGB")
        validate_source(args, profile, source)
    if args.safe_area_guide and profile["kind"] != "creative":
        raise ValueError("--safe-area-guide is only for creative profiles.")
    w, h = size
    canvas = gradient(size, args.background, args.background_end)
    draw = ImageDraw.Draw(canvas)
    frame_info = None
    if profile["kind"] == "creative":
        if args.bezel_config:
            raise ValueError("Creative assets take final composed artwork; bezel configs are for screenshots.")
        if not args.template and (args.headline or args.subhead):
            raise ValueError("Supply final composed creative artwork without --headline/--subhead; compose with scripts/compose_creative.py or Apple's templates.")
        canvas = contain(source, size, args.background)
        if args.safe_area_guide:
            draw_safe_guide(canvas, safe_area(profile, size), args.font)
        if args.template:
            draw = ImageDraw.Draw(canvas)
            centered_text(draw, args.headline or profile["label"], w / 2, round(h * .1), w * .85, round(w * .043), (28,45,76), args.font)
    else:
        title = args.headline or (profile["label"] if args.template else "")
        copy_bottom = round(h * .055)
        if title:
            copy_bottom += centered_text(draw, title, w / 2, copy_bottom, w * .86, round(min(w * .072, h * .07)), args.text_color, args.font, h * (.10 if args.subhead else .14))
        if args.subhead:
            if title:
                copy_bottom += round(h * .025)
            copy_bottom += centered_text(draw, args.subhead, w / 2, copy_bottom, w * .86, round(min(w * .034, h * .04)), args.text_color, args.font, h * .045)
        visual = source.convert("RGBA")
        if args.bezel_config:
            visual, frame_info = local_bezel(source, args.bezel_config, args.profile, args.landscape)
        # The entire screen/device remains visible. No cover crop, tilt, artificial notch/crease, shadow or reflection.
        top = copy_bottom + round(h * .045) if title or args.subhead else round(h * .055)
        region = (round(w * .86), round(h * .955) - top)
        fitted = ImageOps.contain(visual, region, Image.Resampling.LANCZOS)
        left = (w - fitted.width) // 2
        if frame_info:
            canvas.paste(fitted, (left, top), fitted)
        else:
            # A flat neutral mat is an image layout, not a simulated Apple device.
            rim = max(3, round(w * .006))
            draw.rectangle((left-rim, top-rim, left+fitted.width+rim-1, top+fitted.height+rim-1), fill=(224,230,241))
            canvas.paste(fitted.convert("RGB"), (left, top))
    if args.template:
        draw = ImageDraw.Draw(canvas)
        strip_h = round(h * .036)
        draw.rectangle((0, h-strip_h, w, h), fill=(255,232,180))
        centered_text(draw, "틀 미리보기 · 실제 앱 화면으로 교체 후 사용", w / 2, h-strip_h+round(strip_h*.12), w * .94, round(strip_h*.55), (79,52,14), args.font)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, "PNG")
    with Image.open(output) as check:
        if check.size != size or check.mode != "RGB" or "transparency" in check.info:
            raise ValueError("Rendered output validation failed.")
    manifest = {"schema_version":1, "profile":args.profile, "placement":profile["kind"], "dimensions":list(size), "mode":"RGB", "template_only":args.template or args.safe_area_guide, "safe_area":safe_area(profile, size), "safe_area_guide":args.safe_area_guide, "dimensions_validated":True, "requires_visual_review":True, "output_sha256":hashlib.sha256(output.read_bytes()).hexdigest(), "review_required":"Visually review actual app UI, slot, language and Apple Preview; dimensions alone do not prove acceptance.", "source":str(source_path) if source_path else None, "source_dimensions":list(source.size), "source_device":args.source_device, "source_sha256":hashlib.sha256(source_path.read_bytes()).hexdigest() if source_path else None, "bezel":frame_info, "screenshot_fit":"uniform contain; no crop or stretch", "spec_checked_on":CATALOG["checked_on"], "spec_source":CATALOG["screenshot_source"] if profile["kind"] == "screenshot" else CATALOG["creative_source"]}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"output":str(output), "manifest":str(manifest_path), "dimensions":list(size), "template_only":args.template or args.safe_area_guide}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list-profiles", action="store_true")
    parser.add_argument("--profile", choices=PROFILES)
    parser.add_argument("--output")
    parser.add_argument("--size", nargs=2, type=int, metavar=("WIDTH","HEIGHT"))
    parser.add_argument("--landscape", action="store_true")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--image")
    source.add_argument("--template", action="store_true")
    parser.add_argument("--source-device", help="Observed device/profile name; Duo must match target inner/outer profile")
    parser.add_argument("--headline", default="")
    parser.add_argument("--subhead", default="")
    parser.add_argument("--background", type=color, default=color("#16385D"))
    parser.add_argument("--background-end", type=color, default=color("#091B35"))
    parser.add_argument("--text-color", type=color, default=color("#FFFFFF"))
    parser.add_argument("--font")
    parser.add_argument("--bezel-config", help="External local official Apple bezel PNG mapping JSON (not bundled)")
    parser.add_argument("--safe-area-guide", action="store_true", help="Creative profiles: overlay Apple's art safe area for review. The result is not uploadable.")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.list_profiles:
        print(json.dumps(CATALOG, ensure_ascii=False, indent=2))
        return
    if not args.profile or not args.output:
        parser.error("--profile and --output are required unless --list-profiles is used")
    try:
        render(args)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
