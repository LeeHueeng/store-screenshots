<div align="center">

<img src="promo/skill-promo-v2-en.png" alt="store-screenshots — AI agent skill that turns raw app screenshots into store-ready App Store and Google Play marketing images with app-matched backgrounds, marketing copy, and header / search results creatives" width="100%" />

# store-screenshots

**Raw app screenshots in → store-ready marketing images out.**<br>
An AI agent skill for **Claude Code** & **OpenAI Codex** that captures real screens, adds app-matched backgrounds and short copy, and designs **App Store header & search results creatives** from your app's own icon and colors — at exact store sizes.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Agent%20Skill-D97757?logo=claude&logoColor=white)](https://claude.com/claude-code)
[![Codex](https://img.shields.io/badge/Codex-Agent%20Skill-000000?logo=openai&logoColor=white)](https://openai.com/codex)
[![Stores](https://img.shields.io/badge/App%20Store%20%26%20Google%20Play-exact%20sizes-4285F4)](#-store-specs-it-targets)

**English** · [한국어](README.ko.md)

</div>

---

Making App Store and Google Play assets by hand — hunting for pixel sizes, safe areas and device mockups — gets old fast. Point your coding agent at an app project or a folder of raw screenshots and get a verified set of store-ready PNGs.

## ✨ What it does

- 📐 **Current Apple slots** — iPhone with Dynamic Island (medium / large), **iPhone Duo inner & outer display**, iPad 13″, each at the accepted pixel sizes, RGB with no alpha
- 🖼️ **Header & search results creatives, designed for your app** — reads the app's name, icon, colors and fonts from the project, then composes the header (21:9), search results (3:2) and universal (16:9) images with the key art inside Apple's published **art safe area**
- 🎨 **App-matched screenshots** — real screens stay the hero; background and short copy follow the app's own design
- 🧭 **Honest frames** — no fake Dynamic Island, hinge or camera drawn in CSS. Screens sit on a neutral mat, or inside an official bezel file you supply
- 🤖 **Capture** — drives the iOS Simulator or an Android device to take real screenshots on the target device/state
- 🧾 **Manifests** — every PNG gets a `.manifest.json` (source hash, size, slot, spec date)

Specs were last checked against Apple's documentation on **2026-12-15**.

## 🖼️ Example output

<div align="center">
<img src="promo/sample-output.png" alt="Example App Store marketing screenshot with an app-matched background and Korean marketing copy" width="300" />

*Sample from an earlier version of the skill*

</div>

## 🚀 Install

```bash
git clone https://github.com/LeeHueeng/store-screenshots.git

# Claude Code
cp -r store-screenshots/store-screenshots ~/.claude/skills/

# Codex
mkdir -p ~/.agents/skills
cp -r store-screenshots/store-screenshots ~/.agents/skills/
```

| Agent | All projects | One project only |
|-------|--------------|------------------|
| Claude Code | `~/.claude/skills/` | `<project>/.claude/skills/` |
| Codex | `~/.agents/skills/` | `<repo root>/.agents/skills/` |

## 💬 Usage

```
/store-screenshots ./screenshots
```

Or ask in plain language — *"make my App Store screenshots"*, *"design the header and search results images for this app"*.

### Header & search results creatives

```bash
# 1. Read the app: name, icon, brand colors, fonts
python3 scripts/app_brand.py /path/to/app --output work/brand.json

# 2. Compose header + search results + universal in one go
python3 scripts/compose_creative.py --brand work/brand.json \
  --phrase 'A short phrase' --output-dir out/creative
```

Before designing, the skill asks how you want it made: **(1) app-matched design, agent decides** — a scene built from your app's real screens, illustrations and motifs (`--layer` places supporting art around the safe area), **(2) text + icon + background color**, or **(3) your own brief**.

Each final PNG comes with a `*.guide.png` that draws the art safe area for review — never upload that one. Supply your own key art with `--art` (its focal point is moved onto the safe-area center), switch to `--tone light`, or override colors with `--accent` / `--background`. Already have finished artwork? `render_store_asset.py --profile apple-header --image art.png` only fits it to spec.

### Screenshots

```bash
python3 scripts/render_store_asset.py --list-profiles
python3 scripts/render_store_asset.py --profile iphone-dynamic-medium \
  --image raw/home.png --headline 'Headline' --output out/01.png
```

## 📏 Specs it targets

| Target | Size (px) | Notes |
|--------|-----------|-------|
| iPhone, Dynamic Island (medium) | 1206×2622 / 1179×2556 | required for iPhone apps |
| iPhone, Dynamic Island (large) | 1320×2868 / 1290×2796 / 1260×2736 | optional tailored set |
| iPhone Duo, outer display | 1398×2034 | required from April 2027 for iOS 27.1 SDK apps |
| iPhone Duo, inner display | 2007×2853 | same |
| iPad 13″ | 2064×2752 / 2048×2732 | required if the app runs on iPad |
| Product page header | 3840×1646 (21:9), PNG | art safe area 1646×661 at (1097, 493) |
| Search results | 1920×1280 – 3840×2560 (3:2) | art safe area 2168×1030 at (836, 765) at max size |
| Universal header + search | 5244×2950 (16:9), PNG | art safe area 1402×962 at (1921, 660) |
| Google Play phone | 1080×1920 | working preset; check the Play Console for the rest |

Sources: [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications) · [Creative assets specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications). Specs change — the skill re-checks them when it runs.

## ✅ Requirements

| You need | Notes |
|----------|-------|
| [Claude Code](https://claude.com/claude-code) or [Codex](https://openai.com/codex) | either one |
| Python 3 with [Pillow](https://pypi.org/project/pillow/) | `pip install pillow` |
| Xcode Simulator / `adb` | only for capturing new screens |

## 🧩 Why this instead of a web tool?

- **It reads your actual app.** Icon, colors and fonts come from the project; copy is written from what's on each screen.
- **Nothing leaves your machine.** No uploads, no accounts, no watermarks.
- **It doesn't fake hardware.** A pixel-perfect PNG is not proof that the app runs on that device, so each slot is captured on the real target.

## 📄 License

[MIT](LICENSE)

---

<div align="center">

If this saved you a design session, a ⭐ helps other developers find it.

</div>
