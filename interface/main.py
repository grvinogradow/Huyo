
import logging
from pathlib import Path

from PyQt6.QtCore import QStandardPaths
from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QMessageBox, QFileDialog
)

from interface.menu import Menu
from interface.status import StatusBar
from interface.modules.filmstrip import Filmstrip
from interface.modules.preview import Preview

from core.identity import Identity
from core.instances.directory import Directory


class Window(QMainWindow):
    def __init__(self, identity: Identity):
        super().__init__()
        self.directory = None

        self.identity = identity
        self.menu = Menu(self)
        self.status = StatusBar(self)

        self.setMenuBar(self.menu)


    def initialize(self) -> None:
        self.setWindowTitle(self.identity.APP_NAME)

        self.resize(1100, 700)
        self.setMinimumSize(640, 480)
        self.setContentsMargins(10, 5, 10, 5)

        central = QWidget()
        main_layout = QVBoxLayout(central)

        #  Instances

        # preview
        self.preview = Preview(self)

        # filmstrip
        self.filmstrip = Filmstrip(self)
        self.filmstrip.file_selected.connect(self.preview.set)

        #  Getting Ready

        self.menu.filter_content.connect(self.filter_content)

        main_layout.addWidget(self.preview)
        main_layout.addWidget(self.filmstrip)
        self.setCentralWidget(central)

        ### DEBUG
        # self.open_directory(Directory(user_pictures_path()))

    def filter_content(self):
        self.filmstrip.filter(
            photos = self.menu.filter_images.isChecked(),
            videos = self.menu.filter_videos.isChecked()
        )

    def toggle_filmstrip(self):
        self.filmstrip.setVisible(not self.filmstrip.isVisible())

    def exception(
        self, exc: Exception, message: str, popup_exc_show: bool = False, crash: bool = False
    ):
        logging.exception(f"{message} > {exc}")
        QMessageBox.critical(
            None, f"{self.identity.APP_NAME} Diagnostics",
            f"{message}" + (f"\n\nException: {exc}" if popup_exc_show else "")
        )

        if crash:
            raise exc

    def select_directory(self):
        directory = QFileDialog.getExistingDirectory(
            self, "Open Folder", directory = QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.PicturesLocation
            ),
            options=QFileDialog.Option(0)
        )

        if directory:
            self.open_directory(Directory(Path(directory)))

    def reload_directory(self):
        self.open_directory(self.directory)

    def open_directory(self, directory: Directory):
        try:
            if not directory.is_valid:
                raise ValueError(f"The selected directory is invalid: {directory.path}")

            logging.info(f"Loading folder {directory.path}")

            media = list(directory.media)
            self.directory = directory

            logging.info(
                f"Loaded {len(media)} mediafiles: {",".join([str(file.path) for file in media])}"
            )

            self.preview.clear()
            self.filmstrip.prepare(media)
            self.filter_content()

            self.menu.reload_directory.setDisabled(False)
            self.menu.show_in_explorer.setDisabled(False)

            logging.info(f"{directory.path}: Ready")
            self.status.showMessage(f"Loaded {len(media)} files")

            self.status.set("path", str(self.directory.path.absolute()))
            self.status.set("photos", f"Photos: {len([i for i in media if i.is_image])}")
            self.status.set("videos", f"Videos: {len([i for i in media if i.is_video])}")
        except ValueError as error:
            self.exception(
                exc = error, message = f'«{directory.path}» is not a valid directory and cannot be opened',
                popup_exc_show = False, crash = False
            )
        except Exception as error:
            self.exception(
                exc = error, message = f'Cannot open the «{directory.path}»',
                popup_exc_show = True, crash = True
            )


    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
