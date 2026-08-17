import email as email_lib
import imaplib
import os
import smtplib
import threading
from email.mime.text import MIMEText
import customtkinter as ctk

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")


class MailPanel(ctk.CTkFrame):
    """Gmail via App Password (no OAuth) — check recent inbox subjects and
    send a plain email. Needs a Gmail App Password (Google Account > Security
    > 2-Step Verification > App Passwords), not your normal password."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)

        title = ctk.CTkLabel(self, text="✉️ Email Assistant", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        if not (EMAIL_ADDRESS and EMAIL_APP_PASSWORD):
            warn = ctk.CTkLabel(
                self,
                text="⚠️ Add EMAIL_ADDRESS and EMAIL_APP_PASSWORD to .env to use this.",
                text_color="orange",
            )
            warn.pack(pady=8)

        check_btn = ctk.CTkButton(self, text="📥 Check Inbox (last 10)", command=self.check_inbox)
        check_btn.pack(pady=8)

        self.inbox_box = ctk.CTkTextbox(self, wrap="word", height=150, font=("Segoe UI", 12))
        self.inbox_box.pack(fill="x", padx=20, pady=(0, 16))

        send_title = ctk.CTkLabel(self, text="Send an Email", font=("Segoe UI", 14, "bold"))
        send_title.pack(pady=(0, 8))

        self.to_entry = ctk.CTkEntry(self, placeholder_text="To: recipient@example.com")
        self.to_entry.pack(fill="x", padx=20, pady=4)

        self.subject_entry = ctk.CTkEntry(self, placeholder_text="Subject")
        self.subject_entry.pack(fill="x", padx=20, pady=4)

        self.body_box = ctk.CTkTextbox(self, wrap="word", height=100, font=("Segoe UI", 12))
        self.body_box.pack(fill="x", padx=20, pady=4)

        send_btn = ctk.CTkButton(self, text="Send", command=self.send_email)
        send_btn.pack(pady=12)

        self.status = ctk.CTkLabel(self, text="", font=("Segoe UI", 12), text_color="gray60")
        self.status.pack(pady=(0, 16))

    def check_inbox(self):
        if not (EMAIL_ADDRESS and EMAIL_APP_PASSWORD):
            return
        self.inbox_box.delete("1.0", "end")
        self.inbox_box.insert("end", "⏳ Checking...\n")
        threading.Thread(target=self._fetch_inbox, daemon=True).start()

    def _fetch_inbox(self):
        try:
            imap = imaplib.IMAP4_SSL("imap.gmail.com")
            imap.login(EMAIL_ADDRESS, EMAIL_APP_PASSWORD)
            imap.select("INBOX")
            _status, data = imap.search(None, "ALL")
            ids = data[0].split()[-10:]
            lines = []
            for msg_id in reversed(ids):
                _s, msg_data = imap.fetch(msg_id, "(RFC822)")
                msg = email_lib.message_from_bytes(msg_data[0][1])
                lines.append(f"{msg.get('From', '?')} — {msg.get('Subject', '(no subject)')}")
            imap.logout()
            result = "\n".join(lines) if lines else "No emails found."
        except Exception as e:
            result = f"⚠️ Error: {e}"
        self.after(0, lambda: self._show_inbox(result))

    def _show_inbox(self, text: str):
        self.inbox_box.delete("1.0", "end")
        self.inbox_box.insert("end", text)

    def send_email(self):
        if not (EMAIL_ADDRESS and EMAIL_APP_PASSWORD):
            return
        to = self.to_entry.get().strip()
        subject = self.subject_entry.get().strip()
        body = self.body_box.get("1.0", "end").strip()
        if not (to and subject and body):
            self.status.configure(text="⚠️ Fill in To, Subject, and Body.")
            return
        self.status.configure(text="⏳ Sending...")
        threading.Thread(target=self._send, args=(to, subject, body), daemon=True).start()

    def _send(self, to: str, subject: str, body: str):
        try:
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"] = EMAIL_ADDRESS
            msg["To"] = to
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(EMAIL_ADDRESS, EMAIL_APP_PASSWORD)
                server.send_message(msg)
            result = "✅ Sent."
        except Exception as e:
            result = f"⚠️ Error: {e}"
        self.after(0, lambda: self.status.configure(text=result))