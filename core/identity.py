
from pathlib import Path
from dataclasses import dataclass

@dataclass
class Identity:
    APP_NAME: str
    APP_ID: str
    APP_VERSION: str
    GITHUB_LINK: str
    PATH: Path
    WEBSITE: str
