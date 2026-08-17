import base64
import io
import os
import threading
import customtkinter as ctk
from tkinter import filedialog
from PIL import Image

from assistant.engine import resolve_gemini_model, call_gemini


class OCRPanel(ctk.CTkFrame):
    """Extracts text from an image using Gemini's vision model — no local
    OCR engine (like Tesseract) needs to be installed."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        self.api_key = os.getenv("GEMINI_API_KEY")

        title = ctk.CTkLabel(self, text="🖼️ OCR — Image to Text", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20)

        self.path_entry = ctk.CTkEntry(row, placeholder_text="Image file path")
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        browse_btn = ctk.CTkButton(row, text="Browse", width=90, command=self.browse)
        browse_btn.pack(side="left", padx=4)

        extract_btn = ctk.CTkButton(row, text="Extract Text", width=110, command=self.extract)
        extract_btn.pack(side="left")

        self.preview = ctk.CTkLabel(self, text="")
        self.preview.pack(pady=10)

        self.output = ctk.CTkTextbox(self, wrap="word", font=("Segoe UI", 13))
        self.output.pack(fill="both", expand=True, padx=20, pady=(0, 16))

    def browse(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
        if path:
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, path)
            self._show_preview(path)

    def _show_preview(self, path):
        try:
            img = Image.open(path)
            img.thumbnail((350, 220))
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            self.preview.configure(image=ctk_img, text="")
        except Exception:
            pass

    def extract(self):
        path = self.path_entry.get().strip()
        if not path or not os.path.isfile(path):
            self.output.insert("end", "⚠️ Please choose a valid image file.\n")
            return
        if not self.api_key:
            self.output.insert("end", "⚠️ GEMINI_API_KEY not found. Add it to .env.\n")
            return
        self.output.delete("1.0", "end")
        self.output.insert("end", "⏳ Extracting text...\n")
        threading.Thread(target=self._run, args=(path,), daemon=True).start()

    def _run(self, path: str):
        try:
            img = Image.open(path)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            b64 = base64.b64encode(buf.getvalue()).decode()

            payload = {
                "contents": [{
                    "parts": [
                        {"text": "Extract all text visible in this image, verbatim. If there's no text, say so."},
                        {"inline_data": {"mime_type": "image/png", "data": b64}},
                    ]
                }]
            }
            model = resolve_gemini_model(self.api_key)
            if not model:
                raise RuntimeError("No usable Gemini model found for this API key.")
            response = call_gemini(self.api_key, model, payload, timeout=60)
            response.raise_for_status()
            data = response.json()
            reply = data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            reply = f"⚠️ Error: {e}"
        self.after(0, self._show, reply)

    def _show(self, text: str):
        self.output.delete("1.0", "end")
        self.output.insert("end", text)