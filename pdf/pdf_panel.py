import threading
import customtkinter as ctk
from tkinter import filedialog
from PyPDF2 import PdfReader

from assistant.engine import AIEngine


class PDFPanel(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        self.engine = AIEngine()
        self._extracted_text = ""

        title = ctk.CTkLabel(self, text="📄 PDF Intelligence", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20)

        self.path_entry = ctk.CTkEntry(row, placeholder_text="PDF file path")
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        browse_btn = ctk.CTkButton(row, text="Browse", width=90, command=self.browse)
        browse_btn.pack(side="left", padx=4)

        load_btn = ctk.CTkButton(row, text="Load", width=80, command=self.load_pdf)
        load_btn.pack(side="left", padx=4)

        summarize_btn = ctk.CTkButton(row, text="Summarize", width=100, command=self.summarize)
        summarize_btn.pack(side="left")

        self.output = ctk.CTkTextbox(self, wrap="word", font=("Segoe UI", 13))
        self.output.pack(fill="both", expand=True, padx=20, pady=16)

    def browse(self):
        path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if path:
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, path)

    def load_pdf(self):
        path = self.path_entry.get().strip()
        if not path:
            return
        self.output.delete("1.0", "end")
        try:
            reader = PdfReader(path)
            text = ""
            for page in reader.pages:
                text += (page.extract_text() or "") + "\n"
            self._extracted_text = text.strip()
            preview = self._extracted_text[:3000]
            self.output.insert("end", preview if preview else "⚠️ No extractable text found (might be a scanned PDF).")
        except Exception as e:
            self.output.insert("end", f"⚠️ Error reading PDF: {e}")

    def summarize(self):
        if not self._extracted_text:
            self.output.insert("end", "\n\n⚠️ Load a PDF first.")
            return
        self.output.insert("end", "\n\n⏳ Summarizing...")
        threading.Thread(target=self._run_summary, daemon=True).start()

    def _run_summary(self):
        text = self._extracted_text[:8000]
        prompt = f"Summarize this document in a few clear paragraphs:\n\n{text}"
        reply = self.engine.ask(prompt)
        self.after(0, lambda: self.output.insert("end", f"\n\n--- Summary ---\n{reply}"))