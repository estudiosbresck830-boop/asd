"""
audio.py
Salida de audio básica por buzzer/speaker en pin PWM.
"""

from machine import Pin, PWM
from time import sleep_ms


class AudioOut:
    def __init__(self, pin=25, pwm_freq=1000):
        self._pwm = PWM(Pin(pin), freq=pwm_freq, duty=0)

    def beep(self, freq=1000, duration_ms=100, volume=0.3):
        """
        Emite un tono corto.

        volume: 0.0..1.0 ajustado a duty 10 bits (0..1023)
        """
        duty = int(max(0.0, min(1.0, volume)) * 1023)
        self._pwm.freq(int(freq))
        self._pwm.duty(duty)
        sleep_ms(int(duration_ms))
        self._pwm.duty(0)
