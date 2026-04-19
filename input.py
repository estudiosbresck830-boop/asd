"""
input.py
Detección básica de eventos de micrófono por ADC.

Eventos soportados:
- "noise": ruido por encima de umbral alto
- "clap": pico corto (heurística)
"""

from machine import ADC, Pin
from time import ticks_ms, ticks_diff


class VoiceInput:
    def __init__(self, adc_pin=34, noise_threshold=2500, clap_threshold=3200):
        self._adc = ADC(Pin(adc_pin))
        # Atenuación amplia para rango típico de señal
        self._adc.atten(ADC.ATTN_11DB)

        self.noise_threshold = noise_threshold
        self.clap_threshold = clap_threshold

        self._last_peak_ms = ticks_ms()

    def _read_level(self):
        """Lee nivel ADC (0..4095 en ESP32)."""
        return self._adc.read()

    def poll_event(self):
        """Devuelve evento detectado o None."""
        value = self._read_level()
        now = ticks_ms()

        if value >= self.clap_threshold:
            # Evita multi-disparos por el mismo golpe
            if ticks_diff(now, self._last_peak_ms) > 180:
                self._last_peak_ms = now
                return "clap"

        if value >= self.noise_threshold:
            return "noise"

        return None
