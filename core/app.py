import os
import customtkinter as ctk

from core.branding import save_icon_ico
from assistant.chat_ui import ChatPanel
from files.file_panel import FilesPanel
from office.office_panel import OfficePanel
from coding.coding_panel import CodingPanel
from voice.voice_panel import VoicePanel
from browser.browser_panel import BrowserPanel
from creative.creative_panel import CreativePanel
from media.media_panel import MediaPanel
from vision.vision_panel import VisionPanel
from video.video_panel import VideoPanel
from translation.translation_panel import TranslationPanel
from pdf.pdf_panel import PDFPanel
from notes.notes_panel import NotesPanel
from desktop.desktop_panel import DesktopPanel
from ocr.ocr_panel import OCRPanel
from calendar_tasks.calendar_panel import CalendarPanel
from mail.mail_panel import MailPanel
from automation.automation_panel import AutomationPanel
from agents.agents_panel import AgentsPanel
from security.security_panel import SecurityPanel

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

ACTIVE_COLOR = "#1f6fd6"
INACTIVE_COLOR = "transparent"


class NeurixOSApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Neurix OS — The Intelligence Behind Every Click")
        self.geometry("1150x700")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._set_window_icon()

        self.sidebar = ctk.CTkScrollableFrame(self, width=210, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="ns")

        logo = ctk.CTkLabel(self.sidebar, text="Neurix OS", font=("Segoe UI", 20, "bold"))
        logo.pack(pady=(24, 20))

        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        self.panels = {
            "assistant": ChatPanel(self.content),
            "files": FilesPanel(self.content),
            "office": OfficePanel(self.content),
            "coding": CodingPanel(self.content),
            "voice": VoicePanel(self.content),
            "browser": BrowserPanel(self.content),
            "creative": CreativePanel(self.content),
            "media": MediaPanel(self.content),
            "vision": VisionPanel(self.content),
            "video": VideoPanel(self.content),
            "translation": TranslationPanel(self.content),
            "pdf": PDFPanel(self.content),
            "notes": NotesPanel(self.content),
            "desktop": DesktopPanel(self.content),
            "ocr": OCRPanel(self.content),
            "calendar": CalendarPanel(self.content),
            "mail": MailPanel(self.content),
            "automation": AutomationPanel(self.content),
            "agents": AgentsPanel(self.content),
            "security": SecurityPanel(self.content),
        }

        labels = {
            "assistant": "🧠 AI Assistant",
            "files": "📁 File Intelligence",
            "office": "📄 Office Suite",
            "coding": "💻 Coding Studio",
            "voice": "🎙 Voice Control",
            "browser": "🌐 AI Browser",
            "creative": "🖼 Creative Studio",
            "media": "🎬 Media Studio",
            "vision": "📸 Screen Vision",
            "video": "🎥 Video Generation",
            "translation": "🌐 Translation",
            "pdf": "📄 PDF Intelligence",
            "notes": "📝 Notes & To-Do",
            "desktop": "🖥️ Desktop Control",
            "ocr": "🖼️ OCR",
            "calendar": "📅 Calendar & Tasks",
            "mail": "✉️ Email Assistant",
            "automation": "⚙️ Automation",
            "agents": "🤝 Multi-Agent",
            "security": "🔒 Security",
        }

        self.sidebar_buttons = {}
        for key, label in labels.items():
            btn = ctk.CTkButton(
                self.sidebar, text=label, anchor="w",
                fg_color=INACTIVE_COLOR, command=lambda k=key: self.show(k)
            )
            btn.pack(fill="x", padx=12, pady=4)
            self.sidebar_buttons[key] = btn

        self.show("assistant")

    def _set_window_icon(self):
        try:
            os.makedirs("config", exist_ok=True)
            ico_path = os.path.join("config", "icon.ico")
            if not os.path.exists(ico_path):
                save_icon_ico(ico_path)
            self.iconbitmap(ico_path)
        except Exception:
            pass  # icon is cosmetic — never block app startup over it

    def show(self, key):
        for panel in self.panels.values():
            panel.pack_forget()
        self.panels[key].pack(fill="both", expand=True)

        for k, btn in self.sidebar_buttons.items():
            btn.configure(fg_color=ACTIVE_COLOR if k == key else INACTIVE_COLOR)