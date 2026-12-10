
from collections.abc import Iterator
from collections import defaultdict
from time import perf_counter
import logging
from pathlib import Path

from PyQt6.QtCore import Qt, QStandardPaths
from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QMessageBox, QFileDialog,
    QProgressDialog, QApplication
)

from core.instances.file import File
from interface.menu import Menu
from interface.status import StatusBar
from interface.modules.filmstrip import Filmstrip, Item
from interface.modules.preview import Preview

from core.identity import Identity
from core.instances.directory import Directory


class Window(QMainWindow):
    def __init__(self, identity: Identity):
        super().__init__()
        self.directory = None
        self.recursive: bool = False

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
            self.load_directory(Directory(Path(directory)))

    def reload_directory(self):
        self.load_directory(self.directory)

    def load_directory(self, directory: Directory):
        start = perf_counter()
        count = {"image": 0, "video": 0}

        progress = QProgressDialog(
            "Loading directory...", "Cancel", 0, 0, self
        )
        progress.setWindowTitle("Loading")
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(0)
        progress.setFixedWidth(350)
        progress.show()

        QApplication.processEvents()

        try:
            if not directory.is_valid:
                raise ValueError(f"The selected directory is invalid: {directory.path}")
            logging.info(f"Loading folder {directory.path}")

            self.directory = directory
            self.preview.clear()
            self.filmstrip.content.clear()
            self.filmstrip.setUpdatesEnabled(False)

            for file in directory.files(
                only_media = True, recursive = self.recursive
            ):
                logging.debug(f"File: {file.path} ({file.mime})")

                self.filmstrip.add_item(file)
                count["image" if file.is_image else "video"] += 1

                if progress.wasCanceled():
                    break

                progress.setLabelText(
                    f"Loading directory...\nFound {sum(count.values())} files"
                )
                QApplication.processEvents()

            self.filter_content()
            self.filmstrip.setUpdatesEnabled(True)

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
        finally:
            logging.info(f"{directory.path}: Ready")

            self.menu.reload_directory.setDisabled(False)
            self.menu.load_recursive.setDisabled(False)
            self.menu.show_in_explorer.setDisabled(False)

            if self.directory:
                self.status.showMessage(
                    'Cancelled' if progress.wasCanceled() else
                    f"Found {sum(count.values())} files ({perf_counter() - start:.3f}s)"
                , msecs = 10000)
                self.status.set("path", str(self.directory.path.absolute()))
                self.status.set("photos", f"Photos: {count.get('image')}")
                self.status.set("videos", f"Videos: {count.get('video')}")

                progress.close()


    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
