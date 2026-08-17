import base64
import io
import os
import threading
import customtkinter as ctk
from PIL import ImageGrab

from assistant.engine import resolve_gemini_model, call_gemini


class VisionPanel(ctk.CTkFrame):
    """Takes a screenshot and asks Gemini's vision model to describe or
    analyze it — a first step toward Neurix understanding what's on screen."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        self.api_key = os.getenv("GEMINI_API_KEY")
        self._last_screenshot = None

        title = ctk.CTkLabel(self, text="📸 Screen Vision", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(pady=8)

        capture_btn = ctk.CTkButton(btn_row, text="Capture Screen", command=self.capture)
        capture_btn.pack(side="left", padx=6)

        analyze_btn = ctk.CTkButton(btn_row, text="Analyze with AI", command=self.analyze)
        analyze_btn.pack(side="left", padx=6)

        self.preview = ctk.CTkLabel(self, text="")
        self.preview.pack(pady=10)

        self.output = ctk.CTkTextbox(self, wrap="word", font=("Segoe UI", 13), height=150)
        self.output.pack(fill="both", expand=True, padx=20, pady=(0, 16))

    def capture(self):
        try:
            img = ImageGrab.grab()
        except Exception as e:
            self.output.insert("end", f"⚠️ Screenshot failed: {e}\n")
            return
        self._last_screenshot = img
        thumb = img.copy()
        thumb.thumbnail((400, 250))
        ctk_img = ctk.CTkImage(light_image=thumb, dark_image=thumb, size=thumb.size)
        self.preview.configure(image=ctk_img, text="")

    def analyze(self):
        if self._last_screenshot is None:
            self.output.insert("end", "⚠️ Capture a screenshot first.\n")
            return
        if not self.api_key:
            self.output.insert("end", "⚠️ GEMINI_API_KEY not found. Add it to .env.\n")
            return
        self.output.insert("end", "⏳ Analyzing screen...\n")
        threading.Thread(target=self._send_to_ai, daemon=True).start()

    def _send_to_ai(self):
        buf = io.BytesIO()
        self._last_screenshot.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode()

        payload = {
            "contents": [{
                "parts": [
                    {"text": "Describe what's on this screen and note anything that looks important."},
                    {"inline_data": {"mime_type": "image/png", "data": b64}},
                ]
            }]
        }
        try:
            model = resolve_gemini_model(self.api_key)
            if not model:
                raise RuntimeError("No usable Gemini model found for this API key.")
            response = call_gemini(self.api_key, model, payload, timeout=60)
            response.raise_for_status()
            data = response.json()
            reply = data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            reply = f"⚠️ Error: {e}"
        self.after(0, lambda: self.output.insert("end", reply + "\n\n"))