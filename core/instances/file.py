
import logging
import os, magic, sys, subprocess

from pathlib import Path
from dataclasses import dataclass


@dataclass
class File:
    path: Path

    @property
    def name(self):
        return self.path.name


    @property
    def is_media(self) -> bool:
        mime = magic.from_file(str(self.path), mime=True)
        logging.info(f"{self.name} -> {mime}")
        return mime.startswith(("image/", "video/"))

    @property
    def is_image(self) -> bool:
        mime = magic.from_file(str(self.path), mime=True)
        return mime.startswith("image/")

    @property
    def is_video(self) -> bool:
        mime = magic.from_file(str(self.path), mime=True)
        return mime.startswith("video/")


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
