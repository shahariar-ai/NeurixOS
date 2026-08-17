import ctypes
import os
import subprocess
import sys
import customtkinter as ctk
from tkinter import messagebox

COMMON_APPS = {
    "Notepad": "notepad.exe",
    "Calculator": "calc.exe",
    "File Explorer": "explorer.exe",
}


class DesktopPanel(ctk.CTkFrame):
    """Direct system control: lock, sleep, volume, and launching common apps.
    Shutdown/restart ask for confirmation first — these are irreversible.
    Windows-only for now; other platforms show a clear message instead of
    silently failing."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)

        title = ctk.CTkLabel(self, text="🖥️ Desktop Control", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(24, 16))

        power_row = ctk.CTkFrame(self, fg_color="transparent")
        power_row.pack(pady=8)
        ctk.CTkButton(power_row, text="🔒 Lock", width=110, command=self.lock).pack(side="left", padx=6)
        ctk.CTkButton(power_row, text="😴 Sleep", width=110, command=self.sleep).pack(side="left", padx=6)
        ctk.CTkButton(power_row, text="🔄 Restart", width=110, fg_color="#a04040", command=self.restart).pack(side="left", padx=6)
        ctk.CTkButton(power_row, text="⏻ Shutdown", width=110, fg_color="#a04040", command=self.shutdown).pack(side="left", padx=6)

        volume_row = ctk.CTkFrame(self, fg_color="transparent")
        volume_row.pack(pady=8)
        ctk.CTkButton(volume_row, text="🔊 Vol +", width=110, command=lambda: self.volume(1)).pack(side="left", padx=6)
        ctk.CTkButton(volume_row, text="🔉 Vol -", width=110, command=lambda: self.volume(-1)).pack(side="left", padx=6)
        ctk.CTkButton(volume_row, text="🔇 Mute", width=110, command=self.mute).pack(side="left", padx=6)

        apps_label = ctk.CTkLabel(self, text="Open App", font=("Segoe UI", 14, "bold"))
        apps_label.pack(pady=(20, 8))

        apps_row = ctk.CTkFrame(self, fg_color="transparent")
        apps_row.pack(pady=8)
        for name, exe in COMMON_APPS.items():
            ctk.CTkButton(apps_row, text=name, width=140, command=lambda e=exe: self.open_app(e)).pack(side="left", padx=6)

        self.status = ctk.CTkLabel(self, text="", font=("Segoe UI", 12), text_color="gray60")
        self.status.pack(pady=20)

    def lock(self):
        if sys.platform.startswith("win"):
            ctypes.windll.user32.LockWorkStation()
        else:
            self.status.configure(text="⚠️ Lock is only wired for Windows right now.")

    def sleep(self):
        if sys.platform.startswith("win"):
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        else:
            self.status.configure(text="⚠️ Sleep is only wired for Windows right now.")

    def restart(self):
        if messagebox.askyesno("Confirm", "Restart the computer now?"):
            if sys.platform.startswith("win"):
                os.system("shutdown /r /t 5")
                self.status.configure(text="Restarting in 5 seconds...")
            else:
                self.status.configure(text="⚠️ Only wired for Windows right now.")

    def shutdown(self):
        if messagebox.askyesno("Confirm", "Shut down the computer now?"):
            if sys.platform.startswith("win"):
                os.system("shutdown /s /t 5")
                self.status.configure(text="Shutting down in 5 seconds...")
            else:
                self.status.configure(text="⚠️ Only wired for Windows right now.")

    def volume(self, direction: int):
        if not sys.platform.startswith("win"):
            self.status.configure(text="⚠️ Volume control is only wired for Windows right now.")
            return
        key = 0xAF if direction > 0 else 0xAE
        ctypes.windll.user32.keybd_event(key, 0, 0, 0)
        ctypes.windll.user32.keybd_event(key, 0, 2, 0)

    def mute(self):
        if not sys.platform.startswith("win"):
            self.status.configure(text="⚠️ Mute is only wired for Windows right now.")
            return
        ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
        ctypes.windll.user32.keybd_event(0xAD, 0, 2, 0)

    def open_app(self, exe: str):
        try:
            subprocess.Popen(exe)
        except Exception as e:
            self.status.configure(text=f"⚠️ Couldn't open: {e}")