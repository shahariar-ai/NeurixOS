import threading
import customtkinter as ctk

from assistant.engine import AIEngine

LANGUAGES = ["English", "Bengali", "Hindi", "Arabic", "Spanish", "French", "Chinese", "Japanese"]


class TranslationPanel(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        self.engine = AIEngine()

        title = ctk.CTkLabel(self, text="🌐 Translation", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        lang_row = ctk.CTkFrame(self, fg_color="transparent")
        lang_row.pack(pady=(0, 10))
        ctk.CTkLabel(lang_row, text="Translate to:").pack(side="left", padx=(0, 6))
        self.target_menu = ctk.CTkOptionMenu(lang_row, values=LANGUAGES, width=140)
        self.target_menu.set("English")
        self.target_menu.pack(side="left")

        self.input_box = ctk.CTkTextbox(self, wrap="word", height=150, font=("Segoe UI", 13))
        self.input_box.pack(fill="both", expand=True, padx=20, pady=(0, 8))

        translate_btn = ctk.CTkButton(self, text="Translate", command=self.translate)
        translate_btn.pack(pady=8)

        self.output_box = ctk.CTkTextbox(self, wrap="word", height=150, font=("Segoe UI", 13))
        self.output_box.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def translate(self):
        text = self.input_box.get("1.0", "end").strip()
        if not text:
            return
        target = self.target_menu.get()
        self.output_box.delete("1.0", "end")
        self.output_box.insert("end", "⏳ Translating...")
        threading.Thread(target=self._run, args=(text, target), daemon=True).start()

    def _run(self, text: str, target: str):
        prompt = f"Translate the following text to {target}. Only return the translation, nothing else:\n\n{text}"
        reply = self.engine.ask(prompt)
        self.after(0, self._show, reply)

    def _show(self, reply: str):
        self.output_box.delete("1.0", "end")
        self.output_box.insert("end", reply)