import json
import os
import customtkinter as ctk

NOTES_FILE = os.path.join("data", "notes.json")


class NotesPanel(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        self.items = self._load()

        title = ctk.CTkLabel(self, text="📝 Notes & To-Do", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20)

        self.entry = ctk.CTkEntry(row, placeholder_text="New note or task...")
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self.add_item())

        add_btn = ctk.CTkButton(row, text="Add", width=80, command=self.add_item)
        add_btn.pack(side="left")

        self.list_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True, padx=20, pady=16)

        self._render()

    def _load(self):
        if os.path.exists(NOTES_FILE):
            try:
                with open(NOTES_FILE, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save(self):
        os.makedirs("data", exist_ok=True)
        with open(NOTES_FILE, "w", encoding="utf-8") as f:
            json.dump(self.items, f, ensure_ascii=False, indent=2)

    def add_item(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.items.append({"text": text, "done": False})
        self.entry.delete(0, "end")
        self._save()
        self._render()

    def toggle_item(self, index):
        self.items[index]["done"] = not self.items[index]["done"]
        self._save()
        self._render()

    def delete_item(self, index):
        del self.items[index]
        self._save()
        self._render()

    def _render(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        for i, item in enumerate(self.items):
            row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row.pack(fill="x", pady=3)

            check = ctk.CTkCheckBox(
                row, text=item["text"], command=lambda i=i: self.toggle_item(i)
            )
            check.pack(side="left", fill="x", expand=True)
            if item["done"]:
                check.select()

            del_btn = ctk.CTkButton(
                row, text="✕", width=30, fg_color="transparent",
                command=lambda i=i: self.delete_item(i)
            )
            del_btn.pack(side="right")