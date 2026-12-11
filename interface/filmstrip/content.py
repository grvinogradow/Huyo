
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QCursor
from PyQt6.QtCore import QPoint
from PyQt6.QtGui import QPainter, QColor, QPolygon
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QScrollArea, QLabel, QMenu

from interface.filmstrip.item import Item
from core.instances.file import File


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

