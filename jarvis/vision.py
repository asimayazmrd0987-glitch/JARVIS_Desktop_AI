"""Optional OpenCV capture and MediaPipe Hands worker. Frames stay in this process."""

import asyncio
import queue
import threading
import time

from .gestures import Recognizer
from .memory import UserError


def detector(confidence):
    import mediapipe as mp

    if not hasattr(mp, "solutions"):
        raise UserError("Install requirements-vision.txt to use local MediaPipe Hands.")
    return mp.solutions.hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        model_complexity=1,
        min_detection_confidence=confidence,
        min_tracking_confidence=confidence,
    )


def detect(model, frame):
    import cv2

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    rgb.flags.writeable = False
    result = model.process(rgb)
    if not result.multi_hand_landmarks:
        return []
    return [
        [round(pt.x, 5), round(pt.y, 5), round(pt.z, 5)]
        for pt in result.multi_hand_landmarks[0].landmark
    ]


class Vision:
    def __init__(self, cfg, events, voice, router):
        self.cfg, self.events, self.voice, self.router = cfg, events, voice, router
        self.mode = cfg.swipe_mode
        self.thread = None
        self.stop_signal = threading.Event()
        self.state = "off"
        self.tasks = set()
        self.loop = asyncio.get_running_loop()
        self.status("off")

    def status(self, state, message=None):
        self.state = state
        self.events.emit("vision", {"state": state, "mode": self.mode, "message": message})

    def control(self, enabled=None, mode=None):
        if mode is not None:
            self.mode = mode
            self.status(self.state)
        if enabled is True and self.state not in {"starting", "active"}:
            if self.thread and self.thread.is_alive():
                raise UserError("The camera is still shutting down. Try again in a moment.")
            self.stop_signal = threading.Event()
            self.status("starting")
            self.thread = threading.Thread(target=self.run, daemon=True, name="jarvis-hands")
            self.thread.start()
        elif enabled is False:
            self.stop_signal.set()
            self.status("stopping" if self.thread and self.thread.is_alive() else "off")
        return self.events.latest["vision"]

    def post(self, callback, *args):
        if not self.loop.is_closed():
            self.loop.call_soon_threadsafe(callback, *args)

    def dispatch(self, points, result):
        if self.stop_signal.is_set():
            return
        if self.state != "active":
            self.status("active")
        self.events.emit("hand", {"points": points, "pose": result.pose})
        if not result.gesture:
            return
        event = {**result.gesture, "mode": self.mode}
        self.events.emit("gesture", event)
        if event["action"] != "globe":
            task = asyncio.create_task(self.perform(event))
            self.tasks.add(task)
            task.add_done_callback(self.tasks.discard)

    async def perform(self, event):
        try:
            action = event["action"]
            if action in {"listen", "sleep"}:
                self.voice.control(action)
            elif action == "swipe" and event["mode"] == "media":
                await self.router.run(
                    "control_media",
                    {"action": "next" if event["direction"] == "left" else "previous"},
                )
        except UserError as exc:
            self.events.emit("error", {"message": str(exc)})

    def capture(self, frames, stop):
        import cv2

        camera = None
        try:
            camera = cv2.VideoCapture(self.cfg.camera_index)
            if not camera.isOpened():
                raise UserError(
                    "Camera unavailable. Check permissions, camera index and other apps."
                )
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            failures = 0
            while not stop.is_set():
                ok, frame = camera.read()
                if not ok or frame is None:
                    failures += 1
                    if failures > 8:
                        raise UserError("Camera stopped delivering frames. Reconnect it and retry.")
                    stop.wait(0.05)
                    continue
                failures = 0
                replace_latest(frames, cv2.flip(frame, 1))
        except UserError as exc:
            replace_latest(frames, exc)
        except Exception:
            replace_latest(frames, UserError("Failed to read the selected camera."))
        finally:
            if camera is not None:
                camera.release()

    def run(self):
        reader = None
        message = None
        try:
            import cv2  # noqa: F401

            with detector(self.cfg.hand_confidence) as model:
                frames = queue.Queue(maxsize=1)
                reader = threading.Thread(
                    target=self.capture,
                    args=(frames, self.stop_signal),
                    daemon=True,
                    name="jarvis-camera",
                )
                reader.start()
                recognizer = Recognizer()
                deadline = time.monotonic() + 10
                while not self.stop_signal.is_set():
                    try:
                        frame = frames.get(timeout=0.18)
                    except queue.Empty:
                        if time.monotonic() >= deadline:
                            raise UserError(
                                "No camera frames. Check webcam access and retry."
                            ) from None
                        continue
                    if isinstance(frame, UserError):
                        raise frame
                    now = time.monotonic()
                    deadline = now + 4
                    points = detect(model, frame)
                    result = recognizer.update(points, now, frame.shape[1] / frame.shape[0])
                    self.post(self.dispatch, points, result)
                    self.stop_signal.wait(
                        max(0, 1 / self.cfg.camera_fps - (time.monotonic() - now))
                    )
        except UserError as exc:
            message = str(exc)
        except Exception as exc:
            message = f"Vision failed ({type(exc).__name__}). Check requirements-vision.txt and the hand model."
        finally:
            self.stop_signal.set()
            if reader:
                reader.join(2)
            self.post(self.status, "error" if message else "off", message)

    async def stop(self):
        self.stop_signal.set()
        if self.thread:
            await asyncio.to_thread(self.thread.join, 3)
        if self.tasks:
            await asyncio.gather(*tuple(self.tasks), return_exceptions=True)


def replace_latest(frames, item):
    """Single producer and single consumer. Discard stale frames before inference."""
    try:
        frames.get_nowait()
    except queue.Empty:
        pass
    frames.put_nowait(item)
