import threading
import pystray
import keyboard

from core.branding import build_icon_image

HOTKEY = "ctrl+alt+n"


def setup_tray(app):
    def show_window():
        app.after(0, app.deiconify)
        app.after(0, app.lift)
        app.after(0, app.focus_force)

    def hide_window():
        app.after(0, app.withdraw)

    def toggle_window():
        if app.state() == "withdrawn":
            show_window()
        else:
            hide_window()

    def quit_app(icon, item):
        icon.stop()
        app.after(0, app.destroy)

    menu = pystray.Menu(
        pystray.MenuItem("Show Neurix OS", lambda icon, item: show_window(), default=True),
        pystray.MenuItem("Quit", quit_app),
    )
    icon = pystray.Icon("NeurixOS", build_icon_image(256), "Neurix OS", menu)

    keyboard.add_hotkey(HOTKEY, toggle_window)
    app.protocol("WM_DELETE_WINDOW", hide_window)

    threading.Thread(target=icon.run, daemon=True).start()
    return icon