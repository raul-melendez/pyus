import hashlib
import platform
import shutil
import sys
import tempfile
from pathlib import Path

import requests
from platformdirs import user_data_dir

REPO = "FFmpeg-Builds/FFmpeg-Builds"
TAG = "autobuild-2026-12-06-12-40"
VARIANT = "lgpl"
OUT_DIR = Path(user_data_dir("pyus")) / "bin"
BASE_URL = f"https://github.com/{REPO}/releases/download/{TAG}"


def main() -> None:
    arm = platform.machine().lower() in ("aarch64", "arm64")
    system = platform.system()
    if system == "Linux":
        suffix, exe = f"{'linuxarm64' if arm else 'linux64'}-{VARIANT}.tar.xz", "ffmpeg"
    elif system == "Windows":
        suffix, exe = f"{'winarm64' if arm else 'win64'}-{VARIANT}.zip", "ffmpeg.exe"
    else:
        sys.exit(f"Unsupported system: {system}")
    marker = OUT_DIR / ".ffmpeg-build"
    build_id = f"{TAG}:{suffix}"
    if (OUT_DIR / exe).exists() and marker.exists() and marker.read_text() == build_id:
        print(f"ffmpeg {TAG} already installed in {OUT_DIR}")
        return
    r = requests.get(f"{BASE_URL}/checksums.sha256", timeout=60)
    r.raise_for_status()
    entries = (line.split(maxsplit=1) for line in r.text.splitlines() if line.strip())
    asset, expected = next(
        (
            (name.strip().lstrip("*"), sha.lower())
            for sha, name in entries
            if name.strip().lstrip("*").endswith(suffix)
        ),
        (None, None),
    )
    if not asset:
        sys.exit(f"No asset matching *{suffix} in release {TAG}")
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / asset
        with requests.get(f"{BASE_URL}/{asset}", stream=True, timeout=60) as resp:
            resp.raise_for_status()
            with open(archive, "wb") as f:
                shutil.copyfileobj(resp.raw, f)
        with open(archive, "rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                sys.exit("SHA-256 mismatch")
        shutil.unpack_archive(archive, Path(tmp) / "x")
        binary = next((Path(tmp) / "x").rglob(f"bin/{exe}"), None)
        if binary is None:
            sys.exit(f"{exe} not found in archive")
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(binary, OUT_DIR / exe)
    marker.write_text(build_id)


if __name__ == "__main__":
    main()
