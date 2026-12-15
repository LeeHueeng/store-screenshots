# 원본 캡처

기존 원본·앱 소스·실행 환경에서 대상 앱과 화면을 찾고 직접 조작한다. 현재 대화에서 승인한 재사용/재캡처 범위가 있으면 다시 묻지 않는다. 새 캡처가 없어도 스토어 틀 자체를 업데이트·검증하는 작업은 진행할 수 있다. 중간 파일과 원본은 scratch/프로젝트 작업 폴더에 두고 최종 PNG와 매니페스트만 결과로 정리한다. 기존 출력 폴더를 통째로 비우지 말고 새 폴더나 관리 중인 파일 목록을 사용한다.

## iOS

1. `python3 scripts/capture_ios.py --list`로 이용 가능한 실제 시뮬레이터와 UDID를 찾는다. 여러 부팅 기기가 있으면 명시적으로 고른다. 부팅·빌드·설치가 필요한 경우 현재 프로젝트 실행 지침을 따르고 대상 앱을 확인한다.
2. 대상 기기·내외부 화면·회전 상태를 확인한다. iPhone Duo를 iPad나 일반 iPhone으로 대신하지 않는다. 현재 Xcode의 실제 지원 UI·명령을 확인하여 전환하고, 인위적 해상도 변환으로 펼친 화면을 만들지 않는다.
3. 기존 딥링크가 있으면 사용한다. 앱에 딥링크가 없다는 이유로 앱 코드를 자동 변경하지 않는다. UI 이동은 현재 도구의 실제 기능에 따라 idb, Maestro, Simulator 접근성 도구를 사용한다. `simctl` screenshot 명령은 화면을 이동시키지 않는다.
4. 캡처 예시 (`DEVICE_UDID`와 URL은 실제 관측값):

```bash
python3 scripts/capture_ios.py --device DEVICE_UDID \
  --source-device iphone-duo-inner --url 'myapp://existing-route' \
  --output /absolute/work/raw/duo-inner-portrait.png
```

5. 저장된 PNG를 이미지 뷰어로 열어 의도한 화면인지 확인한다. 기기명·runtime·픽셀·hash를 담은 `.capture.json`도 보존한다. `--source-device`는 라벨일 뿐 실제 폼팩터를 변경하거나 증명하지 않는다.

상태바 정리가 필요한 시뮬레이터에서는 해당 UDID만 지정한다:

```bash
xcrun simctl status_bar DEVICE_UDID override --time '9:41' --batteryLevel 100 --cellularBars 4 --wifiBars 3
# 캡처와 검증 후, 이 작업이 설정한 override를 해제한다.
xcrun simctl status_bar DEVICE_UDID clear
```

기존 사용자 override가 있으면 덮어쓰지 않는다. Duo의 실제 상태바 위치·카메라·접힘 영역은 OS가 렌더링한 원본을 보존한다. 원본 위에 가짜 Dynamic Island/힌지를 합성하지 않는다.

실기기는 연결 도구의 실제 지원 캡처 기능을 사용하고, 실패하면 시뮬레이터 사용이나 기존 원본 재사용 가능 여부를 확인한다. 자동화 도구가 부족한 경우 설치/권한/수동 진행 중 필요한 선택만 요청한다. 정상 캡처 경로가 이미 있으면 사용자에게 화면 전환을 맡기지 않는다.

## Android

`adb devices`로 기기 serial을 확인하고 모든 명령에 `-s SERIAL`을 넣어 잘못된 기기를 조작하지 않는다. 앱 패키지는 소스/실제 설치 목록에서 확인한다.

```bash
adb -s SERIAL shell monkey -p com.example.app 1
adb -s SERIAL exec-out uiautomator dump /dev/tty
# XML의 bounds를 보고 실제 버튼 중심 좌표를 계산한다.
adb -s SERIAL shell input tap X Y
adb -s SERIAL exec-out screencap -p > /absolute/work/raw/01-home.png
```

화면 전환 안정화를 확인한 후 캡처한다. Fold/Flip은 실제 펼침·접힘·회전 상태를 캡처한다. UI 구조와 원본 비율을 확인하며 폰 UI를 늘려 태블릿/Fold UI로 대체하지 않는다. 필요한 경우 데모 모드로 시계·배터리를 통일하고 끝나면 원래 상태로 복원한다.
