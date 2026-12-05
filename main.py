"""Validate the prepared puppy JPEG and copy it without changing its bytes."""

from pathlib import Path
import shutil


MAX_BYTES = 1_048_576
EXPECTED_DIMENSIONS = (1024, 1024)
SOF_MARKERS = {
    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
    0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
}


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from a JPEG start-of-frame segment."""
    offset = 2
    while offset < len(data):
        if data[offset] != 0xFF:
            raise ValueError("Invalid JPEG: expected a marker prefix.")
        while offset < len(data) and data[offset] == 0xFF:
            offset += 1
        if offset >= len(data):
            raise ValueError("Invalid JPEG: truncated marker.")
        marker = data[offset]
        offset += 1
        if marker in (0xDA, 0xD9):
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD7:
            continue
        if offset + 2 > len(data):
            raise ValueError("Invalid JPEG: missing segment length.")
        # JPEG segment lengths include their own two-byte length field.
        length = int.from_bytes(data[offset:offset + 2], "big")
        if length < 2 or offset + length > len(data):
            raise ValueError("Invalid JPEG: truncated or invalid segment.")
        if marker in SOF_MARKERS:
            if length < 8:
                raise ValueError("Invalid JPEG: start-of-frame segment is too short.")
            height = int.from_bytes(data[offset + 3:offset + 5], "big")
            width = int.from_bytes(data[offset + 5:offset + 7], "big")
            return width, height
        offset += length
    raise ValueError("Invalid JPEG: no start-of-frame dimensions found.")


def main() -> None:
    asset = Path(__file__).resolve().parent / "assets" / "puppy.jpg"
    data = asset.read_bytes()
    if data[:2] != b"\xff\xd8":
        raise ValueError("Invalid puppy asset: expected JPEG magic FFD8.")
    if len(data) > MAX_BYTES:
        raise ValueError("Invalid puppy asset: file exceeds the size limit.")
    dimensions = jpeg_dimensions(data)
    if dimensions != EXPECTED_DIMENSIONS:
        raise ValueError(
            f"Invalid puppy asset: expected 1024x1024, got {dimensions[0]}x{dimensions[1]}."
        )

    # The required output name is entry.png; preserve the original JPEG encoding.
    output = Path("/output/entry.png")
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(asset, output)
    copied = output.read_bytes()
    if len(copied) != len(data) or copied != data:
        raise RuntimeError("Output verification failed: copied bytes differ from the asset.")
    print(f"Success: {len(copied)} bytes, {dimensions[0]}x{dimensions[1]}, byte-identical copy.")


if __name__ == "__main__":
    main()
