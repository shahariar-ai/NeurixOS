import threading
import webbrowser
import customtkinter as ctk

from assistant.engine import AIEngine


class BrowserPanel(ctk.CTkFrame):
    """Minimal AI browser: opens a URL or web search in the default browser,
    and can ask the AI to explain a topic before you go read more."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        self.engine = AIEngine()

        title = ctk.CTkLabel(self, text="🌐 AI Browser", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20)

        self.entry = ctk.CTkEntry(row, placeholder_text="Enter a URL or search query...")
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        open_btn = ctk.CTkButton(row, text="Open", width=90, command=self.open_query)
        open_btn.pack(side="left", padx=4)

        explain_btn = ctk.CTkButton(row, text="Explain with AI", width=120, command=self.explain)
        explain_btn.pack(side="left")

        self.output = ctk.CTkTextbox(self, wrap="word", font=("Segoe UI", 13))
        self.output.pack(fill="both", expand=True, padx=20, pady=16)

    def open_query(self):
        query = self.entry.get().strip()
        if not query:
            return
        if query.startswith("http://") or query.startswith("https://"):
            webbrowser.open(query)
        else:
            webbrowser.open(f"https://www.google.com/search?q={query}")

    def explain(self):
        topic = self.entry.get().strip()
        if not topic:
            return
        self.output.insert("end", f"⏳ Looking into '{topic}'...\n\n")
        threading.Thread(target=self._fetch_explanation, args=(topic,), daemon=True).start()

    def _fetch_explanation(self, topic: str):
        reply = self.engine.ask(f"Briefly explain: {topic}")
        self.after(0, lambda: self.output.insert("end", reply + "\n\n"))