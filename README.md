# Multi-Vision RTSP Streaming Client

4개의 RTSP 비디오 스트림을 동시에 수신하여 2x2 그리드 형태로 표시하는 멀티비전 클라이언트 애플리케이션입니다.

## 주요 기능

- **4채널 동시 재생**: 4개의 RTSP 스트림을 동시에 수신하고 재생
- **2x2 그리드 레이아웃**: 4개의 비디오를 깔끔한 2x2 그리드로 표시
- **실시간 모니터링**: 실시간 로그 및 상태 표시
- **자동 재연결**: 연결이 끊어진 스트림 자동 재연결
- **설정 저장**: RTSP URL 설정을 파일로 저장 및 로드
- **사용자 친화적 GUI**: Tkinter 기반의 직관적인 사용자 인터페이스

## 시스템 요구사항

- Python 3.7 이상
- OpenCV
- NumPy
- Pillow
- Tkinter (Python 기본 포함)

## 설치 방법

1. 저장소 클론:
```bash
git clone <repository-url>
cd multivision
```

2. 필요한 패키지 설치:
```bash
pip install -r requirements.txt
```

## 사용 방법

1. 애플리케이션 실행:
```bash
python main.py
```

2. RTSP URL 입력:
   - Stream 1~4 필드에 RTSP URL을 입력합니다
   - 예시: `rtsp://username:password@192.168.1.100:554/stream1`
   - 모든 스트림을 사용할 필요는 없으며, 필요한 만큼만 입력하면 됩니다

3. "Start Streaming" 버튼 클릭하여 스트리밍 시작

4. "Save URLs" 버튼으로 설정을 저장하면 다음 실행 시 자동으로 로드됩니다

5. "Stop Streaming" 버튼으로 스트리밍 중지

## RTSP URL 형식

일반적인 RTSP URL 형식:
```
rtsp://[username:password@]host[:port]/path
```

예시:
- `rtsp://192.168.1.100:554/stream1`
- `rtsp://admin:password123@camera.local:554/live`
- `rtsp://example.com/media/video1`

## 설정 파일 (config.json)

```json
{
  "rtsp_urls": [
    "rtsp://example.com:554/stream1",
    "rtsp://example.com:554/stream2",
    "rtsp://example.com:554/stream3",
    "rtsp://example.com:554/stream4"
  ],
  "window_width": 1280,
  "window_height": 720,
  "reconnect_delay": 5
}
```

설정 항목:
- `rtsp_urls`: RTSP 스트림 URL 배열 (최대 4개)
- `window_width`: 전체 윈도우 너비 (픽셀)
- `window_height`: 전체 윈도우 높이 (픽셀)
- `reconnect_delay`: 재연결 시도 간격 (초)

## 주요 기능 설명

### 자동 재연결
스트림 연결이 끊어지면 설정된 지연 시간(`reconnect_delay`) 후 자동으로 재연결을 시도합니다.

### 버퍼 최적화
스트림 버퍼를 최소화하여 실시간 영상의 지연을 줄입니다.

### 에러 처리
연속적인 에러 발생 시 스트림을 재시작하여 안정성을 확보합니다.

## 트러블슈팅

### "Failed to connect" 오류
- RTSP URL이 올바른지 확인
- 네트워크 연결 확인
- 카메라/서버가 실행 중인지 확인
- 방화벽 설정 확인 (포트 554는 일반적인 RTSP 포트)

### 비디오가 멈추거나 지연되는 경우
- 네트워크 대역폭 확인
- CPU 사용률 확인
- `config.json`의 해상도 설정을 낮춤 (window_width, window_height)

### OpenCV 설치 오류
```bash
# Ubuntu/Debian
sudo apt-get install python3-opencv

# 또는 pip로 재설치
pip install --upgrade opencv-python
```

## 개발 정보

### 프로젝트 구조
```
multivision/
├── main.py              # 메인 애플리케이션
├── config.json          # 설정 파일
├── requirements.txt     # Python 의존성
└── README.md           # 이 파일
```

### 아키텍처
- `RTSPStream`: 개별 RTSP 스트림 관리 클래스
- `MultiVisionClient`: 메인 GUI 및 스트림 관리 클래스
- 멀티스레딩을 사용하여 각 스트림을 독립적으로 처리

## 라이센스

이 프로젝트는 오픈소스이며 자유롭게 사용 및 수정할 수 있습니다.

## 기여

버그 리포트, 기능 제안, 풀 리퀘스트를 환영합니다!

## 연락처

문제가 발생하거나 질문이 있으시면 이슈를 등록해주세요.
