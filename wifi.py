"""
wifi.py
Gestión simple de WiFi para ESP32 + MicroPython.

- Conecta con SSID/password.
- Reintenta conexión automáticamente.
- API ligera para usar dentro del loop principal.
"""

import network
from time import ticks_ms, ticks_diff, sleep_ms


class WiFiManager:
    def __init__(self, ssid, password, reconnect_interval_ms=8000):
        self.ssid = ssid
        self.password = password
        self.reconnect_interval_ms = reconnect_interval_ms

        self._wlan = network.WLAN(network.STA_IF)
        self._wlan.active(True)
        self._last_attempt_ms = 0

    def is_connected(self):
        return self._wlan.isconnected()

    def connect(self, timeout_ms=10000):
        """Conecta bloqueando con timeout corto. Devuelve True/False."""
        if self._wlan.isconnected():
            return True

        self._wlan.connect(self.ssid, self.password)
        start = ticks_ms()

        while not self._wlan.isconnected():
            if ticks_diff(ticks_ms(), start) >= timeout_ms:
                return False
            sleep_ms(150)

        self._last_attempt_ms = ticks_ms()
        return True

    def ensure(self):
        """Llamar periódicamente desde el loop para auto-reconectar."""
        now = ticks_ms()
        if self._wlan.isconnected():
            return True

        if ticks_diff(now, self._last_attempt_ms) < self.reconnect_interval_ms:
            return False

        self._last_attempt_ms = now
        try:
            self._wlan.disconnect()
        except Exception:
            # Algunos firmwares lanzan error si no hay conexión previa.
            pass

        self._wlan.connect(self.ssid, self.password)
        return False

    def ifconfig(self):
        if self._wlan.isconnected():
            return self._wlan.ifconfig()
        return None
