
from PyQt6.QtWidgets import (
    QMainWindow, QLabel, QStatusBar
)

class StatusBar(QStatusBar):
    def __init__(self, window: QMainWindow):
        super().__init__(window)
        window.setStatusBar(self)
        self.sep = "|"

        self.columns = {
            "path": QLabel("The folder is not selected"),
            "photos": QLabel("No photos"),
            "videos": QLabel("No videos")
        }

        for index, widget in enumerate(self.columns.values(), 1):
            self.addPermanentWidget(widget)
            if not index == len(self.columns):
                self.addPermanentWidget(QLabel(self.sep))

    def set(self, column: str, value: str):
        if column in self.columns:
            self.columns.get(column).setText(value)
