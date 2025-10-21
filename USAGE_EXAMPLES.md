# 사용 예제 (Usage Examples)

## 기본 사용법

### 1. 프로그램 실행
```bash
python main.py
```

### 2. RTSP URL 설정 예제

#### 일반적인 IP 카메라
```
rtsp://192.168.1.100:554/stream1
rtsp://192.168.1.101:554/stream1
rtsp://192.168.1.102:554/stream1
rtsp://192.168.1.103:554/stream1
```

#### 인증이 필요한 카메라
```
rtsp://admin:password@192.168.1.100:554/stream1
rtsp://user:pass123@192.168.1.101:554/live
rtsp://admin:admin@192.168.1.102:554/h264
rtsp://viewer:view123@192.168.1.103:554/camera
```

#### 다양한 제조사별 RTSP URL 예제

**Hikvision 카메라:**
```
rtsp://admin:password@192.168.1.64:554/Streaming/Channels/101
rtsp://admin:password@192.168.1.64:554/h264/ch1/main/av_stream
```

**Dahua 카메라:**
```
rtsp://admin:password@192.168.1.108:554/cam/realmonitor?channel=1&subtype=0
rtsp://admin:password@192.168.1.108:554/cam/realmonitor?channel=1&subtype=1
```

**Axis 카메라:**
```
rtsp://root:password@192.168.1.90/axis-media/media.amp
rtsp://root:password@192.168.1.90/axis-media/media.amp?videocodec=h264
```

**Foscam 카메라:**
```
rtsp://admin:password@192.168.1.100:554/videoMain
rtsp://admin:password@192.168.1.100:554/videoSub
```

**Generic ONVIF 카메라:**
```
rtsp://admin:password@192.168.1.100:554/profile1
rtsp://admin:password@192.168.1.100:554/onvif1
```

## 테스트 스트림

### 공개 테스트 RTSP 스트림 (인터넷 필요)

다음은 테스트용으로 사용할 수 있는 공개 RTSP 스트림입니다:

```
rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mp4
```

**주의**: 공개 테스트 스트림은 불안정하거나 사용 불가능할 수 있습니다.

### VLC로 테스트 스트림 생성

VLC를 사용하여 로컬 테스트 RTSP 서버를 만들 수 있습니다:

1. VLC 실행
2. Media → Stream
3. 비디오 파일 선택
4. Stream 버튼 클릭
5. Next → RTSP 선택
6. 포트 설정 (예: 8554)
7. Stream

생성된 URL:
```
rtsp://localhost:8554/
```

### FFmpeg로 테스트 스트림 생성

```bash
# 테스트 패턴 스트림 생성
ffmpeg -re -f lavfi -i testsrc=size=1280x720:rate=30 \
  -f rtsp -rtsp_transport tcp rtsp://localhost:8554/stream1
```

## 연결 테스트

프로그램을 실행하기 전에 RTSP URL이 유효한지 테스트:

```bash
python test_rtsp.py rtsp://192.168.1.100:554/stream1
```

특정 시간 동안 테스트:
```bash
python test_rtsp.py rtsp://admin:pass@192.168.1.100:554/stream1 -d 10
```

## 문제 해결

### 연결 실패 시

1. **VLC로 먼저 테스트**:
   - VLC를 열고 Media → Open Network Stream
   - RTSP URL 입력
   - 재생이 되면 URL이 유효함

2. **FFmpeg로 테스트**:
   ```bash
   ffmpeg -i rtsp://your-url -frames:v 1 test.jpg
   ```

3. **방화벽 확인**:
   - RTSP 포트 (기본 554) 열려있는지 확인
   - 일부 카메라는 다른 포트 사용 (8554, 88 등)

4. **네트워크 확인**:
   ```bash
   ping camera-ip-address
   telnet camera-ip-address 554
   ```

### 성능 최적화

config.json 수정:

```json
{
  "rtsp_urls": [...],
  "window_width": 1024,
  "window_height": 576,
  "reconnect_delay": 3
}
```

더 낮은 해상도로 설정하면 CPU 사용률이 감소합니다.

## 고급 사용법

### 자동 시작 설정

#### Linux (systemd)

1. 서비스 파일 생성 `/etc/systemd/system/multivision.service`:
```ini
[Unit]
Description=Multi-Vision RTSP Client
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/multivision
Environment="DISPLAY=:0"
ExecStart=/usr/bin/python3 /path/to/multivision/main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

2. 서비스 활성화:
```bash
sudo systemctl enable multivision
sudo systemctl start multivision
```

#### Windows (작업 스케줄러)

1. 작업 스케줄러 실행
2. "기본 작업 만들기" 선택
3. 트리거: "컴퓨터 시작 시"
4. 작업: "프로그램 시작"
5. 프로그램: `python.exe`
6. 인수: `C:\path\to\multivision\main.py`

### 다중 인스턴스 실행

다른 설정 파일로 여러 인스턴스 실행:

1. 설정 파일 복사:
```bash
cp config.json config_2.json
```

2. config_2.json에서 다른 URL 설정

3. 코드 수정하여 설정 파일 경로를 매개변수로 받도록 수정

## 스크린샷 및 녹화

OpenCV를 사용하여 화면 캡처 기능을 추가할 수 있습니다 (향후 버전에서 구현 예정).

## 키보드 단축키 (향후 추가 예정)

- `Ctrl+S`: 스트리밍 시작/중지
- `Ctrl+R`: 모든 스트림 재연결
- `Ctrl+Q`: 프로그램 종료
- `F11`: 전체화면 모드

## 추가 리소스

- [RTSP Protocol RFC](https://tools.ietf.org/html/rfc2326)
- [OpenCV VideoCapture Documentation](https://docs.opencv.org/master/d8/dfe/classcv_1_1VideoCapture.html)
- [IP Camera URL Finder](http://www.ispyconnect.com/sources.aspx)
