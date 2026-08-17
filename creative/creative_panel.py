import os
import threading
import urllib.parse
import requests
import customtkinter as ctk
from PIL import Image

OUTPUT_DIR = os.path.join("data", "creative_output")


class CreativePanel(ctk.CTkFrame):
    """Generates an image from a text prompt using the free Pollinations.ai API.
    Needs internet; test the network call on your own machine."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        title = ctk.CTkLabel(self, text="🖼 Creative Studio", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20)

        self.prompt_entry = ctk.CTkEntry(row, placeholder_text="Describe the image you want")
        self.prompt_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        gen_btn = ctk.CTkButton(row, text="Generate", width=100, command=self.generate)
        gen_btn.pack(side="left")

        self.image_label = ctk.CTkLabel(self, text="")
        self.image_label.pack(pady=16, expand=True)

        self.status = ctk.CTkLabel(self, text="", font=("Segoe UI", 12), text_color="gray60")
        self.status.pack(pady=(0, 12))

        self._last_image_path = None

    def generate(self):
        prompt = self.prompt_entry.get().strip()
        if not prompt:
            return
        self.status.configure(text="⏳ Generating image...")
        threading.Thread(target=self._fetch_image, args=(prompt,), daemon=True).start()

    def _fetch_image(self, prompt: str):
        try:
            encoded = urllib.parse.quote(prompt)
            url = f"https://image.pollinations.ai/prompt/{encoded}"
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            path = os.path.join(OUTPUT_DIR, "neurix_creation.png")
            with open(path, "wb") as f:
                f.write(response.content)
            self.after(0, self._show_image, path)
        except Exception as e:
            self.after(0, lambda: self.status.configure(text=f"⚠️ Error: {e}"))

    def _show_image(self, path: str):
        img = Image.open(path)
        img.thumbnail((450, 450))
        ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
        self.image_label.configure(image=ctk_img, text="")
        self._last_image_path = path
        self.status.configure(text=f"✅ Saved: {path}")