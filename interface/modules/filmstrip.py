
from __future__ import annotations
import logging
from collections.abc import Iterator

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QScrollArea, QLabel

from core.instances.file import File


class Filmstrip(QScrollArea):
    file_selected = pyqtSignal(File)

    def __init__(self, parent: QWidget):
        super().__init__()

        self.parent = parent
        self.w = QWidget()
        self.w.setObjectName("filmstripContent")

        self.setWidget(self.w)
        self.setWidgetResizable(True)

        self.setStyleSheet("""
            QScrollArea {
                background: none;
                border: none;
            }

            QWidget#filmstripContent {
                background-color: none;
            }
        """)

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sheight = 4 + self.horizontalScrollBar().sizeHint().height()

        self.setFixedHeight(72 + sheight)

        self.content = Content(self.w)

    def add_item(self, file: File):
        try:
            item = Item(file = file)
            item.mousePressEvent = ( lambda event, item=item: self.on_item_click(item) )
            self.content.add(item)
        except Exception as error:
            self.parent.exception(
                exc = error, message = "Cannot prepare the filmstrip",
                popup_exc_show = True, crash = True
            )

    def on_item_click(self, item: Item):
        for i in self.findChildren(Item):
            i.highlight(False)
        item.highlight()
        self.file_selected.emit(item.file)
        logging.debug(f"File selected: {item.file.path}")

    def filter(self, photos: bool = False, videos: bool = False):
        layout = self.content.layout()

        for i in range(layout.count()):
            widget = layout.itemAt(i).widget()

            if widget is None:
                continue

            file: File = widget.file
            if file.is_image:
                widget.setVisible(photos)
            elif file.is_video:
                widget.setVisible(videos)

        logging.info(f"Filtered: Photo {photos}, Video {videos}")


class Content(QHBoxLayout):
    def __init__(self, parent: QWidget):
        super().__init__()

        self.parent = parent
        self.parent.setLayout(self)

        self.setSpacing(2)
        self.setContentsMargins(0, 0, 0, 0)
        self.setAlignment(Qt.AlignmentFlag.AlignLeft)

        self.addStretch()

    def clear(self):
        while self.count():
            item = self.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()

    def add(self, item: Item):
        self.addWidget(item)

class Item(QLabel):
    def __init__(self, file: File):
        super().__init__()

        self.file = file
        self.p = QPixmap(str(self.file.path))

        self.setFixedSize(96, 72)

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(self.file.name)

        self.setStyleSheet(f"""
            QLabel {{
                background-color: palette(alternate-base);
                color: palette(text);
                font-size: 11px;
            }}

            QLabel:hover {{
                background-color: palette(midlight);
            }}

            QLabel[highlighted="true"] {{
                background-color: palette(highlight);
            }}
        """)

        if self.p.isNull():
            self.setWordWrap(True)
            self.setText(self.file.name)
        else:
            self.setPixmap(
                self.p.scaled(
                    self.width() - 10,
                    self.height() - 10,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

    def highlight(self, state=True):
        self.setProperty("highlighted", state)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()
