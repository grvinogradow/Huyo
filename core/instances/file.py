
import os, magic, sys, subprocess, av, logging
from functools import cached_property
from platformdirs import user_cache_path
from PIL import Image, ImageOps

from pathlib import Path
from dataclasses import dataclass, field


THUMBNAIL_SIZE = (86, 62)

@dataclass
class File:
    path: Path
    mime: str = field(init=False)

    def __post_init__(self):
        with self.path.open("rb") as file:
            self.mime = magic.from_buffer(file.read(8192), mime=True)

        logging.debug(f"{self.name} initialized!")

    @cached_property
    def thumbnail(self) -> Path:
        path = user_cache_path("Huyo") / f"{self.path.name}.webp"

        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            image = None

            if self.is_image:
                with Image.open(self.path) as image:
                    image = ImageOps.exif_transpose(image)

            if self.is_video:
                with self.path.open("rb") as file:
                    with av.open(file) as container:
                        frame = next(container.decode(video=0), None)
                        if frame is not None:
                            image = frame.to_image()


            if image is not None:
                image = ImageOps.contain(
                    image, THUMBNAIL_SIZE, Image.Resampling.LANCZOS
                )
                image.save(path, format="WEBP", quality=75, method=0)
        return path


    @cached_property
    def name(self) -> str:
        return self.path.name

    @cached_property
    def is_media(self) -> bool:
        return self.mime.startswith(("image/", "video/"))

    @cached_property
    def is_image(self) -> bool:
        return self.mime.startswith("image/")

    @cached_property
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
