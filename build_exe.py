"""One-command build script: generates the .ico and runs PyInstaller to
produce a standalone Neurix OS .exe under dist/NeurixOS/.

Run with:  python build_exe.py
"""
import os
import subprocess
import sys

from core.branding import save_icon_ico


def main():
    os.makedirs("config", exist_ok=True)
    ico_path = os.path.join("config", "icon.ico")
    save_icon_ico(ico_path)
    print(f"✅ Icon generated at {ico_path}")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--windowed",
        "--name", "NeurixOS",
        "--icon", ico_path,
        "--collect-all", "customtkinter",
        "--collect-all", "pystray",
        "main.py",
    ]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print("\n✅ Build complete — see dist/NeurixOS/NeurixOS.exe")


if __name__ == "__main__":
    main()