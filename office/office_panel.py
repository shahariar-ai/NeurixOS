import os
import customtkinter as ctk
from docx import Document
from openpyxl import Workbook

OUTPUT_DIR = os.path.join("data", "office_output")


class OfficePanel(ctk.CTkFrame):
    """Turn typed text into a Word document, or comma-separated lines into an Excel sheet."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        title = ctk.CTkLabel(self, text="📄 Office Suite", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(16, 10))

        hint = ctk.CTkLabel(
            self,
            text="Type any text for Word. For Excel, separate columns with commas per line.",
            font=("Segoe UI", 12), text_color="gray60",
        )
        hint.pack(pady=(0, 8))

        self.text_box = ctk.CTkTextbox(self, wrap="word", font=("Segoe UI", 13))
        self.text_box.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(pady=(0, 8))

        word_btn = ctk.CTkButton(btn_row, text="Save as Word", command=self.save_word)
        word_btn.pack(side="left", padx=8)

        excel_btn = ctk.CTkButton(btn_row, text="Save as Excel", command=self.save_excel)
        excel_btn.pack(side="left", padx=8)

        self.status = ctk.CTkLabel(self, text="", font=("Segoe UI", 12), text_color="gray60")
        self.status.pack(pady=(0, 12))

    def save_word(self):
        content = self.text_box.get("1.0", "end").strip()
        if not content:
            self.status.configure(text="⚠️ Please type something first.")
            return
        doc = Document()
        for line in content.split("\n"):
            doc.add_paragraph(line)
        path = os.path.join(OUTPUT_DIR, "neurix_document.docx")
        doc.save(path)
        self.status.configure(text=f"✅ Saved: {path}")

    def save_excel(self):
        content = self.text_box.get("1.0", "end").strip()
        if not content:
            self.status.configure(text="⚠️ Please type something first.")
            return
        wb = Workbook()
        ws = wb.active
        for row in content.split("\n"):
            ws.append(row.split(","))
        path = os.path.join(OUTPUT_DIR, "neurix_sheet.xlsx")
        wb.save(path)
        self.status.configure(text=f"✅ Saved: {path}")