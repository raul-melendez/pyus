import tomllib
from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_config_dir, user_data_dir

CONF_DIR = Path(user_config_dir("pyus"))
DATA_DIR = Path(user_data_dir("pyus"))
CONF_FILE = CONF_DIR / "config.toml"


@dataclass
class Config:
    music_dir: Path
    quality: str
    ffmpeg_dir: Path | None  # ----- None uses system bin
    tmp_dir: Path = DATA_DIR / "tmp"
    base_file: Path = DATA_DIR / "history.db"

    @staticmethod
    def _init() -> None:
        CONF_DIR.mkdir(parents=True, exist_ok=True)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        CONF_FILE.touch(exist_ok=True)
        if CONF_FILE.stat().st_size == 0:
            with CONF_FILE.open("w") as f:
                f.write(
                    f"""music_dir = "{Path.home() / "Music"}"
quality = "128"
ffmpeg_dir = "{DATA_DIR / "bin"}"
"""
                )

    @classmethod
    def load(cls) -> "Config":
        cls._init()
        with CONF_FILE.open("rb") as f:
            config = tomllib.load(f)
        return cls(
            music_dir=Path(config.get("music_dir", str(Path.home() / "Music"))),
            quality=config.get("quality", "128"),
            ffmpeg_dir=Path(config.get("ffmpeg_dir"))
            if config.get("ffmpeg_dir")
            else None,
        )

    @classmethod
    def save(
        cls, music_dir: str, quality: str, ffmpeg_dir: str | None = None
    ) -> "Config":
        with CONF_FILE.open("w") as f:
            f.write(
                f"""music_dir = "{music_dir}"
quality = "{quality}"
ffmpeg_dir = "{ffmpeg_dir}"
"""
            )
        return cls.load()
