"""Draws assets/ from the Ulsa logo's pixel grid. Standard library only.

    python scripts/make_assets.py

logo.svg and logo.png (512 x 512) are the listing logo; icon.png (128 x 128) is
the small icon, with the word drawn larger so it stays readable.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# The word "ulsa", one string per row, '#' a cell of ink. Letters are 5, 3, 5
# and 5 cells wide, one empty column between them.
GLYPHS = {
    "u": [".....", ".....", "##.##", "##.##", "##.##", "##.##", "##.##", ".####"],
    "l": ["##.", "##.", "##.", "##.", "##.", "##.", "##.", ".##"],
    "s": [".....", ".....", "#####", "##...", "##...", "#####", "...##", "#####"],
    "a": [".....", ".....", "####.", "...##", ".####", "##.##", "##.##", ".####"],
}
ROWS = [".".join(GLYPHS[letter][row] for letter in "ulsa") for row in range(8)]
COLS = len(ROWS[0])

INK = (255, 255, 255)
GROUND = (0, 0, 0)


def runs(row: str) -> list[tuple[int, int]]:
    """(start, length) of each run of ink in a row."""
    found, start = [], None
    for i, cell in enumerate(row + "."):
        if cell == "#" and start is None:
            start = i
        elif cell != "#" and start is not None:
            found.append((start, i - start))
            start = None
    return found


def svg(size: int, cell: int) -> str:
    left = (size - COLS * cell) // 2
    top = (size - len(ROWS) * cell) // 2
    rects = [
        f'<rect x="{left + x * cell}" y="{top + y * cell}" width="{w * cell}" height="{cell}"/>'
        for y, row in enumerate(ROWS)
        for x, w in runs(row)
    ]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" '
        f'role="img" aria-label="Ulsa">\n'
        f'<rect width="{size}" height="{size}" fill="#000"/>\n'
        f'<g fill="#fff" shape-rendering="crispEdges">\n' + "\n".join(rects) + "\n</g>\n</svg>\n"
    )


def png(size: int, cell: int) -> bytes:
    left = (size - COLS * cell) // 2
    top = (size - len(ROWS) * cell) // 2
    ground, ink = bytes(GROUND), bytes(INK)
    lines = []
    for y in range(size):
        row = ROWS[(y - top) // cell] if top <= y < top + len(ROWS) * cell else None
        line = bytearray(ground * size)
        if row:
            for x, w in runs(row):
                start = (left + x * cell) * 3
                line[start : start + w * cell * 3] = ink * (w * cell)
        lines.append(b"\x00" + bytes(line))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(b"".join(lines), 9))
        + chunk(b"IEND", b"")
    )


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "logo.svg").write_text(svg(1024, 36), encoding="utf-8", newline="\n")
    (ASSETS / "logo.png").write_bytes(png(512, 18))
    (ASSETS / "icon.png").write_bytes(png(128, 5))
    for name in ("logo.svg", "logo.png", "icon.png"):
        print(f"assets/{name}: {(ASSETS / name).stat().st_size} bytes")


if __name__ == "__main__":
    main()
