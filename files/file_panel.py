import os
import subprocess
import sys
import customtkinter as ctk


class FilesPanel(ctk.CTkFrame):
    """Search a folder recursively for files matching a keyword."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)

        title = ctk.CTkLabel(self, text="📁 File Intelligence", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(16, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=16)

        self.folder_entry = ctk.CTkEntry(row, placeholder_text="Folder path (e.g. D:\\Projects)")
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        browse_btn = ctk.CTkButton(row, text="Browse", width=80, command=self.browse)
        browse_btn.pack(side="left")

        row2 = ctk.CTkFrame(self, fg_color="transparent")
        row2.pack(fill="x", padx=16, pady=8)

        self.keyword_entry = ctk.CTkEntry(row2, placeholder_text="Keyword or extension to search (.pdf)")
        self.keyword_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        search_btn = ctk.CTkButton(row2, text="Search", width=80, command=self.search)
        search_btn.pack(side="left")

        self.results = ctk.CTkTextbox(self, wrap="none", font=("Consolas", 12))
        self.results.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        open_row = ctk.CTkFrame(self, fg_color="transparent")
        open_row.pack(fill="x", padx=16, pady=(0, 16))
        self.open_entry = ctk.CTkEntry(open_row, placeholder_text="Paste full file path to open")
        self.open_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        open_btn = ctk.CTkButton(open_row, text="Open", width=80, command=self.open_file)
        open_btn.pack(side="left")

    def browse(self):
        from tkinter import filedialog
        path = filedialog.askdirectory()
        if path:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, path)

    def search(self):
        folder = self.folder_entry.get().strip()
        keyword = self.keyword_entry.get().strip().lower()
        self.results.delete("1.0", "end")

        if not folder or not os.path.isdir(folder):
            self.results.insert("end", "⚠️ Please enter a valid folder path.\n")
            return

        count = 0
        for root, _dirs, files in os.walk(folder):
            for name in files:
                if keyword in name.lower():
                    full_path = os.path.join(root, name)
                    self.results.insert("end", f"{full_path}\n")
                    count += 1
                    if count >= 500:
                        self.results.insert("end", "... (500+ results, use a more specific keyword)\n")
                        return
        if count == 0:
            self.results.insert("end", "No results found.\n")

    def open_file(self):
        path = self.open_entry.get().strip()
        if not path or not os.path.isfile(path):
            return
        if sys.platform.startswith("win"):
            os.startfile(path)  # noqa: S606 - user-initiated open
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])