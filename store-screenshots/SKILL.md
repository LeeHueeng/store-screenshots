---
name: store-screenshots
description: 앱스토어·플레이스토어용 앱 화면을 캡처하고 스토어 규격 이미지·마케팅 스크린샷을 생성한다. iPhone Dynamic Island 중형, iPhone Duo 내부·외부 화면, iPad 및 Android에 대응하며 Apple 헤더·검색 결과 크리에이티브는 앱의 아이콘·색·화면을 읽어 그 앱에 맞게 디자인한다. "스토어 스크린샷 만들어줘", "아이폰 듀오 스크린샷", "앱스토어 이미지", "헤더 이미지 만들어줘", "검색 결과 이미지" 요청에 사용.
argument-hint: [원본 스크린샷 폴더 경로]
---

# 스토어 스크린샷 생성기

실제 앱 화면을 캡처·확인하고, 앱 경험이 잘 드러나도록 배경·짧은 설명과 함께 스토어 규격 PNG를 만든다. **기기별 UI, 업로드 캔버스, 브랜드 크리에이티브를 구분한다.**

## 먼저 읽을 자료

- Apple 자산, **Dynamic Island 중형 / iPhone Duo**, 헤더·검색 결과: [references/apple-assets.md](references/apple-assets.md). 공식 규격·출처·베젤 사용 조건을 여기에 둔다.
- 실제 화면 조작과 새 캡처: [references/capture.md](references/capture.md).
- Galaxy / Fold / Flip / 태블릿용 기존 HTML 이미지틀과 렌더 확장: [references/android-layouts.md](references/android-layouts.md).
- 코드에서 쓰는 확인된 프로파일: [assets/profiles.json](assets/profiles.json). 최종 확인 **2026-12-15**. 변동 가능한 Apple 요구사항은 작업 시 공식 문서·실제 슬롯과 재대조한다.

## 핵심 원칙

- 스크린샷은 **실제 앱의 사용 경험이 주인공**이다. 원본을 직접 열어 문구가 화면의 실제 기능과 일치하는지 확인한다. AI가 만든 가짜 UI, 상장·CTA만 있는 장, 검증 안 된 다운로드 수·수상 문구를 쓰지 않는다.
- 원본과 대상 화면 비율이 다르면 **대상 기기/상태에서 재캡처**한다. 일반 iPhone을 Duo로, iPad를 Duo 내부 화면으로 대신하지 않는다. 원본을 강제 늘리거나 `object-fit: cover`로 잘라 폼팩터를 맞추지 않는다. 다른 비율의 앱 화면은 균일 contain으로 보존하되 실제 지원 여부를 가장하지 않는다.
- Apple 공식 기기 그림을 쓰면 적법하게 받은 외부 로컬 베젤을 원형 그대로 사용한다. 가짜 Dynamic Island·접힘선·카메라·버튼을 CSS로 그리지 않는다. 공식 베젤에 크롭·기울임·추가 그림자·반사를 넣지 않는다. 기본 렌더러는 하드웨어가 아닌 **중립 이미지틀**을 사용한다.
- 최종 PNG는 요구 픽셀, **RGB/알파 없음**, 텍스트 잘림과 전체 앱 화면 가시성을 확인한다. 픽셀 통과가 심사 통과나 Duo 실제 지원의 증거는 아니다.
- 스킬 업데이트·틀 검증용 `--template` 출력에는 업로드 불가 표시가 들어간다. 실제 앱 화면과 혼동하지 않게 전달한다. 앱에 대한 새 업로드·메타데이터 변경은 이 스킬 실행만으로 승인된 것이 아니다.

## 작업 흐름

1. **범위와 원본 확인**: 대화·프로젝트에서 앱, 스토어, 로케일, 기기, 기존 원본·출력을 찾는다. 받은 폴더는 `rg --files`로 PNG/JPG를 찾고 원본을 이미지 도구로 연다. 이미 정해진 내용은 다시 묻지 않는다. 새 캡처가 필요하면 capture 문서를 따른다.
2. **제작 범위 결정**: 사용자가 명시한 슬롯을 포함한다. 기본 iPhone 요구 슬롯은 현재 **Dynamic Island 중형**이다. Duo 요청이면 내부/외부를 모두 구분하고 앱이 제공하는 방향별로 제작한다. 6.9형과 6.5형을 항상 두 세트 만들라는 규칙은 없다. iPad 지원 앱은 iPad 13 요구도 확인한다.
3. **문구·디자인 시안**: 앱 디자인에서 색과 톤을 뽑고, 기능/혜택 하나씩 짧게 설명한다. 한국어 헤드라인 6~14자·서브카피 0~1줄을 권장하되 실제 읽힘을 우선한다. 첫 장에 핵심 경험을 둔다. 보통 4~6장, Apple 최대10장, Play는 해당 폼팩터의 현재 규격 확인. 새 마케팅 세트 디자인이 정해지지 않았으면 문구 표와 시안 1장을 먼저 보여준다. 기존 승인 스타일, 사용자의 전체 제작 지시, 이번과 같은 틀/스킬 업데이트 검증은 별도 승인 게이트를 반복하지 않는다.
4. **전체 출력**: 승인된 스타일·문구를 대상 프로파일마다 적용한다. 작업물은 scratch, 최종물은 프로젝트/사용자 지정 출력에 둔다. 기존 폴더를 통째로 지우지 않고 새 출력 폴더 또는 생성 파일 목록으로 관리한다.
5. **검증·전달**: 각 PNG 픽셀·RGB 모드를 전수 확인하고 최소 기기/방향별 첫 장과 텍스트가 가장 긴 장을 연다. 원본 화질·왜곡·크롭·문구·로케일·슬롯을 대조한다. 헤더·검색 결과는 `.guide.png`로 안전 영역을 확인하고 ASC Preview도 확인한다. 출력 폴더, 업로드 슬롯, 실제 캡처/틀 여부, 확인하지 못한 부분을 보고한다. 업로드 작업이 요청되면 `store-publish`로 연결한다.

## 재사용 렌더러

`python3`와 Pillow가 필요하다. 기본 `python3`에 Pillow가 없으면 Pillow가 설치된 인터프리터를 찾아 그것으로 실행한다. 아래 `scripts/`, `assets/`, `references/` 경로는 이 `SKILL.md`가 있는 폴더를 기준으로 해석한다. 네트워크나 외부 업로드 없이 PNG와 `.manifest.json`을 만든다. 지원 프로파일:

```bash
python3 scripts/render_store_asset.py --list-profiles
```

틀 생성 — **실제 앱 화면이 없는 검증용 미리보기**:

```bash
python3 scripts/render_store_asset.py --profile iphone-dynamic-medium --template \
  --headline '앱 화면을 담는 틀' --output /absolute/output/medium-template.png
python3 scripts/render_store_asset.py --profile iphone-duo-inner --template \
  --output /absolute/output/duo-inner-template.png
python3 scripts/render_store_asset.py --profile iphone-duo-outer --landscape --template \
  --output /absolute/output/duo-outer-landscape-template.png
```

실제 Duo 화면 합성 — `--source-device`는 실제 캡처 상태와 일치해야 한다:

```bash
python3 scripts/render_store_asset.py --profile iphone-duo-inner \
  --image /absolute/raw/duo-inner-portrait.png --source-device iphone-duo-inner \
  --headline '한눈에 보는 내 기록' --subhead '화면에 실제 표시되는 기능' \
  --output /absolute/output/appstore-duo-inner/01.png
```

- `--landscape`로 가로 스크린샷을 만든다. 허용 대체 크기는 `--size 1179 2556`처럼 지정한다. 프로파일에 없는 크기는 실패한다.
- Duo는 내부/외부 source-device 명시와 원본 화면비 검증이 있다. capture manifest와 직접 검증을 함께 사용한다. 이미지만으로 실제 기종을 증명하지는 못한다.
- 화면 전체를 균일 contain하며 잘라내거나 찌그러뜨리지 않는다. 기본 이미지는 평면 매트이므로 Apple 하드웨어 도면을 흉내 내지 않는다.
- 공식 베젤 파일을 외부 경로로 받은 경우 `--bezel-config /absolute/local/official-frame.json`을 선택할 수 있다. JSON 구조·원본 사용 조건은 Apple 자료 문서를 참고한다. 공식 PNG는 스킬에 재배포하지 않는다.
- 기존 출력은 자동 덮어쓰지 않는다. 명시적 `--overwrite`가 필요하다. 출력 매니페스트는 원본 hash·픽셀·기기 라벨·fit·자산 출처·출력 hash를 기록한다. `requires_visual_review=true`는 검토 안내이며 새 승인 게이트가 아니다. `template_only=true`는 실앱 업로드에서 제외해야 한다.

## 헤더·검색 결과 디자인

헤더·검색 결과는 스크린샷이 아니라 **그 앱의 브랜드 그림**이다. 기본 색이나 범용 구도로 만들지 말고 대상 앱에서 출발한다.

1. **앱 읽기**: 프로젝트에서 이름·아이콘·색·글꼴을 뽑는다.

   ```bash
   python3 scripts/app_brand.py /absolute/app/project --output /absolute/work/brand.json
   ```

   결과는 출발점이다. 아이콘과 실제 화면(또는 기존 스토어 스크린샷) 2~3장을 직접 열어 앱의 주 색·배경 밝기·분위기를 확인하고, `accent`가 아이콘에서 추출된 값이면 앱 화면의 실제 강조색과 맞는지 대조해 `brand.json`을 고친다. 앱이 글꼴 파일을 싣고 있으면 `--font`로 그 글꼴을 쓴다. 앱이 이미 가진 일러스트·캐릭터·키 비주얼이 있으면 아이콘보다 그것을 주인공으로 삼는다.
2. **중심 아이디어 하나**: 이 앱을 한 장면으로 말하면 무엇인지 정한다. 문구는 그림을 설명하지 않고 보태는 짧은 한 구절이며, 없어도 된다. 기능 목록·기기 그림·스크린샷 나열·가격·수상 문구는 넣지 않는다([references/apple-assets.md](references/apple-assets.md)의 금지 항목).
3. **구도 만들기**: 주인공과 문구는 Art Safe Area 안에, 분위기는 캔버스 전체에 둔다.

   ```bash
   # 아이콘 중심: 앱 색에서 배경을 만든다. 헤더·검색·공용 세 장을 한 번에 만든다.
   python3 scripts/compose_creative.py --brand /absolute/work/brand.json \
     --phrase '짧은 한 구절' --output-dir /absolute/output/ko-KR/creative
   # 앱의 키 아트 중심: 초점(0~1)을 안전 영역 중앙으로 옮겨 캔버스를 채운다.
   python3 scripts/compose_creative.py --brand /absolute/work/brand.json --profile apple-header \
     --art /absolute/art/key-art.png --art-focus 0.5 0.4 --no-icon \
     --output-dir /absolute/output/ko-KR/creative
   ```

   밝은 앱은 `--tone light`, 색을 직접 정하려면 `--accent`·`--accent2`·`--background`·`--background-end`·`--text-color`를 쓴다. 문구가 길어 읽을 수 없는 크기가 되면 실패하므로 문구를 줄인다. 이 스크립트의 구도로 부족하면(여러 요소, 일러스트 합성 등) 같은 안전 영역 수치로 HTML·Pillow에서 직접 그리고 `render_store_asset.py --safe-area-guide`로 확인한다.
4. **확인**: 최종 PNG와 함께 나오는 `*.guide.png`(안전 영역 표시, **업로드 금지**)를 열어 주인공·문구가 선 안에 있는지, 앱 화면과 같은 앱으로 보이는지 본다. 새 디자인이면 헤더 1장을 먼저 보여주고 나머지를 만든다. 올릴 때는 ASC Preview로 기기·방향별 표시를 다시 확인한다.

이미 **완성된 아트워크**가 있으면 디자인하지 않고 규격만 맞춘다. 이 프로파일은 기기틀이나 문구를 추가하지 않는다:

```bash
python3 scripts/render_store_asset.py --profile apple-header \
  --image /absolute/art/header-final.png --output /absolute/output/header.png
python3 scripts/render_store_asset.py --profile apple-search \
  --image /absolute/art/search-final.png --output /absolute/output/search.png
python3 scripts/render_store_asset.py --profile apple-universal \
  --image /absolute/art/universal-final.png --output /absolute/output/universal.png
```

헤더 3840×1646 **PNG**, 검색 3:2 1920×1280~3840×2560, 공용 **5244×2950 PNG**. 안전 영역 수치는 Apple 자료 문서의 표에 있다. 앱 미리보기는 동영상으로 PNG 렌더러의 대상이 아니다. 크리에이티브 영상과 앱 미리보기 영상의 길이·해상도·fps를 혼동하지 않는다.

## Android / Google Play

Android 캡처 자동화·Fold/Flip 상태 확인은 capture 문서를 따른다. 폰 작업용 preset `play-phone`은 1080×1920이다. 실제 Play 요구사항은 [공식 그래픽 자산 규격](https://support.google.com/googleplay/android-developer/answer/9866151)에서 확인한다. 태블릿/Fold/Flip은 [Android 이미지틀 문서](references/android-layouts.md)의 HTML 예시와 실제 원본 비율로 확장한다. Apple 기기 그림을 Google Play 자산으로 재사용하지 않는다.

## 출력 예시

```text
store-screenshots/
  ko-KR/
    appstore-iphone-dynamic-medium/01.png
    appstore-iphone-duo-inner/01.png
    appstore-iphone-duo-outer/01.png
    appstore-ipad-13/01.png
    creative/header.png
    creative/search.png
    creative/universal.png
  capture-manifests/
```

언어와 슬롯별로 구분하고 생성된 각 PNG의 `.manifest.json`을 보존한다. `--template` 결과는 별도 `templates/` 폴더에 두어 실앱 업로드 세트에 섞지 않는다.
