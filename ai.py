"""
ai.py
Cliente mínimo para OpenAI Chat Completions usando urequests.

Diseñado para bajo consumo de memoria:
- prompt y respuesta cortos
- max_tokens bajo
- parseo mínimo del JSON
"""

import gc
import ujson
import urequests


class OpenAIChat:
    def __init__(self, api_key, model="gpt-4o-mini", timeout_s=12):
        self.api_key = api_key
        self.model = model
        self.timeout_s = timeout_s
        self.url = "https://api.openai.com/v1/chat/completions"

    def ask(self, user_text, system_text="You are a concise robot assistant."):
        """
        Envía texto y devuelve respuesta corta.
        Devuelve None si falla.
        """
        gc.collect()

        headers = {
            "Authorization": "Bearer " + self.api_key,
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_text},
                {"role": "user", "content": user_text},
            ],
            "max_tokens": 40,
            "temperature": 0.5,
        }

        resp = None
        try:
            resp = urequests.post(
                self.url,
                headers=headers,
                data=ujson.dumps(payload),
            )

            if resp.status_code != 200:
                return None

            data = resp.json()
            choices = data.get("choices")
            if not choices:
                return None

            msg = choices[0].get("message")
            if not msg:
                return None

            text = msg.get("content", "")
            text = text.strip()
            if len(text) > 120:
                text = text[:120]
            return text
        except Exception:
            return None
        finally:
            if resp is not None:
                try:
                    resp.close()
                except Exception:
                    pass
            gc.collect()
