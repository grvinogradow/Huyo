
import sys, subprocess, logging

from pathlib import Path
from dataclasses import dataclass
from functools import cached_property
from collections.abc import Iterator

from core.instances.file import File


@dataclass
class Directory:
    path: Path

    @cached_property
    def name(self):
        return self.path.name

    def files(
        self,
        only_media: bool = False,
        recursive: bool = False,
    ) -> Iterator[File]:
        paths = self.path.rglob("*") if recursive else self.path.iterdir()
        return (
            file
            for path in paths
            if path.is_file()
            for file in (File(path),)
            if not only_media or file.is_media
        )

    @cached_property
    def is_valid(self) -> bool:
        return self.path.is_dir()

    def in_explorer(self) -> int:
        path = self.path.resolve(strict=True)

        match sys.platform:
            case "darwin":
                command = ["open", "-R", str(path)]
            case "win32":
                command = ["explorer", f"/select,{path}"]
            case _:
                command = ["xdg-open", str(path.parent)]

        return subprocess.run(command).returncode
