# Apple 자산 제작과 iPhone Duo

최종 확인: **2026-12-15** (공식 문서 원문 대조). 규격은 렌더링 시 공식 문서와 대상 앱의 App Store Connect 슬롯에서 다시 확인한다. 화면명은 인치 기반 구분에서 Dynamic Island / Face ID 및 medium / large로 바뀌었으므로 API enum을 화면명으로 추측하지 않는다.

## 자산의 역할

- **앱 미리보기·스크린샷**: 실제 앱의 UI·사용 경험을 보여준다. 스크린샷은 슬롯별 1~10장, 앱 미리보기는 최대 3개다. 실제 화면 위 설명 오버레이는 가능하나 상장·CTA만 있는 장으로 대체하지 않는다.
- **헤더·검색 결과 크리에이티브**: 스크린샷과 다른 자산이다. 브랜드·콘텐츠·계절 소식을 한 가지 중심 아이디어로 전달한다. 많은 문구나 기기 이미지를 채우는 기본 구성을 쓰지 않는다. 검색 결과 크리에이티브가 없으면 인앱 이벤트·미리보기·스크린샷이 표시될 수 있다.
- 이미지에 가격·할인·외부 URL·저작권 기호·다른 플랫폼 로고·근거 없는 수상 주장·Apple 선정 배지를 넣지 않는다. 앱 연령등급과 무관하게 스토어 자산은 4+ 적합성을 갖추고 현지화한다.
- 핵심 그림·짧은 문구는 **Art Safe Area** 안에 둔다(수치는 아래 표). 배경·분위기 그림은 캔버스 전체(Auxiliary Art Area)로 넓힌다. App Store Connect Preview로 기기·방향별 표시를 확인한다.
- 크리에이티브는 iOS 27·iPadOS 27 이상의 App Store에서 제품 페이지·검색 결과·피처링에 표시된다. 영상은 기본 음소거·반복 재생이므로 소리 없이도 전달되어야 한다.

공식 근거: [Asset best practices](https://developer.apple.com/app-store/asset-best-practices/), [Review 2.3 Accurate Metadata](https://developer.apple.com/app-store/review/guidelines/#accurate-metadata).

## 업로드 캔버스 (세로 기준)

| 슬롯 | 허용 픽셀 | 요구사항 |
|---|---|---|
| Dynamic Island 중형 | 1179×2556 / 1206×2622 | iPhone 앱 필수 최소 1장 |
| Dynamic Island 대형 | 1260×2736 / 1290×2796 / 1320×2868 | 별도 맞춤 세트를 원할 때 |
| Face ID 대형 | 1284×2778 / 1242×2688 | 대상 슬롯 확인; 항상 두 세트를 만들 의무는 아님 |
| Duo 외부 화면 | 1398×2034 | 내부 화면과 구분하여 제작 |
| Duo 내부 화면 | 2007×2853 | 외부 화면과 구분하여 제작 |
| iPad 13 | 2064×2752 / 2048×2732 | iPadOS 지원 시 최소 1장 |

가로 스크린샷은 위 폭·높이를 바꾼다. JPEG/JPG/PNG를 허용하고 **알파 채널 자체가 없어야 한다**. UI가 동일한 경우 최고 요구 해상도를 제공하면 작은 화면으로 자동 축소되므로 불필요한 전체 슬롯 복제를 기본값으로 삼지 않는다. 사용자 요청에 포함된 중형·Duo 슬롯은 명시적으로 만든다.

Duo 스크린샷은 iOS 27.1 SDK 이상 앱에 2027년 4월부터 요구된다고 현재 공식 문서가 명시한다. 업로드 시 Duo 최적화 배지가 표시된다. 날짜와 조건은 향후 재확인한다.

근거: [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications).

## Duo 캡처와 틀의 핵심

- **물리 패널/실제 캡처 크기와 스토어 업로드 캔버스를 구분한다.** 공식 기술 사양상 내부 패널은 1878×2670이고, 스토어 내부 스크린샷 슬롯은 2007×2853이다. 내부 원본을 해당 캔버스 안에 균일 축소/확대하여 배치할 수 있지만 가로·세로를 독립적으로 늘리지 않는다.
- 내부·외부·가로·세로 상태별로 **실제 대상 시뮬레이터/기기에서 앱을 재캡처**한다. 일반 iPhone 원본이나 iPad 원본을 Duo 레이아웃으로 둔갑시키지 않는다. Duo가 사용 가능하지 않으면 미지원 상태와 필요한 원본을 정확히 알리고 템플릿만 만든다.
- `scripts/capture_ios.py --list`로 현재 설치·부팅된 실제 이름과 UDID를 찾는다. 추정한 기기명, 임의 화면비 CLI, 존재하지 않는 simctl fold 명령은 사용하지 않는다. Duo의 펼침/접힘 전환 기능은 현재 Xcode UI/도구 도움말에서 실제 확인한 기능만 사용한다.
- `scripts/render_store_asset.py`의 기본 **중립 이미지틀**은 하드웨어 그림이 아니다. 실제 화면을 자르지 않는 평면 매트이며 Dynamic Island·카메라·힌지·접힘선·버튼을 새로 그리지 않는다.
- 원본에 이미 있는 상태바/카메라 영역을 다시 합성하지 않는다. 앱이 그 화면에서 동작한 증거는 capture manifest·직접 시각검증으로 남긴다. 출력 규격 통과는 앱 지원이나 심사 통과의 증거가 아니다.

근거: [iPhone Duo technical specifications](https://www.apple.com/iphone-duo/specs/), [Designing for iPhone Duo](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo).

## 공식 기기 베젤 (선택)

[Apple Design Resources](https://developer.apple.com/design/resources/) → Product Bezels에는 **iPhone Duo**, **iPhone 18**의 Photoshop/PNG DMG가 있다.

- Duo: https://devimages-cdn.apple.com/design/resources/download/Bezel-iPhone-Duo.dmg
- iPhone 18: https://devimages-cdn.apple.com/design/resources/download/Bezel-iPhone-18.dmg

제공물 라이선스는 standalone 재포장·분리 배포 권한을 뜻하지 않는다. 이 스킬은 공식 PNG를 포함하거나 라이선스를 대신 수락하지 않는다. 사용자가 적법하게 받은 **외부 로컬 경로**를 사용할 수 있다. `--bezel-config` JSON에 아래처럼 실제 PNG의 screen aperture 좌표를 넣는다. 좌표를 추측하지 말고 알파/PSD의 실제 영역을 확인한다.

```json
{
  "profile": "iphone-duo-inner",
  "landscape": false,
  "image": "./official-front.png",
  "screen_box": [100, 100, 1878, 2670],
  "source_url": "https://developer.apple.com/design/resources/"
}
```

위 `screen_box`는 **형식 예시이며 사용 가능한 실측 좌표가 아니다**. 실제 파일을 보고 교체해야 한다. PNG의 투명 screen aperture가 실제 화면을 드러내는 구조인지 확인한다. 불투명 display가 들어간 PNG는 그대로 이 방식에 넣지 말고 공식 PSD의 교체 레이어를 사용한다. 원본 베젤을 전체 보이도록 비율 유지해 배치하며 크롭·기울임·추가 그림자·반사·가상 하드웨어를 금지한다. 텍스트는 기기 바깥에 둔다.

근거: [Marketing Resources and Identity Guidelines — Apple Product Images](https://developer.apple.com/app-store/marketing/guidelines/).

## 헤더·검색 결과와 앱 미리보기

| 이미지 자산 | 비율 | 픽셀 | Art Safe Area (x, y 시작 · 폭×높이) | 형식 |
|---|---|---|---|---|
| 제품 페이지 헤더 | 21:9 | 3840×1646 | x 1097, y 493 · 1646×661 | **PNG만** |
| 검색 결과 | 3:2 | 1920×1280~3840×2560 | 최대 크기 기준 x 836, y 765 · 2168×1030 | JPEG/JPG/PNG |
| 공용(헤더+검색) | 16:9 | 5244×2950 | x 1921, y 660 · 1402×962 | **PNG만** |

- 2026-10-26 대비 바뀐 점: 헤더 형식이 JPEG 허용에서 **PNG 전용**으로, 안전 영역이 "템플릿 참조"에서 **공식 수치 공개**로 바뀌었다.
- 모두 알파·투명 금지. 공용 자산은 임의 16:9 크기가 아니라 **5244×2950**이다.
- 안전 영역은 캔버스에 비해 작다(헤더 폭의 43%, 공용 폭의 27%). 아이콘·주인공·문구는 전부 이 안에 넣는다.
- 검색 결과를 최대보다 작게 만들 때의 안전 영역은 공식 수치를 같은 비율로 줄여 쓴다(스킬의 추정이며 공식 문구는 최대 크기만 명시).
- 하나를 가로·세로로 찌그러뜨려 다른 배치에 넣지 말고 배치별로 구도를 다시 잡는다.

만드는 방법은 두 가지다.

1. **앱에 맞춰 디자인**: `scripts/app_brand.py`로 앱의 이름·아이콘·색을 읽고 `scripts/compose_creative.py`로 배치별 구도를 만든다. 절차는 SKILL.md의 "헤더·검색 결과 디자인"을 따른다.
2. **완성 아트워크 규격화**: 이미 완성된 그림은 `render_store_asset.py`의 `apple-header`, `apple-search`, `apple-universal` 프로파일로 균일 contain한다. `--safe-area-guide`를 붙이면 안전 영역을 그린 확인용 그림이 나온다(업로드 금지).

헤더/검색 크리에이티브 영상은 이미지와 같은 해상도, 5~30초, 30/60fps, .mov/.m4v/.mp4이며 **앱 미리보기 영상 규격과 다르다**. 앱 미리보기는 실제 앱 동영상이며 현재 공식표는 다음을 명시한다.

- Dynamic Island 중형 및 Duo 앱 미리보기: 886×1920 / 1920×886.
- 앱 미리보기 공통: 15~30초, 최대500MB, 최대30fps, H.264 MOV/M4V/MP4 또는 ProRes 422 HQ MOV. 슬롯/언어별 최대3개.

Duo 미리보기 표의 해상도·화면비 표기가 실제 패널/스크린샷과 다르므로 이를 근거로 앱 캡처 화면비를 추측하지 않는다. 업로드 전 [App preview specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/app-preview-specifications)와 해당 영상 슬롯을 다시 확인한다. 이 스킬의 PNG 렌더러는 동영상 인코더가 아니다.

공식 템플릿: [asset-best-practices의 Header / Search results / Universal 링크](https://developer.apple.com/app-store/asset-best-practices/)를 따라 Photoshop·Pixelmator·Sketch·Figma 중 사용 가능한 형식을 사용한다. Figma·Sketch는 공용 템플릿만, Photoshop·Pixelmator는 헤더·검색·공용 템플릿이 각각 있다. 수작업 아트워크는 이 템플릿에서 만든다.

근거: [Creative assets specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications).
