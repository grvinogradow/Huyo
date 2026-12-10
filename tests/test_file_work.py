
import pytest
from pathlib import Path

from core.instances.directory import Directory
from core.instances.file import File


def test_directory():
    directory = Directory(Path("tests", "samples"))
    assert directory.name == "samples"

    files = [i for i in directory.files(True)]
    assert len(files) != 0

    media = [i for i in directory.files(True)]
    assert len(media) != 0
    assert len(media) == len([i for i in files if i.is_media])

    #assert files[-1].open() == 0
    #assert files[0].in_explorer() == 0
