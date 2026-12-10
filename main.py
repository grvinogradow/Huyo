
import asyncio, tomllib, argparse, sys
from pathlib import Path

from PyQt6.QtWidgets import QMessageBox

from window import Interface
from core.identity import Identity
from core.instances.directory import Directory
from core.logs import Logging


class Main:
    def __init__(self, identity: Identity):
        self.identity = identity
        self.interface = Interface(
            identity = self.identity
        )

    async def start(self, directory: Directory | None = None):
        if directory:
            self.interface.open_directory(
                Directory(Path(directory))
            )
        else:
            self.interface.select_directory()
        self.interface.show()


if __name__ == "__main__":
    argparser = argparse.ArgumentParser()

    brand = Path('assets/huyo')
    if not brand.exists():
        sys.exit(1)

    with open(brand / "brand.toml", "rb") as f:
        identity = Identity(PATH = brand, **tomllib.load(f)['identity'])
    logging = Logging(identity = identity)

    argparser.add_argument("--folder", type=str, default=None)
    arguments = argparser.parse_args()

    main = Main(identity = identity)
    asyncio.run(main.start(directory = arguments.folder))
