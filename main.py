import os
import time
import cv2
import mediapipe as mp
from gesture_engine import detect_gesture
from sw_cad_ops import SolidWorksCadOps


class SimpleLandmark:
    def __init__(self, x, y, z=0.0):
        self.x = x
        self.y = y
        self.z = z


def execute_command(cad: SolidWorksCadOps, cmd: str):
    if cmd == "RECT_EXTRUDE":
        cad.draw_rectangle(-0.025, -0.025, 0.025, 0.025)
        cad.extrude_last_sketch(0.02)
    elif cmd == "CIRCLE":
        cad.draw_circle(0.0, 0.0, 0.02)
    elif cmd == "CUT":
        cad.cut_last_sketch(0.015)


def open_camera():
    for idx in (0, 1):
        cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
        if cap.isOpened():
            ok, _ = cap.read()
            if ok:
                return cap
        cap.release()
    return None


def main():
    try:
        cad = SolidWorksCadOps()
        print("[OK] Connected to SolidWorks")
    except Exception as e:
        cad = None
        print(f"[SIM] SolidWorks not connected: {e}")

    cap = open_camera()
    if cap is None:
        print("[ERR] Could not open webcam (0 or 1).")
        return

    model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")
    if not os.path.exists(model_path):
        print("[ERR] Missing hand_landmarker.task next to main.py")
        cap.release()
        return

    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision

    options = vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model_path),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )
    landmarker = vision.HandLandmarker.create_from_options(options)

    locked = True
    pending_cmd = None
    last_lock_toggle = 0.0
    lock_hold_start = None
    last_status = ""
    start_ts = time.time()

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("[ERR] Failed to read frame from camera.")
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            now = time.time()
            gesture = "NO_HAND"

            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            timestamp_ms = int((now - start_ts) * 1000)
            res = landmarker.detect_for_video(mp_image, timestamp_ms)

            if res.hand_landmarks:
                raw = res.hand_landmarks[0]
                landmarks = [SimpleLandmark(p.x, p.y, p.z) for p in raw]
                h, w, _ = frame.shape
                for p in raw:
                    cv2.circle(frame, (int(p.x * w), int(p.y * h)), 3, (0, 255, 0), -1)

                gesture = detect_gesture(landmarks)

                if gesture == "LOCK_TOGGLE":
                    if lock_hold_start is None:
                        lock_hold_start = now
                    elif (now - lock_hold_start) >= 1.0 and (now - last_lock_toggle) > 1.5:
                        locked = not locked
                        pending_cmd = None
                        last_lock_toggle = now
                        lock_hold_start = None
                else:
                    lock_hold_start = None

                if not locked:
                    if gesture == "FIST":
                        pending_cmd = "RECT_EXTRUDE"
                    elif gesture == "PINCH":
                        pending_cmd = "CIRCLE"
                    elif gesture == "POINT":
                        pending_cmd = "CUT"

            state_label = "LOCKED" if locked else "UNLOCKED"
            cv2.putText(frame, f"MODE: {state_label} | GESTURE: {gesture}", (20, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 220), 2)
            cv2.putText(frame, f"PENDING: {pending_cmd or 'NONE'}", (20, 70),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 200, 255), 2)
            cv2.putText(frame, "[L] Lock/Unlock  [ENTER] Run  [C] Clear  [ESC] Exit", (20, 105),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (230, 230, 230), 1)

            if last_status:
                cv2.putText(frame, last_status, (20, 140),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.65, (80, 255, 80), 2)

            cv2.imshow("J.A.R.V.I.S. SolidWorks Bridge", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == 27:
                break
            elif key in (ord("l"), ord("L")):
                locked = not locked
                pending_cmd = None
                last_lock_toggle = now
                last_status = f"Switched to {'LOCKED' if locked else 'UNLOCKED'}"
            elif key in (ord("c"), ord("C")):
                pending_cmd = None
                last_status = "Pending command cleared"
            elif key == 13:
                if locked:
                    last_status = "Unlock first (press L)"
                elif not pending_cmd:
                    last_status = "No pending command"
                elif cad is None:
                    last_status = f"[SIM] Would run {pending_cmd}"
                    pending_cmd = None
                else:
                    try:
                        execute_command(cad, pending_cmd)
                        last_status = f"[OK] Executed {pending_cmd}"
                        pending_cmd = None
                    except Exception as e:
                        last_status = f"[ERR] {e}"
    finally:
        landmarker.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
