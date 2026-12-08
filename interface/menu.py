
from pathlib import Path

from PyQt6.QtCore import pyqtSignal, QUrl
from PyQt6.QtGui import QAction, QKeySequence, QDesktopServices
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QMenuBar, QFileDialog, QMessageBox
)

from core.identity import Identity
from core.instances.directory import Directory

class Menu(QMenuBar):
    filter_images = pyqtSignal(bool)

    def __init__(self, window: QMainWindow):
        super().__init__(window)
        self.window = window
        self.identity: Identity = self.window.identity

        self.window.setMenuBar(self)
        self.setNativeMenuBar(True)

        self.File()
        self.Help()

    def about(self):
        QMessageBox.about(
            self,
            f"About {self.identity.APP_NAME}",

            f"<h2>{self.identity.APP_NAME}</h2>"
            f"<p>Version {QApplication.applicationVersion()}</p>"
            f"<p>© 2026 vinogradow</p>"
            "<p>Licensed under the MIT License</p>"
        )

    def File(self):
        menu = self.addMenu("File")

        open_directory = QAction("Open Folder…", self.window)
        open_directory.setShortcut(QKeySequence.StandardKey.Open)
        open_directory.triggered.connect(self.window.select_directory)

        self.filter_images_action = QAction("Show Only Images", self.window)
        self.filter_images_action.setCheckable(True)
        self.filter_images_action.setChecked(False)
        self.filter_images_action.toggled.connect(self.filter_images.emit)

        quit = QAction("Quit", self.window)
        quit.setShortcut(QKeySequence.StandardKey.Quit)
        quit.triggered.connect(self.window.close)

        menu.addAction(open_directory)
        menu.addAction(self.filter_images_action)
        menu.addSeparator()
        menu.addAction(quit)

    def Help(self):
        menu = self.addMenu("Help")

        github = QAction("View GitHub", self.window)
        github.setShortcut(QKeySequence("F1"))
        github.triggered.connect(
            lambda: QDesktopServices.openUrl(
                QUrl(self.window.identity.GITHUB_LINK)
            )
        )

        about = QAction(f"About {self.window.identity.APP_NAME}", self)
        about.setMenuRole(QAction.MenuRole.AboutRole)
        about.triggered.connect(self.about)

        menu.addAction(about)
        menu.addAction(github)
