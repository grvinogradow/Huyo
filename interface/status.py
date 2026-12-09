
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QMainWindow, QLabel, QStatusBar, QSizePolicy
)


class StatusBar(QStatusBar):
    def __init__(self, window: QMainWindow):
        super().__init__(window)
        window.setStatusBar(self)
        self.sep = "|"

        self.columns = {
            "path": ElidedLabel("The folder is not selected"),
            "photos": QLabel("No photos"),
            "videos": QLabel("No videos")
        }

        for index, (key, widget) in enumerate(self.columns.items(), 1):
            self.addPermanentWidget(widget, stretch=1 if key == "path" else 0)

            if index < len(self.columns):
                self.addPermanentWidget(QLabel(self.sep))

    def set(self, column: str, value: str):
        if column in self.columns:
            self.columns.get(column).setText(value)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.columns["path"].setMaximumWidth(self.width() // 2)


class ElidedLabel(QLabel):
    def __init__(self, text=""):
        super().__init__()
        self.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred
        )
        self.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.setText(text)

    def setText(self, text):
        self.full_text = text
        self.setToolTip(text)
        self.update_text()

    def update_text(self):
        super().setText(
            self.fontMetrics().elidedText(
                self.full_text,
                Qt.TextElideMode.ElideMiddle,
                self.contentsRect().width()
            )
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_text()
