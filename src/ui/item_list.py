from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from core.models import ItemInfo

from .consts import SP_MD, SP_SM
from .icons import load_icon


def _wrapped_label(text: str) -> QLabel:
    """QLabel que hace salto de línea al llegar al borde de la tarjeta."""
    label = QLabel(text)
    label.setWordWrap(True)
    policy = label.sizePolicy()
    policy.setHorizontalPolicy(QSizePolicy.Ignored)
    label.setSizePolicy(policy)
    return label


class ItemList(QScrollArea):
    item_clicked = Signal(object)

    def __init__(self, icon_name: str, parent=None):
        super().__init__(parent)
        self._icon = load_icon(icon_name)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        container = QWidget()
        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(0, 0, SP_SM, 0)
        self._layout.setSpacing(SP_SM * 2)
        self._layout.addStretch(1)
        self.setWidget(container)

    def set_items(self, items: list[ItemInfo]) -> None:
        while self._layout.count() > 1:
            w = self._layout.takeAt(0).widget()
            if w is not None:
                w.deleteLater()
        for i, item in enumerate(items):
            self._layout.insertWidget(i, self._card(item))

    def _card(self, item: ItemInfo) -> QFrame:
        card = QFrame()
        card.setFrameShape(QFrame.StyledPanel)
        grid = QGridLayout(card)
        grid.setContentsMargins(SP_MD, SP_MD, SP_MD, SP_MD)
        grid.setColumnStretch(0, 1)
        title = _wrapped_label(item.title)
        f = title.font()
        f.setBold(True)
        title.setFont(f)
        artists = "; ".join(item.artists)
        sub = _wrapped_label(f"{item.album} - {artists}")
        f = sub.font()
        f.setItalic(True)
        f.setPointSizeF(max(f.pointSizeF() - 1, 6))
        sub.setFont(f)
        sub.setStyleSheet("color: #9a9a9a;")
        btn = QPushButton()
        btn.setIcon(self._icon)
        btn.setIconSize(QSize(16, 16))
        btn.setFixedWidth(40)
        btn.clicked.connect(lambda _=False, i=item: self.item_clicked.emit(i))
        grid.addWidget(title, 0, 0)
        grid.addWidget(sub, 1, 0)
        grid.addWidget(btn, 0, 1, 2, 1, Qt.AlignRight | Qt.AlignVCenter)
        return card
