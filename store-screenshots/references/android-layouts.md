# Android 이미지틀과 HTML 확장

기존 Android 프레임 제작 기능은 계속 사용할 수 있다. Apple 고유 하드웨어 그림을 Google Play에 사용하지 않는다. 삼성 등 특정 제조사의 실물 베젤을 사용할 때는 해당 공식 제공물의 현재 라이선스·사용 조건을 확인하고, 외부 로컬 파일을 원형 그대로 합성한다. 자체 도형은 정확한 제품 도면을 주장하지 않는 중립 이미지틀로 구분한다.

## 대상과 실제 원본

| 타깃 | 기존 작업용 레이아웃 예시 | 원본 확인 |
|---|---|---|
| Galaxy 폰 | 화면비9:19.5, 둥근 모서리 | 실제 source 해상도·비율 우선 |
| Fold 펼침 | 1856:2160 예시, 넓은 패널 | 기종별 차이, 실제 펼침/회전 캡처 필수 |
| Flip | 9:22 예시, 긴 세로 화면 | 메인/커버 화면을 구분 |
| 태블릿 | 가로 또는 세로 전체 화면 | 7형/10형 실제 UI·스토어 슬롯 확인 |

위 숫자는 **기종 공통 규격이 아니다**. source 파일에서 실제 비율을 읽어 틀의 `--screen-ratio`에 사용한다. 폰 캡처를 cover/늘리기로 Fold·태블릿 UI로 바꾸지 않는다. 고정 카메라/힌지/중앙접힘선 합성이 필요하지 않다.

폰 캔버스는 기본 1080×1920, 태블릿·Fold·Flip은 현재 Google Play의 지원 폼팩터 슬롯과 공식 규격에 맞춰 만든다. Play 폰의 2~8장, 피처링용 권장 최소1080px/4장 등의 조건은 변경될 수 있으므로 [그래픽 자산 공식 문서](https://support.google.com/googleplay/android-developer/answer/9866151)와 콘솔을 확인한다. 폴더블을 무조건 별도 슬롯이 없다고 가정하지 않는다.

## HTML 이미지틀 예시

다음은 기기 모델을 모사하지 않는 중립 frame이다. `--screen-ratio`를 **실제 원본 폭/높이**, body 크기를 해당 업로드 캔버스로 바꾼다. 앱 화면 전체가 보여야 한다. 슬라이드 수·문구·브랜드 색은 본 SKILL 흐름을 따른다.

```html
<!doctype html>
<html lang="ko"><meta charset="utf-8"><style>
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:linear-gradient(160deg,#254E78,#102641);font-family:-apple-system,"Apple SD Gothic Neo",sans-serif;color:white}
.copy{height:350px;padding:100px 80px 0;text-align:center}
h1{font-size:70px;line-height:1.2}p{font-size:32px;margin-top:20px}
.panel{--screen-ratio:1080/2340;aspect-ratio:var(--screen-ratio);max-width:86%;height:1430px;margin:30px auto 0;border:8px solid #dce4ef;background:#f4f6fa}
.panel img{display:block;width:100%;height:100%;object-fit:contain}
</style><body>
<div class="copy"><h1>실제 기능의 혜택</h1><p>원본 화면과 일치하는 설명</p></div>
<div class="panel"><img src="./real-android-screen.png" alt="실제 앱 화면"></div>
</body></html>
```

Fold용으로는 `--screen-ratio:1856/2160` 등 실제 관측 비율과 높이를 조절한다. Flip/태블릿도 같은 방식으로 맞춘다. 사용자 요청으로 공식 베젤을 쓰면 PNG의 실측 투명화면 영역에 앱 원본을 균일 contain하고 원본PNG를 위에 올린다.

Chrome가 설치된 환경의 예시:

```bash
'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' \
  --headless=new --screenshot=/absolute/output/play-phone/01.png \
  --window-size=1080,1920 --force-device-scale-factor=1 \
  --hide-scrollbars --virtual-time-budget=2000 file:///absolute/work/01.html
```

또는 현재 설치된 Playwright의 screenshot 기능을 사용한다. 렌더 후 실제 PNG 크기를 반드시 확인한다. 브라우저 UI·스크롤바가 들어가거나 크기가 다르면 수정한다. Pillow로 `.convert('RGB')` 하여 알파 없는 최종 PNG를 만들고 원본을 직접 대조한다. 단순 폰 세트에는 `render_store_asset.py --profile play-phone`도 사용할 수 있다.
