import os
import cv2
import time
import config
import numpy as np

from picamera2 import Picamera2
from core.detector import PeopleDetector
from core.tracker import LineCounter

app_state = 0
drawing = False
start_point = None
end_point = None
roi_rect = None
line_start = None
line_end = None
reverse_direction = False

WINDOW_NAME = "TUBITAK - SISTEM"
HAS_DISPLAY = bool(os.environ.get("DISPLAY")) or bool(os.environ.get("WAYLAND_DISPLAY"))


def mouse_callback(event, x, y, flags, param):
    global start_point, end_point, drawing
    global roi_rect, line_start, line_end, app_state

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_point = (x, y)
        end_point = (x, y)

    elif event == cv2.EVENT_MOUSEMOVE:
        if drawing:
            end_point = (x, y)

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        end_point = (x, y)

        if app_state == 0:
            x_min = min(start_point[0], end_point[0])
            y_min = min(start_point[1], end_point[1])
            w = abs(end_point[0] - start_point[0])
            h = abs(end_point[1] - start_point[1])

            if w > 50 and h > 50:
                roi_rect = (x_min, y_min, w, h)
                app_state = 1
                print(f"ROI secildi: {roi_rect}")

        elif app_state == 1:
            line_start = (int(start_point[0]), int(start_point[1]))
            line_end = (int(end_point[0]), int(end_point[1]))
            app_state = 2
            print(f"Cizgi secildi: {line_start} -> {line_end}")


def open_camera():
    print("Kamera aciliyor (Picamera2)...")

    picam2 = Picamera2()

    preview_config = picam2.create_preview_configuration(
        main={"size": (640, 480), "format": "RGB888"},
        buffer_count=4
    )

    picam2.configure(preview_config)
    picam2.start()
    time.sleep(2.0)

    return picam2


def draw_ui(display_frame):
    global app_state, drawing, start_point, end_point
    global roi_rect, line_start, line_end, reverse_direction

    if app_state == 0:
        if drawing and start_point and end_point:
            cv2.rectangle(display_frame, start_point, end_point, (0, 255, 0), 2)

        cv2.putText(
            display_frame,
            "ADIM 1: Kapi alanini sec (ROI)",
            (20, 40),
            config.FONT,
            0.7,
            (0, 0, 255),
            2
        )

    elif app_state == 1:
        if roi_rect:
            x, y, w, h = roi_rect
            cv2.rectangle(display_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        if drawing and start_point and end_point:
            cv2.line(display_frame, start_point, end_point, (0, 255, 255), 2)

        cv2.putText(
            display_frame,
            "ADIM 2: Giris / Cikis cizgisini ciz",
            (20, 40),
            config.FONT,
            0.7,
            (255, 0, 0),
            2
        )

    elif app_state == 2:
        if roi_rect:
            x, y, w, h = roi_rect
            cv2.rectangle(display_frame, (x, y), (x + w, y + h), (0, 255, 0), 1)

        if line_start and line_end:
            cv2.line(display_frame, line_start, line_end, (255, 255, 0), 2)

        yon_text = "YON: TERS" if reverse_direction else "YON: NORMAL"
        yon_color = (0, 0, 255) if reverse_direction else (0, 255, 0)

        cv2.putText(
            display_frame,
            f"'Y': {yon_text}",
            (10, config.FRAME_HEIGHT - 50),
            config.FONT,
            0.6,
            yon_color,
            2
        )

        cv2.putText(
            display_frame,
            "'R': Sifirla | ESC: Cikis",
            (10, config.FRAME_HEIGHT - 20),
            config.FONT,
            0.5,
            (200, 200, 200),
            1
        )

    return display_frame


def main():
    global app_state, roi_rect, line_start, line_end, reverse_direction
    global start_point, end_point

    print("--- SISTEM BASLATILDI ---")
    print("GUI durumu:", "VAR" if HAS_DISPLAY else "YOK (headless mod)")

    detector = PeopleDetector()
    tracker = LineCounter()
    picam2 = open_camera()

    if HAS_DISPLAY:
        cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
        cv2.setMouseCallback(WINDOW_NAME, mouse_callback)
    else:
        print("Not: Headless modda pencere acilmayacak.")

    prev_time = time.time()

    try:
        while True:
            frame = picam2.capture_array()

            if frame is None or frame.size == 0:
                print("Uyari: frame okunamadi")
                time.sleep(0.01)
                continue

            # Picamera2 RGB verir, OpenCV BGR bekler
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            frame = cv2.resize(frame, (config.FRAME_WIDTH, config.FRAME_HEIGHT))
            display_frame = frame.copy()

            if app_state == 2 and roi_rect:
                x, y, w, h = roi_rect
                h_img, w_img = frame.shape[:2]

                x = max(0, x)
                y = max(0, y)
                w = min(w, w_img - x)
                h = min(h, h_img - y)

                if w > 0 and h > 0:
                    roi_frame = frame[y:y + h, x:x + w]

                    if roi_frame is None or roi_frame.size == 0:
                        cv2.putText(display_frame, "ROI bos", (20, 70), config.FONT, 0.7, (0, 0, 255), 2)
                    else:
                        rh, rw = roi_frame.shape[:2]

                        if rw < 64 or rh < 64:
                            cv2.putText(display_frame, "ROI cok kucuk", (20, 70), config.FONT, 0.7, (0, 0, 255), 2)
                        else:
                            roi_frame = np.ascontiguousarray(roi_frame, dtype=np.uint8)

                            try:
                                results = detector.detect_and_track(roi_frame)

                                if line_start and line_end:
                                    display_frame = tracker.process_frame(
                                        frame=display_frame,
                                        results=results,
                                        line_start=line_start,
                                        line_end=line_end,
                                        roi_offset=(x, y),
                                        is_reversed=reverse_direction
                                    )

                            except Exception as e:
                                print("INFERENCE HATASI:", e)
                                print("ROI shape:", roi_frame.shape, "dtype:", roi_frame.dtype)
                                cv2.putText(display_frame, "Inference hatasi", (20, 70), config.FONT, 0.7, (0, 0, 255), 2)
                                time.sleep(0.05)

            display_frame = draw_ui(display_frame)

            new_time = time.time()
            diff = new_time - prev_time
            fps = 1 / diff if diff > 0 else 0
            prev_time = new_time

            cv2.putText(
                display_frame,
                f"FPS: {int(fps)}",
                (config.FRAME_WIDTH - 100, 30),
                config.FONT,
                0.7,
                (0, 255, 0),
                2
            )

            if HAS_DISPLAY:
                cv2.imshow(WINDOW_NAME, display_frame)

                key = cv2.waitKey(1) & 0xFF

                if key == 27:
                    print("Program kapatiliyor...")
                    break

                elif key in [ord('r'), ord('R')]:
                    app_state = 0
                    roi_rect = None
                    line_start = None
                    line_end = None
                    start_point = None
                    end_point = None
                    print("Sistem sifirlandi.")

                elif key in [ord('y'), ord('Y')]:
                    reverse_direction = not reverse_direction
                    print(f"Yon degistirildi: {reverse_direction}")
            else:
                time.sleep(0.001)

    except KeyboardInterrupt:
        print("Ctrl+C ile cikildi.")

    finally:
        try:
            picam2.stop()
        except Exception:
            pass

        if HAS_DISPLAY:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
