"""Push-to-talk offline speech recognition worker."""
import queue
import threading

class OfflineVoiceAssistant:
    def __init__(self, model_size="base.en", record_seconds=4.0):
        self.model_size = model_size
        self.record_seconds = record_seconds
        self.results = queue.Queue()
        self._request = threading.Event()
        self._shutdown = threading.Event()
        self._state_lock = threading.Lock()
        self._busy = False
        self._thread = threading.Thread(target=self._worker, name="JarvisVoice", daemon=True)
        self._started = False

    def start(self):
        if not self._started:
            self._thread.start()
            self._started = True

    def listen_once(self):
        """Queue exactly one recording; reject presses while loading/recording."""
        if not self._started:
            self.start()
        with self._state_lock:
            if self._busy or self._shutdown.is_set():
                return False
            self._busy = True
            self._request.set()
            return True

    def get_result(self):
        try: return self.results.get_nowait()
        except queue.Empty: return None

    def close(self):
        self._shutdown.set()
        self._request.set()
        if self._started: self._thread.join(timeout=1.0)

    @staticmethod
    def _speak(message):
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(message)
            engine.runAndWait()
            engine.stop()
        except Exception:
            pass

    def _worker(self):
        model = None
        while not self._shutdown.is_set():
            self._request.wait()
            self._request.clear()
            if self._shutdown.is_set(): break
            try:
                import numpy as np
                import sounddevice as sd
                from faster_whisper import WhisperModel
                if model is None:
                    self.results.put({"status":"info", "text":"Loading offline English speech model...", "command":None})
                    model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
                self.results.put({"status":"info", "text":"Listening for four seconds...", "command":None})
                audio = sd.rec(int(self.record_seconds * 16000), samplerate=16000, channels=1, dtype="float32")
                sd.wait()
                audio = np.asarray(audio, dtype=np.float32).reshape(-1)
                segments, _ = model.transcribe(audio, language="en", vad_filter=True, beam_size=5, condition_on_previous_text=False)
                transcript = " ".join(s.text.strip() for s in segments).strip()
                from voice.voice_commands import parse_voice_command
                command = parse_voice_command(transcript)
                self.results.put({"status":"ok" if command else "unrecognized", "text":transcript or "No speech detected", "command":command})
                if command: self._speak("Command recognized. " + command.replace("_", " ").lower())
                elif transcript: self._speak("I did not recognize that CAD command.")
            except Exception as exc:
                self.results.put({"status":"error", "text":str(exc), "command":None})
            finally:
                with self._state_lock:
                    self._busy = False
