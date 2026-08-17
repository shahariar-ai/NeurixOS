from dotenv import load_dotenv

from core.app import NeurixOSApp
from core.tray import setup_tray

if __name__ == "__main__":
    load_dotenv()
    app = NeurixOSApp()
    setup_tray(app)
    app.mainloop()