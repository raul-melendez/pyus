from pathlib import Path

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPalette, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication

ICON_DIR = Path(__file__).parent / "assets" / "icons"


def _render(svg: str, color: str, px: int) -> QPixmap:
    data = QByteArray(svg.replace("currentColor", color).encode("utf-8"))
    renderer = QSvgRenderer(data)
    pm = QPixmap(px, px)
    pm.fill(Qt.transparent)
    painter = QPainter(pm)
    renderer.render(painter)
    painter.end()
    return pm


def load_icon(name: str, px: int = 64) -> QIcon:
    svg = (ICON_DIR / f"{name}.svg").read_text(encoding="utf-8")
    pal = QApplication.palette()
    normal = pal.color(QPalette.Normal, QPalette.ButtonText).name()
    disabled = pal.color(QPalette.Disabled, QPalette.ButtonText).name()
    icon = QIcon()
    icon.addPixmap(_render(svg, normal, px), QIcon.Normal)
    icon.addPixmap(_render(svg, disabled, px), QIcon.Disabled)
    return icon
