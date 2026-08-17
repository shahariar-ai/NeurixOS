import customtkinter as ctk

AGENTS = [
    ("Sales AI (SalesPilot AI)", "omnichannel sales assistant"),
    ("Health AI (VitaCore AI)", "multilingual healthcare copilot"),
    ("Education AI (Shahariar Tutor)", "Socratic tutor + quiz generator"),
    ("Customer Support AI (Sohayak AI)", "e-commerce chat/order automation"),
    ("Office AI", "documents, email, scheduling"),
]


class AgentsPanel(ctk.CTkFrame):
    """This isn't fake-functional yet — it's an honest directory of the other
    FutureTech.ai agent projects that Neurix OS is meant to eventually plug
    into. Real integration (calling each agent's API from here) comes later,
    once each agent itself has a callable API."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)

        title = ctk.CTkLabel(self, text="🤝 Multi-Agent Ecosystem", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(24, 4))

        note = ctk.CTkLabel(
            self,
            text="FutureTech.ai's other agents will connect here in future",
            font=("Segoe UI", 12), text_color="gray60",
        )
        note.pack(pady=(0, 20))

        for name, desc in AGENTS:
            row = ctk.CTkFrame(self, corner_radius=10)
            row.pack(fill="x", padx=30, pady=6)
            ctk.CTkLabel(row, text=name, font=("Segoe UI", 14, "bold")).pack(
                anchor="w", padx=14, pady=(8, 0)
            )
            ctk.CTkLabel(row, text=desc, font=("Segoe UI", 12), text_color="gray60").pack(
                anchor="w", padx=14, pady=(0, 8)
            )