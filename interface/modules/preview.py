
import logging

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QPainter
from PyQt6.QtWidgets import (
    QLabel, QSizePolicy, QWidget, QVBoxLayout, QGraphicsOpacityEffect
)

from core.instances.file import File


class Preview(QWidget):
    def __init__(self, parent: QWidget):
        super().__init__()
        self.parent = parent
        self.file = None

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(8)
        self.layout.setContentsMargins(0, 0, 0, 0)

        self.content = Content()
        self.header = Header()
        self.tools = Tools()

        self.tools.hide() # – not ready yet

        self.layout.addWidget(self.header)
        self.layout.addWidget(self.content)
        self.layout.addWidget(self.tools)

    def set(self, file: File | None):
        logging.info(f"Set file: {file}")
        self.file = file
        self.reload()

    def clear(self):
        logging.info("Preview cleared")
        self.set(None)
        self.reload()

    def reload(self):
        try:
            if not self.file:
                self.content.setText("No file to preview")
                self.header.setText("")
                return

            pixmap = QPixmap(str(self.file.path))
            if pixmap.isNull():
                self.content.setText(self.file.name)
                self.header.setText("This file is not supported by Huyo")
                return

            self.header.setText(self.file.name)

            self.content.setPixmap(
                pixmap.scaled(
                    self.content.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )
        except Exception as error:
            self.parent.exception(
                exc = error, message = 'Cannot preview the media',
                popup_exc_show = True, crash = True
            )
        logging.info(f"Preview has just been reloaded. File: {self.file.path}")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reload()


class Content(QLabel):
    def __init__(self):
        super().__init__()

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Ignored
        )

        self.setStyleSheet("background-color: palette(alternate-base); border-radius: 4px;")


class Header(QLabel):
    def __init__(self):
        super().__init__()

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Fixed
        )

        effect = QGraphicsOpacityEffect(self)
        effect.setOpacity(0.5)
        self.setGraphicsEffect(effect)

        self.setStyleSheet("font-size: 14px; color: palette(window-text)")

    def paintEvent(self, event):
        painter = QPainter(self)
        rect = self.contentsRect()

        text = self.fontMetrics().elidedText(
            self.text(),
            Qt.TextElideMode.ElideRight,
            rect.width()
        )

        painter.drawText(rect, self.alignment(), text)


class Tools(QLabel):
    def __init__(self):
        super().__init__()
