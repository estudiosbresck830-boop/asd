"""
emotions.py
Motor emocional con:
- mood temporal (surprised/happy) y retorno a idle
- parpadeo suave
- micro-movimiento de ojos
"""

from time import ticks_ms, ticks_diff


class EmotionEngine:
    def __init__(self):
        self._mood = "idle"
        self._mood_until_ms = 0

        # Blink state
        self._blink_phase = 0          # 0=open, 1=half, 2=closed
        self._next_blink_at = ticks_ms() + 1400

        # Eye movement state
        self._eye_offset_x = 0
        self._eye_offset_y = 0
        self._eye_dir = 1
        self._next_eye_move_at = ticks_ms() + 500

    def on_sound_detected(self, now_ms):
        self._mood = "surprised"
        self._mood_until_ms = now_ms + 900

    def on_response_ready(self, now_ms):
        self._mood = "happy"
        self._mood_until_ms = now_ms + 1800


    def set_thinking(self, now_ms):
        self._mood = "thinking"
        self._mood_until_ms = now_ms + 1200

    def force_idle(self):
        self._mood = "idle"
        self._mood_until_ms = 0

    def update(self, now_ms):
        # 1) Resolver expiración de mood temporal
        if self._mood_until_ms and ticks_diff(now_ms, self._mood_until_ms) >= 0:
            self.force_idle()

        # 2) Blink scheduler (fases cortas)
        if ticks_diff(now_ms, self._next_blink_at) >= 0:
            self._blink_phase = (self._blink_phase + 1) % 3
            if self._blink_phase == 0:
                self._next_blink_at = now_ms + 1300
            else:
                self._next_blink_at = now_ms + 70

        # 3) Eye movement ligero en idle/happy
        if ticks_diff(now_ms, self._next_eye_move_at) >= 0:
            if self._mood == "surprised":
                self._eye_offset_x = 0
                self._eye_offset_y = -1
                self._next_eye_move_at = now_ms + 120
            else:
                self._eye_offset_x += self._eye_dir
                if self._eye_offset_x > 2:
                    self._eye_offset_x = 2
                    self._eye_dir = -1
                elif self._eye_offset_x < -2:
                    self._eye_offset_x = -2
                    self._eye_dir = 1
                self._eye_offset_y = 0
                self._next_eye_move_at = now_ms + 180

    def current_face(self):
        return {
            "mood": self._mood,
            "eye_open": self._blink_phase == 0,
            "blink_phase": self._blink_phase,
            "eye_offset_x": self._eye_offset_x,
            "eye_offset_y": self._eye_offset_y,
        }
