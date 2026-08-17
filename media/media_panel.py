import os
import threading
import customtkinter as ctk
from tkinter import filedialog

OUTPUT_DIR = os.path.join("data", "media_output")


class MediaPanel(ctk.CTkFrame):
    """Basic media tools: show a video's length, and pull out its audio track.
    Needs moviepy + ffmpeg installed (see the extra install command) and a
    real video file to test with — verify this on your own machine."""

    def __init__(self, master):
        super().__init__(master, corner_radius=16)
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        title = ctk.CTkLabel(self, text="🎬 Media Studio", font=("Segoe UI", 20, "bold"))
        title.pack(pady=(20, 10))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=20)

        self.path_entry = ctk.CTkEntry(row, placeholder_text="Video file path")
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        browse_btn = ctk.CTkButton(row, text="Browse", width=90, command=self.browse)
        browse_btn.pack(side="left", padx=4)

        extract_btn = ctk.CTkButton(row, text="Extract Audio", width=120, command=self.extract_audio)
        extract_btn.pack(side="left")

        self.status = ctk.CTkLabel(self, text="", font=("Segoe UI", 12), text_color="gray60", wraplength=600)
        self.status.pack(pady=20)

    def browse(self):
        path = filedialog.askopenfilename(
            filetypes=[("Video files", "*.mp4 *.mov *.mkv *.avi")]
        )
        if path:
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, path)

    def extract_audio(self):
        video_path = self.path_entry.get().strip()
        if not video_path or not os.path.isfile(video_path):
            self.status.configure(text="⚠️ Please provide a valid video path.")
            return
        self.status.configure(text="⏳ Processing...")
        threading.Thread(target=self._process, args=(video_path,), daemon=True).start()

    def _process(self, video_path: str):
        try:
            from moviepy.editor import VideoFileClip  # imported lazily — heavy dependency

            clip = VideoFileClip(video_path)
            out_path = os.path.join(OUTPUT_DIR, "extracted_audio.mp3")
            clip.audio.write_audiofile(out_path)
            duration = round(clip.duration, 1)
            clip.close()
            self.after(0, lambda: self.status.configure(
                text=f"✅ Duration: {duration}s | Audio saved: {out_path}"
            ))
        except Exception as e:
            self.after(0, lambda: self.status.configure(text=f"⚠️ Error: {e}"))