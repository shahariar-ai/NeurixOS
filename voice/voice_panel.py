import threading
import customtkinter as ctk
import speech_recognition as sr
import pyttsx3

from assistant.engine import AIEngine


class VoicePanel(ctk.CTkFrame):
    """Push-to-talk voice control. Needs a working microphone on this machine —
    test it locally, it can't be verified without real audio hardware."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        self.engine = AIEngine()
        self.recognizer = sr.Recognizer()
        self.tts = pyttsx3.init()

        title = ctk.CTkLabel(self, text="🎙 Voice Control", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(30, 10))

        self.status = ctk.CTkLabel(self, text="Press the button to speak", font=("Segoe UI", 13))
        self.status.pack(pady=10)

        self.transcript = ctk.CTkTextbox(self, height=200, wrap="word", font=("Segoe UI", 13))
        self.transcript.pack(fill="both", expand=True, padx=20, pady=10)

        self.listen_btn = ctk.CTkButton(self, text="🎙 Start Listening", command=self.start_listening)
        self.listen_btn.pack(pady=20)

    def start_listening(self):
        self.listen_btn.configure(state="disabled")
        self.status.configure(text="Listening...")
        threading.Thread(target=self._listen_and_respond, daemon=True).start()

    def _listen_and_respond(self):
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=8, phrase_time_limit=10)
            text = self.recognizer.recognize_google(audio)
        except sr.WaitTimeoutError:
            self.after(0, self._finish, "⚠️ No speech detected (timeout).")
            return
        except sr.UnknownValueError:
            self.after(0, self._finish, "⚠️ Couldn't understand, please try again.")
            return
        except Exception as e:  # microphone / API errors
            self.after(0, self._finish, f"⚠️ Error: {e}")
            return

        reply = self.engine.ask(text)
        self.after(0, self._finish, f"You: {text}\n\nNeurix: {reply}")
        self.tts.say(reply)
        self.tts.runAndWait()

    def _finish(self, message: str):
        self.transcript.insert("end", message + "\n\n")
        self.status.configure(text="Press the button to speak")
        self.listen_btn.configure(state="normal")