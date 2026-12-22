"""Copy the pre-rendered night-shift cat picture to /output/entry.png.

The artwork lives beside this program as art.png (1024x1024); this entrypoint
only copies those bytes, using nothing beyond the Python standard library.
"""

import os
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARTWORK = HERE / "art.png"
MAX_BYTES = 1_048_576


def output_path() -> Path:
    folder = Path(os.environ.get("ENTRY_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.png"


def main() -> None:
    data = ARTWORK.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError("artwork exceeds the 1 MiB gate")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("artwork is not a PNG")
    # Parse the IHDR chunk directly (bytes 16-24) so the gate's exact
    # 1024x1024 requirement is verified with no image library involved.
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError(f"artwork is {width}x{height}, not 1024x1024")
    target = output_path()
    staging = target.with_name(".entry.png.tmp")
    staging.write_bytes(data)
    os.chmod(staging, 0o644)
    os.replace(staging, target)


if __name__ == "__main__":
    main()
