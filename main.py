#!/usr/bin/env python3
"""
Multi-Vision RTSP Streaming Client
4개의 RTSP 스트림을 동시에 수신하여 2x2 그리드로 표시하는 애플리케이션
"""

import cv2
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import json
import time
from datetime import datetime
from PIL import Image, ImageTk
import numpy as np


class RTSPStream:
    """개별 RTSP 스트림을 관리하는 클래스"""

    def __init__(self, url, stream_id):
        self.url = url
        self.stream_id = stream_id
        self.cap = None
        self.running = False
        self.connected = False
        self.last_frame = None
        self.error_count = 0
        self.max_errors = 10

    def connect(self):
        """RTSP 스트림에 연결"""
        try:
            self.cap = cv2.VideoCapture(self.url)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # 버퍼 크기 최소화로 지연 감소

            if self.cap.isOpened():
                self.connected = True
                self.error_count = 0
                print(f"[Stream {self.stream_id}] Connected to {self.url}")
                return True
            else:
                print(f"[Stream {self.stream_id}] Failed to connect to {self.url}")
                return False
        except Exception as e:
            print(f"[Stream {self.stream_id}] Connection error: {e}")
            return False

    def disconnect(self):
        """스트림 연결 해제"""
        self.running = False
        self.connected = False
        if self.cap:
            self.cap.release()
            self.cap = None
        print(f"[Stream {self.stream_id}] Disconnected")

    def read_frame(self):
        """프레임 읽기"""
        if not self.connected or not self.cap:
            return None

        try:
            ret, frame = self.cap.read()
            if ret:
                self.last_frame = frame
                self.error_count = 0
                return frame
            else:
                self.error_count += 1
                if self.error_count >= self.max_errors:
                    print(f"[Stream {self.stream_id}] Too many errors, reconnecting...")
                    self.disconnect()
                return self.last_frame  # 마지막 프레임 반환
        except Exception as e:
            print(f"[Stream {self.stream_id}] Read error: {e}")
            self.error_count += 1
            return self.last_frame


class MultiVisionClient:
    """멀티비전 RTSP 클라이언트 메인 클래스"""

    def __init__(self, root):
        self.root = root
        self.root.title("Multi-Vision RTSP Client")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # 설정 로드
        self.config = self.load_config()

        # RTSP 스트림 객체들
        self.streams = []
        self.stream_threads = []
        self.running = False

        # UI 설정
        self.setup_ui()

        # 프레임 업데이트 스레드
        self.update_thread = None

    def load_config(self):
        """설정 파일 로드"""
        try:
            with open('config.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # 기본 설정
            return {
                "rtsp_urls": ["", "", "", ""],
                "window_width": 1280,
                "window_height": 720,
                "reconnect_delay": 5
            }

    def save_config(self):
        """설정 파일 저장"""
        try:
            with open('config.json', 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            print("Configuration saved")
        except Exception as e:
            print(f"Failed to save configuration: {e}")

    def setup_ui(self):
        """UI 구성"""
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 상단 컨트롤 패널
        control_frame = ttk.LabelFrame(main_frame, text="Control Panel", padding="10")
        control_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        # RTSP URL 입력 필드
        ttk.Label(control_frame, text="RTSP URLs:").grid(row=0, column=0, sticky=tk.W)

        self.url_entries = []
        for i in range(4):
            ttk.Label(control_frame, text=f"Stream {i+1}:").grid(row=i+1, column=0, sticky=tk.W, padx=(20, 5))
            entry = ttk.Entry(control_frame, width=60)
            entry.grid(row=i+1, column=1, sticky=(tk.W, tk.E), padx=5, pady=2)
            entry.insert(0, self.config.get("rtsp_urls", [""])[i] if i < len(self.config.get("rtsp_urls", [])) else "")
            self.url_entries.append(entry)

        # 버튼들
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=(10, 0))

        self.start_button = ttk.Button(button_frame, text="Start Streaming", command=self.start_streaming)
        self.start_button.pack(side=tk.LEFT, padx=5)

        self.stop_button = ttk.Button(button_frame, text="Stop Streaming", command=self.stop_streaming, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)

        ttk.Button(button_frame, text="Save URLs", command=self.save_urls).pack(side=tk.LEFT, padx=5)

        # 비디오 디스플레이 영역 (2x2 그리드)
        video_frame = ttk.Frame(main_frame)
        video_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.video_labels = []
        video_width = self.config.get("window_width", 1280) // 2
        video_height = self.config.get("window_height", 720) // 2

        for i in range(4):
            row = i // 2
            col = i % 2

            frame_container = ttk.LabelFrame(video_frame, text=f"Stream {i+1}", padding="5")
            frame_container.grid(row=row, column=col, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))

            label = tk.Label(frame_container, width=video_width, height=video_height, bg='black')
            label.pack(fill=tk.BOTH, expand=True)

            # 초기 "No Signal" 이미지 생성
            no_signal_img = self.create_no_signal_image(video_width, video_height, f"Stream {i+1}\nNo Signal")
            label.config(image=no_signal_img)
            label.image = no_signal_img

            self.video_labels.append(label)

        # 로그 영역
        log_frame = ttk.LabelFrame(main_frame, text="Log", padding="5")
        log_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(10, 0))

        self.log_text = scrolledtext.ScrolledText(log_frame, width=40, height=30, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # 상태바
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))

        # 그리드 가중치 설정
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=3)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # 로그 메시지 추가
        self.log("Application started")
        self.log("Enter RTSP URLs and click 'Start Streaming'")

    def create_no_signal_image(self, width, height, text):
        """'No Signal' 이미지 생성"""
        img = Image.new('RGB', (width, height), color='black')
        photo = ImageTk.PhotoImage(img)
        return photo

    def log(self, message):
        """로그 메시지 추가"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"

        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

        print(log_message.strip())

    def save_urls(self):
        """URL들을 설정 파일에 저장"""
        urls = [entry.get().strip() for entry in self.url_entries]
        self.config["rtsp_urls"] = urls
        self.save_config()
        self.log("URLs saved to configuration")
        messagebox.showinfo("Success", "RTSP URLs saved successfully!")

    def start_streaming(self):
        """스트리밍 시작"""
        # URL 검증
        urls = [entry.get().strip() for entry in self.url_entries]

        if not any(urls):
            messagebox.showwarning("Warning", "Please enter at least one RTSP URL")
            return

        self.running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)

        # 스트림 객체 생성 및 연결
        self.streams = []
        for i, url in enumerate(urls):
            if url:
                stream = RTSPStream(url, i + 1)
                if stream.connect():
                    self.streams.append(stream)
                    self.log(f"Stream {i+1} connected: {url}")
                else:
                    self.log(f"Stream {i+1} connection failed: {url}")
                    self.streams.append(None)
            else:
                self.streams.append(None)

        # 프레임 업데이트 시작
        self.update_thread = threading.Thread(target=self.update_frames, daemon=True)
        self.update_thread.start()

        self.status_var.set("Streaming...")
        self.log("Streaming started")

    def stop_streaming(self):
        """스트리밍 중지"""
        self.running = False

        # 모든 스트림 연결 해제
        for stream in self.streams:
            if stream:
                stream.disconnect()

        self.streams = []

        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)

        # 모든 비디오 라벨을 "No Signal"로 재설정
        for i, label in enumerate(self.video_labels):
            video_width = self.config.get("window_width", 1280) // 2
            video_height = self.config.get("window_height", 720) // 2
            no_signal_img = self.create_no_signal_image(video_width, video_height, f"Stream {i+1}\nNo Signal")
            label.config(image=no_signal_img)
            label.image = no_signal_img

        self.status_var.set("Stopped")
        self.log("Streaming stopped")

    def update_frames(self):
        """프레임 업데이트 루프"""
        reconnect_delay = self.config.get("reconnect_delay", 5)
        last_reconnect_attempt = [0] * 4

        while self.running:
            current_time = time.time()

            for i, stream in enumerate(self.streams):
                if stream is None:
                    continue

                # 연결되지 않은 스트림 재연결 시도
                if not stream.connected:
                    if current_time - last_reconnect_attempt[i] >= reconnect_delay:
                        self.log(f"Attempting to reconnect stream {i+1}...")
                        if stream.connect():
                            self.log(f"Stream {i+1} reconnected")
                        last_reconnect_attempt[i] = current_time
                    continue

                # 프레임 읽기
                frame = stream.read_frame()

                if frame is not None:
                    # 프레임 크기 조정
                    video_width = self.config.get("window_width", 1280) // 2
                    video_height = self.config.get("window_height", 720) // 2

                    frame = cv2.resize(frame, (video_width, video_height))
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                    # PIL 이미지로 변환
                    img = Image.fromarray(frame)
                    photo = ImageTk.PhotoImage(image=img)

                    # UI 업데이트
                    self.video_labels[i].config(image=photo)
                    self.video_labels[i].image = photo

            # CPU 사용률 조절
            time.sleep(0.03)  # 약 30 FPS

    def on_closing(self):
        """애플리케이션 종료 시 처리"""
        self.log("Closing application...")
        self.running = False

        # 스트리밍 중지
        if self.streams:
            self.stop_streaming()

        # 스레드 종료 대기
        if self.update_thread and self.update_thread.is_alive():
            self.update_thread.join(timeout=2)

        self.root.destroy()


def main():
    """메인 함수"""
    root = tk.Tk()
    app = MultiVisionClient(root)
    root.mainloop()


if __name__ == "__main__":
    main()
