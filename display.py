"""
display.py
Módulo OLED para cara animada en ESP32 + MicroPython.
"""

from machine import Pin, I2C
from ssd1306 import SSD1306_I2C


class OLEDDisplay:
    def __init__(self, scl_pin=22, sda_pin=21, width=128, height=64, i2c_id=0, freq=400000):
        self.width = width
        self.height = height
        self.i2c = I2C(i2c_id, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=freq)
        self.oled = SSD1306_I2C(width, height, self.i2c)

        self.left_eye_x = 40
        self.right_eye_x = 88
        self.eye_y = 24
        self.eye_w = 18
        self.eye_h = 14

    def show_boot_screen(self, text="Iniciando..."):
        self.oled.fill(0)
        self.oled.text("ESP32 Robot", 20, 16)
        self.oled.text(text, 8, 34)
        self.oled.show()

    def _draw_eye_open(self, x, y, mood="idle", eye_offset_x=0, eye_offset_y=0):
        # Globo ocular
        self.oled.fill_rect(x - self.eye_w // 2, y - self.eye_h // 2, self.eye_w, self.eye_h, 1)

        # Pupila
        pupil_w = 5
        pupil_h = 5
        px = x - pupil_w // 2 + eye_offset_x
        py = y - pupil_h // 2 + eye_offset_y
        self.oled.fill_rect(px, py, pupil_w, pupil_h, 0)

        if mood == "happy":
            self.oled.line(x - 10, y - 12, x + 10, y - 9, 1)
        elif mood == "surprised":
            # Sin ceja: ojos más "abiertos"
            pass
        else:
            self.oled.line(x - 9, y - 11, x + 9, y - 11, 1)

    def _draw_eye_half(self, x, y):
        self.oled.fill_rect(x - 9, y - 2, 18, 4, 1)

    def _draw_eye_closed(self, x, y):
        self.oled.line(x - 9, y, x + 9, y, 1)

    def _draw_mouth(self, mood="idle"):
        y = 48
        if mood == "happy":
            self.oled.line(50, y, 78, y, 1)
            self.oled.line(50, y, 55, y + 4, 1)
            self.oled.line(78, y, 73, y + 4, 1)
        elif mood == "surprised":
            self.oled.rect(60, 44, 8, 10, 1)
        elif mood == "thinking":
            self.oled.line(54, y + 1, 60, y + 2, 1)
            self.oled.line(61, y + 2, 68, y + 1, 1)
            self.oled.line(69, y + 1, 74, y + 2, 1)
        else:
            self.oled.line(54, y + 2, 74, y + 2, 1)

    def draw_face(self, eye_open=True, mood="idle", blink_phase=0, eye_offset_x=0, eye_offset_y=0):
        self.oled.fill(0)
        self.oled.rect(2, 2, self.width - 4, self.height - 4, 1)

        lx = self.left_eye_x
        rx = self.right_eye_x
        ey = self.eye_y

        if blink_phase == 0 and eye_open:
            self._draw_eye_open(lx, ey, mood, eye_offset_x, eye_offset_y)
            self._draw_eye_open(rx, ey, mood, eye_offset_x, eye_offset_y)
        elif blink_phase == 1:
            self._draw_eye_half(lx, ey)
            self._draw_eye_half(rx, ey)
        else:
            self._draw_eye_closed(lx, ey)
            self._draw_eye_closed(rx, ey)

        self._draw_mouth(mood)
        self.oled.show()
