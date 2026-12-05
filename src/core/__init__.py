from pathlib import Path


def finish(file: Path, music_dir: Path) -> True:
    file.rename(music_dir / file.name)
    return True
