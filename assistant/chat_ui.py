import json
import os
import threading
import customtkinter as ctk

from assistant.engine import AIEngine

HISTORY_DIR = os.path.join("data", "chat_history")


class ChatPanel(ctk.CTkFrame):
    """A self-contained chat panel: mode switch + history box + input + send.
    Conversation is saved to disk (per history_key) and reloaded on restart."""

    def __init__(self, master, history_key: str = "assistant"):
        super().__init__(master, corner_radius=16)
        self.engine = AIEngine()
        self.mode = "auto"
        self._history_path = os.path.join(HISTORY_DIR, f"{history_key}.json")
        self._messages = self._load_history()

        mode_row = ctk.CTkFrame(self, fg_color="transparent")
        mode_row.pack(fill="x", padx=12, pady=(12, 4))

        ctk.CTkLabel(mode_row, text="Mode:", font=("Segoe UI", 12)).pack(side="left", padx=(0, 6))
        self.mode_menu = ctk.CTkOptionMenu(
            mode_row, values=["Auto", "Offline", "Online"], width=110,
            command=self._on_mode_change,
        )
        self.mode_menu.set("Auto")
        self.mode_menu.pack(side="left")

        clear_btn = ctk.CTkButton(mode_row, text="Clear History", width=110, command=self.clear_history)
        clear_btn.pack(side="right")

        self.history = ctk.CTkTextbox(self, wrap="word", font=("Segoe UI", 13))
        self.history.pack(fill="both", expand=True, padx=12, pady=(6, 6))
        self.history.configure(state="disabled")

        input_row = ctk.CTkFrame(self, fg_color="transparent")
        input_row.pack(fill="x", padx=12, pady=(0, 12))

        self.entry = ctk.CTkEntry(input_row, placeholder_text="Ask Neurix anything...")
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self.send_message())

        self.send_btn = ctk.CTkButton(input_row, text="Send", width=80, command=self.send_message)
        self.send_btn.pack(side="right")

        self._replay_history()

    def _on_mode_change(self, value: str):
        self.mode = value.lower()

    def _load_history(self):
        if os.path.exists(self._history_path):
            try:
                with open(self._history_path, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_history(self):
        os.makedirs(HISTORY_DIR, exist_ok=True)
        with open(self._history_path, "w", encoding="utf-8") as f:
            json.dump(self._messages, f, ensure_ascii=False, indent=2)

    def clear_history(self):
        self._messages = []
        self._save_history()
        self.history.configure(state="normal")
        self.history.delete("1.0", "end")
        self.history.configure(state="disabled")

    def _replay_history(self):
        for msg in self._messages:
            self._append(msg["sender"], msg["text"], save=False)

    def _append(self, sender: str, text: str, save: bool = True):
        self.history.configure(state="normal")
        self.history.insert("end", f"{sender}: {text}\n\n")
        self.history.configure(state="disabled")
        self.history.see("end")
        if save:
            self._messages.append({"sender": sender, "text": text})
            self._save_history()

    def send_message(self):
        message = self.entry.get().strip()
        if not message:
            return
        self.entry.delete(0, "end")
        self._append("You", message)
        self.send_btn.configure(state="disabled")
        threading.Thread(target=self._get_reply, args=(message,), daemon=True).start()

    def _get_reply(self, message: str):
        reply = self.engine.ask(message, mode=self.mode)
        self.after(0, self._show_reply, reply)

    def _show_reply(self, reply: str):
        self._append("Neurix", reply)
        self.send_btn.configure(state="normal")