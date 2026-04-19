"""
main.py
Loop principal avanzado para robot ESP32 + MicroPython.

Flujo:
- Detecta ruido/palmada
- Entra en "listening mode"
- Simula texto de entrada
- Consulta OpenAI
- Actualiza emoción, OLED y audio
"""

from time import sleep_ms, ticks_ms, ticks_diff

from display import OLEDDisplay
from emotions import EmotionEngine
from audio import AudioOut
from input import VoiceInput
from wifi import WiFiManager
from ai import OpenAIChat


# -------- Configuración hardware --------
I2C_SCL_PIN = 22
I2C_SDA_PIN = 21
OLED_WIDTH = 128
OLED_HEIGHT = 64

# -------- Configuración red/API --------
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY"

# -------- Scheduling --------
FACE_REFRESH_MS = 33
INPUT_POLL_MS = 60
WIFI_CHECK_MS = 2000


class RobotController:
    def __init__(self):
        self.display = OLEDDisplay(
            scl_pin=I2C_SCL_PIN,
            sda_pin=I2C_SDA_PIN,
            width=OLED_WIDTH,
            height=OLED_HEIGHT,
        )
        self.emotions = EmotionEngine()
        self.audio = AudioOut()
        self.voice = VoiceInput()

        self.wifi = WiFiManager(WIFI_SSID, WIFI_PASSWORD)
        self.ai = OpenAIChat(OPENAI_API_KEY)

        self.last_ai_text = ""

    def _tone_listening(self):
        self.audio.beep(freq=1400, duration_ms=70, volume=0.28)
        self.audio.beep(freq=1700, duration_ms=70, volume=0.28)

    def _tone_thinking(self):
        self.audio.beep(freq=900, duration_ms=80, volume=0.22)
        self.audio.beep(freq=800, duration_ms=80, volume=0.22)

    def _tone_speaking(self):
        self.audio.beep(freq=1200, duration_ms=60, volume=0.25)
        self.audio.beep(freq=1350, duration_ms=60, volume=0.25)

    def _do_interaction(self, now_ms):
        # Listening mode
        self.emotions.on_sound_detected(now_ms)
        self._tone_listening()

        # Placeholder de entrada de voz (simulada)
        simulated_text = "Hello robot"

        # Thinking
        self.emotions.set_thinking(now_ms)
        self._tone_thinking()

        response = None
        if self.wifi.is_connected():
            response = self.ai.ask(simulated_text)

        if response:
            self.last_ai_text = response
            self.emotions.on_response_ready(ticks_ms())
            self._tone_speaking()
        else:
            self.emotions.force_idle()

    def run(self):
        self.display.show_boot_screen("Conectando WiFi...")
        self.wifi.connect(timeout_ms=9000)
        sleep_ms(400)

        t_face = ticks_ms()
        t_input = ticks_ms()
        t_wifi = ticks_ms()

        while True:
            now = ticks_ms()

            if ticks_diff(now, t_wifi) >= WIFI_CHECK_MS:
                self.wifi.ensure()
                t_wifi = now

            if ticks_diff(now, t_input) >= INPUT_POLL_MS:
                event = self.voice.poll_event()
                if event in ("noise", "clap"):
                    self._do_interaction(now)
                t_input = now

            if ticks_diff(now, t_face) >= FACE_REFRESH_MS:
                self.emotions.update(now)
                face = self.emotions.current_face()
                self.display.draw_face(
                    eye_open=face["eye_open"],
                    mood=face["mood"],
                    blink_phase=face["blink_phase"],
                    eye_offset_x=face["eye_offset_x"],
                    eye_offset_y=face["eye_offset_y"],
                )
                t_face = now

            sleep_ms(5)


def main():
    RobotController().run()


if __name__ == "__main__":
    main()
