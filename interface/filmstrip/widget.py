
import logging

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QWidget, QScrollArea, QMenu

from interface.filmstrip.item import Item
from interface.filmstrip.content import Content
from core.instances.file import File


class Filmstrip(QScrollArea):
    selected = pyqtSignal(File)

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

            Item {
                background-color: palette(alternate-base);
                color: palette(text);
                font-size: 11px;
            }

            Item:hover {
                background-color: palette(midlight);
            }

            Item[highlighted="true"] {
                background-color: palette(highlight);
            }
        """)

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sheight = 4 + self.horizontalScrollBar().sizeHint().height()

        self.setFixedHeight(72 + sheight)

        self.content = Content(self.w)

    def add_item(self, file: File) -> Item:
        try:
            item = Item(file = file)
            item.clicked.connect(self.on_item_click)
            item.selected.connect(self.on_item_select)

            self.content.add(item)
            return item
        except Exception as error:
            self.parent.exception(
                exc = error, message = "Cannot prepare the filmstrip",
                popup_exc_show = True, crash = True
            )

    def on_item_click(self, item: Item):
        for i in self.findChildren(Item):
            i.highlight(False)
        item.highlight()
        self.selected.emit(item.file)
        logging.debug(f"File selected: {item.file.path}")

    def on_item_select(self, item: Item):
        menu = QMenu(self)

        menu.addAction("Open", item.file.open)
        menu.addAction("Show in Explorer", item.file.in_explorer)
        menu.addSeparator()
        menu.addAction("Select", lambda: self.on_item_click(item))

        menu.exec(QCursor.pos())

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
