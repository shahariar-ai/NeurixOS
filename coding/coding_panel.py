import os
import re
import subprocess
import sys
import threading
import customtkinter as ctk

from assistant.chat_ui import ChatPanel

PROJECTS_DIR = os.path.join("data", "generated_projects")
FILE_BLOCK_RE = re.compile(r"###\s*([^\n`]+?)\s*\n```[a-zA-Z0-9]*\n(.*?)```", re.DOTALL)


class CodingPanel(ChatPanel):
    """Chat mechanics inherited from the assistant, but every chat message is
    framed as a coding request. Also adds a Project Builder: describe a small
    project and it gets generated as real files on disk."""

    def __init__(self, master):
        super().__init__(master, history_key="coding")
        os.makedirs(PROJECTS_DIR, exist_ok=True)

        builder_row = ctk.CTkFrame(self, fg_color="transparent")
        builder_row.pack(fill="x", padx=12, pady=(0, 8), before=self.history)

        self.project_entry = ctk.CTkEntry(
            builder_row,
            placeholder_text="Describe a small project to generate (e.g. 'a Python CLI todo app')",
        )
        self.project_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.build_btn = ctk.CTkButton(
            builder_row, text="🛠 Build Project", width=130, command=self.build_project
        )
        self.build_btn.pack(side="left")

    def send_message(self):
        message = self.entry.get().strip()
        if not message:
            return
        self.entry.delete(0, "end")
        self._append("You", message)
        self.send_btn.configure(state="disabled")

        framed = f"You are a coding assistant. Help with this request, include code: {message}"
        threading.Thread(target=self._get_reply, args=(framed,), daemon=True).start()

    def build_project(self):
        description = self.project_entry.get().strip()
        if not description:
            return
        self.build_btn.configure(state="disabled")
        self._append("You", f"[Build Project] {description}")
        threading.Thread(target=self._generate_project, args=(description,), daemon=True).start()

    def _generate_project(self, description: str):
        prompt = (
            "Generate a small, working software project for this request: "
            f"{description}\n\n"
            "Respond ONLY with one or more file blocks in this exact format, "
            "nothing else before or after:\n"
            "### relative/file/path.ext\n```\n<file content>\n```\n"
            "Keep it small (2-6 files max)."
        )
        reply = self.engine.ask(prompt, mode="online")
        files = FILE_BLOCK_RE.findall(reply)

        if not files:
            self.after(0, self._show_reply, "⚠️ Couldn't parse a project from the AI response. Try a simpler description.")
            self.after(0, lambda: self.build_btn.configure(state="normal"))
            return

        slug = re.sub(r"[^a-zA-Z0-9]+", "_", description.lower())[:40].strip("_") or "project"
        project_path = os.path.join(PROJECTS_DIR, slug)
        os.makedirs(project_path, exist_ok=True)

        written = []
        for rel_path, content in files:
            full_path = os.path.join(project_path, rel_path.strip())
            os.makedirs(os.path.dirname(full_path) or project_path, exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
            written.append(rel_path.strip())

        summary = f"✅ Project created at {project_path}\nFiles: " + ", ".join(written)
        self.after(0, self._show_reply, summary)
        self.after(0, lambda: self.build_btn.configure(state="normal"))
        self.after(0, lambda: self._open_folder(project_path))

    def _open_folder(self, path: str):
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception:
            pass