import threading
import time
import schedule
import customtkinter as ctk


class AutomationPanel(ctk.CTkFrame):
    """Add simple time-based reminders. A background thread checks the
    schedule every second and logs when a reminder fires."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)

        title = ctk.CTkLabel(self, text="⚙️ Automation", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20)

        self.time_entry = ctk.CTkEntry(row, placeholder_text="HH:MM (24-hour format, e.g. 14:30)", width=200)
        self.time_entry.pack(side="left", padx=(0, 8))

        self.msg_entry = ctk.CTkEntry(row, placeholder_text="Reminder message")
        self.msg_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        add_btn = ctk.CTkButton(row, text="Add", width=80, command=self.add_reminder)
        add_btn.pack(side="left")

        self.log = ctk.CTkTextbox(self, wrap="word", font=("Segoe UI", 13))
        self.log.pack(fill="both", expand=True, padx=20, pady=16)

        self._running = True
        threading.Thread(target=self._run_scheduler, daemon=True).start()

    def add_reminder(self):
        at_time = self.time_entry.get().strip()
        message = self.msg_entry.get().strip()
        if not at_time or not message:
            return
        try:
            schedule.every().day.at(at_time).do(self._fire, message)
            self.log.insert("end", f"✅ Added: every day at {at_time} — \"{message}\"\n")
            self.time_entry.delete(0, "end")
            self.msg_entry.delete(0, "end")
        except schedule.ScheduleValueError:
            self.log.insert("end", "⚠️ Please use HH:MM format (e.g. 09:00).\n")

    def _fire(self, message: str):
        self.after(0, lambda: self.log.insert("end", f"🔔 Reminder: {message}\n"))

    def _run_scheduler(self):
        while self._running:
            schedule.run_pending()
            time.sleep(1)