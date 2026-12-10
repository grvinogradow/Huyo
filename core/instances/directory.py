
import sys, subprocess, logging

from pathlib import Path
from dataclasses import dataclass
from collections.abc import Iterator

from core.instances.file import File


@dataclass
class Directory:
    path: Path

    @property
    def name(self):
        return self.path.name

    @property
    def files(self) -> Iterator[File]:
        return (
            File(i)
            for i in self.path.rglob("*")
            if i.is_file()
        )

    @property
    def media(self) -> Iterator[File]:
        files = list(self.files)
        logging.info(f"Found {len(files)} files")
        return ( i for i in files if i.is_media )

    @property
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
