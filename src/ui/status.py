from PySide6.QtWidgets import QHBoxLayout, QLabel, QProgressBar, QWidget

from .consts import SP_MD


class DownloadStatus(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.label = QLabel("Ready")
        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setFixedWidth(320)
        row = QHBoxLayout(self)
        row.setContentsMargins(SP_MD, 2, SP_MD, 2)
        row.setSpacing(SP_MD)
        row.addWidget(self.label, 1)
        row.addWidget(self.bar)

    def set_progress(self, percent: int, text: str) -> None:
        self.bar.setValue(percent)
        self.label.setText(text)

    def set_done(self, text: str) -> None:
        self.bar.setValue(100)
        self.label.setText(text)

    def reset(self) -> None:
        self.bar.setValue(0)
        self.label.setText("Ready")
