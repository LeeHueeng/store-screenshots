<div align="center">

<img src="promo/skill-promo-v2.png" alt="store-screenshots — 앱 스크린샷만 주면 프레임·배경·문구까지 얹어 스토어 등록 이미지를 만들어주는 에이전트 스킬 (Claude Code · Codex)" width="100%" />

# store-screenshots

**원본 앱 스크린샷만 주면, 스토어 등록용 마케팅 이미지가 나옵니다.**<br>
실제 화면 캡처 · 앱에 맞춘 배경과 문구 · **App Store 헤더·검색 결과 이미지**까지 — 스토어 규격 그대로.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Agent%20Skill-D97757?logo=claude&logoColor=white)](https://claude.com/claude-code)
[![Codex](https://img.shields.io/badge/Codex-Agent%20Skill-000000?logo=openai&logoColor=white)](https://openai.com/codex)
[![Stores](https://img.shields.io/badge/App%20Store%20%26%20Google%20Play-%EA%B7%9C%EA%B2%A9%20%EC%A7%80%EC%9B%90-4285F4)](#-스토어-규격)

[English](README.md) · **한국어**

</div>

---

스토어 이미지를 손으로 만들면 픽셀 규격, 안전 영역, 기기 그림을 매번 다시 찾아야 합니다. 코딩 에이전트에게 앱 프로젝트나 원본 스크린샷 폴더를 알려주면 검증된 스토어 규격 PNG 세트가 나옵니다.

## ✨ 기능

- 📐 **현재 Apple 슬롯** — Dynamic Island 중형·대형, **iPhone Duo 내부·외부 화면**, iPad 13형을 허용 픽셀 그대로, 알파 없는 RGB로 출력
- 🖼️ **앱에 맞춘 헤더·검색 결과 이미지** — 프로젝트에서 앱 이름·아이콘·색·글꼴을 읽어 헤더(21:9)·검색 결과(3:2)·공용(16:9)을 만들고, 주인공을 Apple이 공개한 **Art Safe Area** 안에 배치
- 🎨 **앱에 맞춘 스크린샷** — 실제 화면이 주인공, 배경과 짧은 문구는 앱 디자인을 따름
- 🧭 **가짜 하드웨어 없음** — Dynamic Island·힌지·카메라를 CSS로 그리지 않음. 중립 이미지틀 또는 직접 받은 공식 베젤 파일 사용
- 🤖 **캡처** — iOS 시뮬레이터·Android 기기를 조작해 대상 기기/상태에서 실제 화면 캡처
- 🧾 **매니페스트** — PNG마다 `.manifest.json`(원본 해시, 크기, 슬롯, 규격 확인일)

규격은 **2026-12-15**에 Apple 공식 문서와 대조했습니다.

## 🖼️ 결과 예시

<div align="center">
<img src="promo/sample-output.png" alt="앱 디자인에 맞춘 배경과 한국어 문구가 들어간 App Store 스크린샷 예시" width="300" />

*이전 버전 스킬로 만든 예시*

</div>

## 🚀 설치

```bash
git clone https://github.com/LeeHueeng/store-screenshots.git

# Claude Code
cp -r store-screenshots/store-screenshots ~/.claude/skills/

# Codex
mkdir -p ~/.agents/skills
cp -r store-screenshots/store-screenshots ~/.agents/skills/
```

| 에이전트 | 모든 프로젝트 | 한 프로젝트만 |
|----------|---------------|---------------|
| Claude Code | `~/.claude/skills/` | `<프로젝트>/.claude/skills/` |
| Codex | `~/.agents/skills/` | `<저장소 루트>/.agents/skills/` |

## 💬 사용법

```
/store-screenshots ./screenshots
```

또는 그냥 말로 — *"스토어 스크린샷 만들어줘"*, *"이 앱 헤더랑 검색 결과 이미지 만들어줘"*.

### 헤더·검색 결과 이미지

```bash
# 1. 앱 읽기: 이름, 아이콘, 색, 글꼴
python3 scripts/app_brand.py /path/to/app --output work/brand.json

# 2. 헤더 + 검색 결과 + 공용을 한 번에
python3 scripts/compose_creative.py --brand work/brand.json \
  --phrase '짧은 한 구절' --output-dir out/creative
```

만들기 전에 디자인 방식을 묻습니다: **(1) 앱 디자인에 맞춘 디자인 + AI 자율 판단** — 앱의 실제 화면·일러스트·모티프로 장면을 구성(`--layer`로 안전 영역 주변에 보조 그림 배치), **(2) 글 + 아이콘 + 배경색**, **(3) 직접 작성**.

최종 PNG마다 안전 영역을 그린 `*.guide.png`가 같이 나옵니다(확인용, 업로드 금지). 키 아트가 있으면 `--art`(초점을 안전 영역 중앙으로 이동), 밝은 앱은 `--tone light`, 색을 직접 정하려면 `--accent` / `--background`를 씁니다. 이미 완성된 그림은 `render_store_asset.py --profile apple-header --image art.png`로 규격만 맞춥니다.

### 스크린샷

```bash
python3 scripts/render_store_asset.py --list-profiles
python3 scripts/render_store_asset.py --profile iphone-dynamic-medium \
  --image raw/home.png --headline '헤드라인' --output out/01.png
```

## 📏 스토어 규격

| 대상 | 크기 (px) | 비고 |
|------|-----------|------|
| iPhone Dynamic Island 중형 | 1206×2622 / 1179×2556 | iPhone 앱 필수 |
| iPhone Dynamic Island 대형 | 1320×2868 / 1290×2796 / 1260×2736 | 별도 세트를 원할 때 |
| iPhone Duo 외부 화면 | 1398×2034 | iOS 27.1 SDK 앱은 2027년 4월부터 필수 |
| iPhone Duo 내부 화면 | 2007×2853 | 위와 같음 |
| iPad 13형 | 2064×2752 / 2048×2732 | iPad 지원 시 필수 |
| 제품 페이지 헤더 | 3840×1646 (21:9), PNG | 안전 영역 1646×661, 시작점 (1097, 493) |
| 검색 결과 | 1920×1280 ~ 3840×2560 (3:2) | 최대 크기 기준 안전 영역 2168×1030, 시작점 (836, 765) |
| 헤더+검색 공용 | 5244×2950 (16:9), PNG | 안전 영역 1402×962, 시작점 (1921, 660) |
| Google Play 폰 | 1080×1920 | 작업용 기본값, 나머지는 Play Console 확인 |

출처: [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications) · [Creative assets specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications). 규격은 바뀌므로 스킬이 실행할 때 다시 확인합니다.

## ✅ 요구사항

| 필요한 것 | 비고 |
|-----------|------|
| [Claude Code](https://claude.com/claude-code) 또는 [Codex](https://openai.com/codex) | 둘 중 하나 |
| Python 3 + [Pillow](https://pypi.org/project/pillow/) | `pip install pillow` |
| Xcode 시뮬레이터 / `adb` | 새 화면을 캡처할 때만 |

## 📄 라이선스

[MIT](LICENSE)

---

<div align="center">

도움이 됐다면 ⭐ 하나가 다른 개발자에게 닿는 데 힘이 됩니다.

</div>
