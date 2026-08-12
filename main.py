import sys
from app.admin import ensure_admin
from app.gui import start_gui

if __name__ == "__main__":
    # The console window is hidden via the .pyw extension (or by a PyInstaller --noconsole build).
    # Any critical messages (UAC cancelled, errors) are shown via messagebox in the GUI instead.
    is_admin = ensure_admin()

    if not is_admin:
        # Console is hidden; we rely on the messagebox shown in elevate() if needed.
        pass

    start_gui()

# EA App Game Mover - Tkinter GUI ready
# Admin elevation + folder copy with progress + optional delete source
# Registry hook ready for later

