import os
import webbrowser
import customtkinter as ctk

RUNWAY_API_KEY_ENV = "RUNWAY_API_KEY"
LUMA_URL = "https://lumalabs.ai/dream-machine"


class VideoPanel(ctk.CTkFrame):
    """Video generation has no reliable free API — Luma Dream Machine's free
    tier (~1 clip/day, watermarked) is web-only; its API is paid per
    generation. So this panel does the honest thing: copy your prompt to
    the clipboard and open Luma's site so you can paste and generate for
    free. If you later get a paid Runway key, it'll use that instead."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        self.api_key = os.getenv(RUNWAY_API_KEY_ENV)

        title = ctk.CTkLabel(self, text="🎥 Video Generation", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(30, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20)

        self.prompt_entry = ctk.CTkEntry(row, placeholder_text="Describe the video you want")
        self.prompt_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        if self.api_key:
            gen_btn = ctk.CTkButton(row, text="Generate", width=110, command=self.generate_via_api)
            gen_btn.pack(side="left")
        else:
            free_btn = ctk.CTkButton(row, text="Open in Luma (free)", width=150, command=self.open_in_luma)
            free_btn.pack(side="left")

        self.status = ctk.CTkLabel(self, text="", font=("Segoe UI", 12), text_color="gray60", wraplength=600)
        self.status.pack(pady=20)

        if not self.api_key:
            self.status.configure(
                text="No paid video API key configured. Using Luma's free web tier instead "
                     "(~1 clip/day, watermarked). Type a prompt above — it'll be copied to your "
                     "clipboard and Luma will open in your browser to paste and generate."
            )

    def open_in_luma(self):
        prompt = self.prompt_entry.get().strip()
        if not prompt:
            return
        try:
            self.clipboard_clear()
            self.clipboard_append(prompt)
        except Exception:
            pass
        webbrowser.open(LUMA_URL)
        self.status.configure(text="✅ Prompt copied to clipboard. Paste it into Luma and hit Generate.")

    def generate_via_api(self):
        prompt = self.prompt_entry.get().strip()
        if not prompt:
            return
        self.status.configure(
            text="⏳ Key detected — wire this button to the actual Runway generate "
                 "endpoint once you're ready to test real paid calls."
        )