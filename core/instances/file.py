
import logging
import os, magic, sys, subprocess

from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class File:
    path: Path
    mime: str = field(init=False)

    def __post_init__(self):
        with self.path.open("rb") as file:
            self.mime = magic.from_buffer(file.read(8192), mime=True)

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def is_media(self) -> bool:
        return self.mime.startswith(("image/", "video/"))

    @property
    def is_image(self) -> bool:
        return self.mime.startswith("image/")

    @property
    def is_video(self) -> bool:
        return self.mime.startswith("video/")


    def read(self) -> bytes:
        self.path.read_bytes()


    def open(self) -> int:
        path = self.path.resolve(strict=True)
        pr = subprocess.run(["open", str(path)], check=True)
        return pr.returncode

    def in_explorer(self) -> int:
        path = self.path.resolve(strict=True)
        pr = subprocess.run(["open", "-R", str(path)], check=True)
        return pr.returncode


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    file = File(root / "tests" / "samples" / "01.jpeg")
    file.open()
