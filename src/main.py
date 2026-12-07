import os
import sys


def _is_gnome() -> bool:
    if not sys.platform.startswith("linux"):
        return False
    desktop = os.environ.get("XDG_CURRENT_DESKTOP", "") or os.environ.get(
        "DESKTOP_SESSION", ""
    )
    return "gnome" in desktop.lower()


if _is_gnome():
    os.environ.setdefault("QT_QPA_PLATFORMTHEME", "generic")

from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow
from ui.theme import apply_dark_theme


def main() -> None:
    app = QApplication(sys.argv)
    apply_dark_theme(app)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
