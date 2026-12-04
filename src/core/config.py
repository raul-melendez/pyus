import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Config:
    music_dir: Path
    tmp_dir: Path
    quality: str

    @classmethod
    def from_file(cls, file: Path = Path("config.toml")) -> "Config":
        with file.open("rb") as f:
            config = tomllib.load(f)
        music_dir = Path(config.get("music_dir") or Path.home() / "Music")
        return cls(
            music_dir=music_dir,
            tmp_dir=Path(config.get("tmp_dir") or music_dir / "tmp"),
            quality=config.get("quality", "128"),
        )
