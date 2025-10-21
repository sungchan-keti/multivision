#!/usr/bin/env python3
"""
RTSP 연결 테스트 스크립트
실제 스트리밍을 시작하기 전에 RTSP URL 연결을 테스트합니다.
"""

import cv2
import sys
import argparse


def test_rtsp_connection(url, duration=5):
    """
    RTSP 연결을 테스트합니다.

    Args:
        url: RTSP URL
        duration: 테스트 지속 시간 (초)

    Returns:
        bool: 연결 성공 여부
    """
    print(f"\nTesting RTSP connection to: {url}")
    print("-" * 60)

    try:
        # VideoCapture 객체 생성
        cap = cv2.VideoCapture(url)

        if not cap.isOpened():
            print("❌ Failed to open stream")
            return False

        print("✓ Stream opened successfully")

        # 스트림 정보 가져오기
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)

        print(f"✓ Stream properties:")
        print(f"  - Resolution: {width}x{height}")
        print(f"  - FPS: {fps if fps > 0 else 'Unknown'}")

        # 몇 개의 프레임 읽기 테스트
        print(f"\nReading frames for {duration} seconds...")
        frame_count = 0
        success_count = 0

        import time
        start_time = time.time()

        while time.time() - start_time < duration:
            ret, frame = cap.read()
            frame_count += 1

            if ret:
                success_count += 1
                if frame_count == 1:
                    print(f"✓ First frame received: {frame.shape}")
            else:
                print(f"⚠ Failed to read frame {frame_count}")

            time.sleep(0.1)  # 0.1초 간격으로 테스트

        cap.release()

        print(f"\nTest Results:")
        print(f"  - Total frames attempted: {frame_count}")
        print(f"  - Successful reads: {success_count}")
        print(f"  - Success rate: {success_count/frame_count*100:.1f}%")

        if success_count > 0:
            print("\n✓ Connection test PASSED")
            return True
        else:
            print("\n❌ Connection test FAILED")
            return False

    except Exception as e:
        print(f"❌ Error during test: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description='Test RTSP stream connection')
    parser.add_argument('url', help='RTSP URL to test')
    parser.add_argument('-d', '--duration', type=int, default=5,
                       help='Test duration in seconds (default: 5)')

    args = parser.parse_args()

    success = test_rtsp_connection(args.url, args.duration)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_rtsp.py <rtsp_url> [-d duration]")
        print("\nExample:")
        print("  python test_rtsp.py rtsp://192.168.1.100:554/stream1")
        print("  python test_rtsp.py rtsp://admin:pass@camera.local/live -d 10")
        sys.exit(1)

    main()
