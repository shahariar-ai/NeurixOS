import os
import customtkinter as ctk
from cryptography.fernet import Fernet, InvalidToken

LICENSE_FILE = os.path.join("config", "license.key")
SECRET_FILE = os.path.join("config", "secret.key")


class SecurityPanel(ctk.CTkFrame):
    """Simple local license-key demo: generates an encrypted key file and
    verifies it. This is a starting pattern, not a real anti-piracy system —
    a production license check needs a server, which comes later (see the
    admin-panel approach already used in the Auralis AI project)."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)

        title = ctk.CTkLabel(self, text="🔒 Security", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(24, 10))

        gen_btn = ctk.CTkButton(self, text="Generate Demo License", command=self.generate_license)
        gen_btn.pack(pady=8)

        check_btn = ctk.CTkButton(self, text="Check License Status", command=self.check_license)
        check_btn.pack(pady=8)

        self.status = ctk.CTkLabel(self, text="", font=("Segoe UI", 13), text_color="gray60")
        self.status.pack(pady=20)

    def generate_license(self):
        os.makedirs("config", exist_ok=True)
        key = Fernet.generate_key()
        with open(SECRET_FILE, "wb") as f:
            f.write(key)
        fernet = Fernet(key)
        token = fernet.encrypt(b"NEURIX-DEMO-LICENSE-VALID")
        with open(LICENSE_FILE, "wb") as f:
            f.write(token)
        self.status.configure(text="✅ Demo license generated (config/license.key)")

    def check_license(self):
        if not (os.path.exists(LICENSE_FILE) and os.path.exists(SECRET_FILE)):
            self.status.configure(text="⚠️ No license found — generate one first.")
            return
        try:
            with open(SECRET_FILE, "rb") as f:
                key = f.read()
            with open(LICENSE_FILE, "rb") as f:
                token = f.read()
            fernet = Fernet(key)
            value = fernet.decrypt(token).decode()
            self.status.configure(text=f"✅ License valid: {value}")
        except InvalidToken:
            self.status.configure(text="❌ License invalid or corrupted.")