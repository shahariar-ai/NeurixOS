import json
import os
import threading
import time
from datetime import datetime
import customtkinter as ctk

TASKS_FILE = os.path.join("data", "calendar_tasks.json")


class CalendarPanel(ctk.CTkFrame):
    """Date+time tasks (not just daily-recurring like Automation). Stored
    locally; a background thread checks every 30s and logs when one is due
    while the app is running."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        self.tasks = self._load()
        self._notified = set()

        title = ctk.CTkLabel(self, text="📅 Calendar & Tasks", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20)

        self.date_entry = ctk.CTkEntry(row, placeholder_text="YYYY-MM-DD HH:MM", width=160)
        self.date_entry.pack(side="left", padx=(0, 8))

        self.task_entry = ctk.CTkEntry(row, placeholder_text="Task description")
        self.task_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        add_btn = ctk.CTkButton(row, text="Add", width=80, command=self.add_task)
        add_btn.pack(side="left")

        self.list_frame = ctk.CTkScrollableFrame(self, fg_color="transparent", height=200)
        self.list_frame.pack(fill="both", expand=True, padx=20, pady=(12, 8))

        self.log = ctk.CTkTextbox(self, wrap="word", font=("Segoe UI", 12), height=100)
        self.log.pack(fill="x", padx=20, pady=(0, 16))

        self._render()
        threading.Thread(target=self._watch, daemon=True).start()

    def _load(self):
        if os.path.exists(TASKS_FILE):
            try:
                with open(TASKS_FILE, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save(self):
        os.makedirs("data", exist_ok=True)
        with open(TASKS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)

    def add_task(self):
        when = self.date_entry.get().strip()
        text = self.task_entry.get().strip()
        if not when or not text:
            return
        try:
            datetime.strptime(when, "%Y-%m-%d %H:%M")
        except ValueError:
            self.log.insert("end", "⚠️ Use format YYYY-MM-DD HH:MM (e.g. 2026-08-10 14:30)\n")
            return
        self.tasks.append({"when": when, "text": text, "done": False})
        self.tasks.sort(key=lambda t: t["when"])
        self.date_entry.delete(0, "end")
        self.task_entry.delete(0, "end")
        self._save()
        self._render()

    def toggle_task(self, index):
        self.tasks[index]["done"] = not self.tasks[index]["done"]
        self._save()
        self._render()

    def delete_task(self, index):
        del self.tasks[index]
        self._save()
        self._render()

    def _render(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        for i, task in enumerate(self.tasks):
            row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row.pack(fill="x", pady=3)
            check = ctk.CTkCheckBox(
                row, text=f"{task['when']} — {task['text']}",
                command=lambda i=i: self.toggle_task(i),
            )
            check.pack(side="left", fill="x", expand=True)
            if task["done"]:
                check.select()
            del_btn = ctk.CTkButton(
                row, text="✕", width=30, fg_color="transparent",
                command=lambda i=i: self.delete_task(i),
            )
            del_btn.pack(side="right")

    def _watch(self):
        while True:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            for i, task in enumerate(self.tasks):
                if not task["done"] and task["when"] == now and i not in self._notified:
                    self._notified.add(i)
                    self.after(0, lambda t=task: self.log.insert("end", f"🔔 Due now: {t['text']}\n"))
            time.sleep(30)