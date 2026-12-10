
import pytest
from pathlib import Path

from PyQt6.QtWidgets import QWidget

from interface.modules.filmstrip import Filmstrip, Item
from core.instances.directory import Directory
from core.instances.file import File


@pytest.fixture
def media():
    directory = Directory(Path("tests", "samples"))
    return list(directory.files(True))

@pytest.fixture
def filmstrip(qtbot):
    parent = QWidget()
    qtbot.addWidget(parent)
    return Filmstrip(parent = parent)

def test_preparing(filmstrip, media):
    assert len(media)

    assert len(filmstrip.findChildren(Item)) == 0

    for item in media:
        filmstrip.add_item(item)
    children = filmstrip.findChildren(Item)

    assert len(media) == len(children)
    assert len([item.file for item in children if isinstance(item.file, File)]) == len(media)
    assert isinstance(next((
        item for item in children if item.file.path == media[0].path
    ), None), Item)

def test_filtering(filmstrip, media):
    assert len(media)
    for item in media:
        filmstrip.add_item(item)
    children = filmstrip.findChildren(Item)

    assert len(children)

    filmstrip.filter(photos = True, videos = False)
    assert sum(item.isHidden() for item in children) \
        == len([video for video in media if video.is_video])

    filmstrip.filter(photos = False, videos = True)
    assert sum(item.isHidden() for item in children) \
        == len([image for image in media if image.is_image])

    filmstrip.filter(photos = False, videos = False)
    assert sum(item.isHidden() for item in children) == len(media)

    filmstrip.filter(photos = True, videos = True)
    assert sum(item.isHidden() for item in children) == 0
