"""
sheet_compiler.py - Sprite Sheet Compiler

Combine individual frame images into grid-based sprite sheets:
- Load frames from a directory or list of files
- Configurable columns and padding
- Auto-detect frame sizes (with optional forced size)
- Generate metadata JSON (frame count, size, timing, etc.)
- Trim transparent borders option
- Efficient packing (strip unused rows/columns)

Requirements: Pillow, pixel_artist.py
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Sequence, Union

from PIL import Image

from pixel_artist import (
    Color,
    TRANSPARENT,
    create_image,
    get_pixel,
    save_png,
    scale_nearest,
    stamp,
)


# ===================================================================
# Configuration
# ===================================================================

@dataclass
class SheetConfig:
    """Configuration for the sprite sheet compiler."""
    columns: int = 0             # 0 = auto (all in one row, or sqrt-based grid)
    padding: int = 0             # Pixels between frames
    margin: int = 0              # Pixels around the sheet edge
    force_frame_width: int = 0   # 0 = auto-detect from frames
    force_frame_height: int = 0  # 0 = auto-detect from frames
    trim: bool = False           # Trim transparent borders per frame
    power_of_two: bool = False   # Round sheet dimensions to next power of 2
    bg_color: Color = TRANSPARENT
    auto_grid: bool = False      # If True and columns=0, use sqrt-based grid


@dataclass
class FrameInfo:
    """Metadata for a single frame within the sheet."""
    index: int
    x: int
    y: int
    width: int
    height: int
    source_file: Optional[str] = None
    # Trim info (original rect before trimming)
    trim_x: int = 0
    trim_y: int = 0
    original_width: int = 0
    original_height: int = 0


@dataclass
class SheetMetadata:
    """Full metadata for a compiled sprite sheet."""
    sheet_width: int = 0
    sheet_height: int = 0
    frame_width: int = 0
    frame_height: int = 0
    frame_count: int = 0
    columns: int = 0
    rows: int = 0
    padding: int = 0
    margin: int = 0
    frames: list[FrameInfo] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to a JSON-serializable dict."""
        return {
            "sheet_width": self.sheet_width,
            "sheet_height": self.sheet_height,
            "frame_width": self.frame_width,
            "frame_height": self.frame_height,
            "frame_count": self.frame_count,
            "columns": self.columns,
            "rows": self.rows,
            "padding": self.padding,
            "margin": self.margin,
            "frames": [
                {
                    "index": f.index,
                    "x": f.x,
                    "y": f.y,
                    "width": f.width,
                    "height": f.height,
                    "source_file": f.source_file,
                    "trim_x": f.trim_x,
                    "trim_y": f.trim_y,
                    "original_width": f.original_width,
                    "original_height": f.original_height,
                }
                for f in self.frames
            ],
        }

    def save(self, path: Path) -> Path:
        """Save metadata as JSON."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return path


# ===================================================================
# Frame loading
# ===================================================================

def load_frames_from_directory(
    directory: Union[str, Path],
    pattern: str = "*.png",
    sort: bool = True,
) -> list[tuple[Image.Image, str]]:
    """Load all image frames from a directory.

    Args:
        directory: Path to directory containing frame images.
        pattern: Glob pattern to match (default: *.png).
        sort: Sort files alphabetically for consistent ordering.

    Returns:
        List of (image, filename) tuples.
    """
    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise FileNotFoundError(f"Directory not found: {dir_path}")

    files = list(dir_path.glob(pattern))
    if sort:
        files.sort(key=lambda p: p.name)

    frames: list[tuple[Image.Image, str]] = []
    for f in files:
        try:
            img = Image.open(f).convert("RGBA")
            frames.append((img, f.name))
        except Exception as e:
            print(f"Warning: Could not load {f}: {e}")

    return frames


def load_frames_from_files(
    file_paths: Sequence[Union[str, Path]],
) -> list[tuple[Image.Image, str]]:
    """Load frame images from a list of file paths.

    Returns:
        List of (image, filename) tuples.
    """
    frames: list[tuple[Image.Image, str]] = []
    for fp in file_paths:
        p = Path(fp)
        try:
            img = Image.open(p).convert("RGBA")
            frames.append((img, p.name))
        except Exception as e:
            print(f"Warning: Could not load {p}: {e}")
    return frames


# ===================================================================
# Frame processing
# ===================================================================

def get_opaque_bounds(img: Image.Image) -> tuple[int, int, int, int]:
    """Find the bounding box of non-transparent pixels.

    Returns:
        (min_x, min_y, max_x, max_y) or (0, 0, 0, 0) if fully transparent.
    """
    pixels = img.load()
    w, h = img.size
    min_x, min_y = w, h
    max_x, max_y = -1, -1

    for y in range(h):
        for x in range(w):
            if pixels[x, y][3] > 0:
                min_x = min(min_x, x)
                min_y = min(min_y, y)
                max_x = max(max_x, x)
                max_y = max(max_y, y)

    if max_x < 0:
        return (0, 0, 0, 0)
    return (min_x, min_y, max_x, max_y)


def trim_frame(img: Image.Image) -> tuple[Image.Image, int, int]:
    """Trim transparent borders from a frame.

    Returns:
        Tuple of (trimmed_image, offset_x, offset_y).
    """
    min_x, min_y, max_x, max_y = get_opaque_bounds(img)
    if max_x <= min_x or max_y <= min_y:
        # Fully transparent - return 1x1 transparent image
        return create_image(1, 1), 0, 0

    trimmed = img.crop((min_x, min_y, max_x + 1, max_y + 1))
    return trimmed, min_x, min_y


def normalize_frame_sizes(
    frames: list[Image.Image],
    target_width: int = 0,
    target_height: int = 0,
) -> list[Image.Image]:
    """Normalize all frames to the same dimensions.

    If target dimensions are 0, uses the maximum width/height from all frames.
    Frames are centered within the target dimensions.
    """
    if not frames:
        return frames

    if target_width == 0:
        target_width = max(f.width for f in frames)
    if target_height == 0:
        target_height = max(f.height for f in frames)

    normalized: list[Image.Image] = []
    for frame in frames:
        if frame.size == (target_width, target_height):
            normalized.append(frame)
        else:
            new_frame = create_image(target_width, target_height)
            # Center the original frame
            ox = (target_width - frame.width) // 2
            oy = (target_height - frame.height) // 2
            stamp(new_frame, frame, ox, oy)
            normalized.append(new_frame)

    return normalized


# ===================================================================
# Sheet compilation
# ===================================================================

def compile_sheet(
    frames: Sequence[Image.Image],
    config: Optional[SheetConfig] = None,
    source_names: Optional[Sequence[str]] = None,
) -> tuple[Image.Image, SheetMetadata]:
    """Compile a list of frame images into a sprite sheet.

    Args:
        frames: Sequence of RGBA images.
        config: Sheet configuration.
        source_names: Optional list of source filenames for metadata.

    Returns:
        Tuple of (sheet Image, SheetMetadata).
    """
    if not frames:
        raise ValueError("No frames provided")

    cfg = config or SheetConfig()
    processed_frames: list[Image.Image] = list(frames)
    trim_offsets: list[tuple[int, int, int, int]] = []  # (trim_x, trim_y, orig_w, orig_h)

    # Trim if requested
    if cfg.trim:
        trimmed: list[Image.Image] = []
        for f in processed_frames:
            t_img, tx, ty = trim_frame(f)
            trimmed.append(t_img)
            trim_offsets.append((tx, ty, f.width, f.height))
        processed_frames = trimmed
    else:
        trim_offsets = [(0, 0, f.width, f.height) for f in processed_frames]

    # Determine frame size
    if cfg.force_frame_width > 0 and cfg.force_frame_height > 0:
        fw = cfg.force_frame_width
        fh = cfg.force_frame_height
    else:
        fw = max(f.width for f in processed_frames)
        fh = max(f.height for f in processed_frames)

    # Normalize sizes
    processed_frames = normalize_frame_sizes(processed_frames, fw, fh)

    # Determine grid layout
    n = len(processed_frames)
    if cfg.columns > 0:
        cols = cfg.columns
    elif cfg.auto_grid:
        cols = math.ceil(math.sqrt(n))
    else:
        cols = n  # All in one row

    rows = math.ceil(n / cols)

    # Calculate sheet dimensions
    sheet_w = (2 * cfg.margin + cols * fw + max(0, cols - 1) * cfg.padding)
    sheet_h = (2 * cfg.margin + rows * fh + max(0, rows - 1) * cfg.padding)

    # Power of two
    if cfg.power_of_two:
        sheet_w = _next_power_of_two(sheet_w)
        sheet_h = _next_power_of_two(sheet_h)

    # Create sheet
    sheet = create_image(sheet_w, sheet_h, cfg.bg_color)

    # Place frames and collect metadata
    frame_infos: list[FrameInfo] = []
    for i, frame in enumerate(processed_frames):
        col = i % cols
        row = i // cols
        x = cfg.margin + col * (fw + cfg.padding)
        y = cfg.margin + row * (fh + cfg.padding)
        stamp(sheet, frame, x, y)

        tx, ty, ow, oh = trim_offsets[i]
        fi = FrameInfo(
            index=i,
            x=x,
            y=y,
            width=fw,
            height=fh,
            source_file=source_names[i] if source_names and i < len(source_names) else None,
            trim_x=tx,
            trim_y=ty,
            original_width=ow,
            original_height=oh,
        )
        frame_infos.append(fi)

    metadata = SheetMetadata(
        sheet_width=sheet_w,
        sheet_height=sheet_h,
        frame_width=fw,
        frame_height=fh,
        frame_count=n,
        columns=cols,
        rows=rows,
        padding=cfg.padding,
        margin=cfg.margin,
        frames=frame_infos,
    )

    return sheet, metadata


def _next_power_of_two(n: int) -> int:
    """Return the smallest power of 2 >= n."""
    if n <= 0:
        return 1
    p = 1
    while p < n:
        p <<= 1
    return p


# ===================================================================
# Sheet splitting (reverse operation)
# ===================================================================

def split_sheet(
    sheet: Image.Image,
    frame_width: int,
    frame_height: int,
    columns: int = 0,
    padding: int = 0,
    margin: int = 0,
    frame_count: int = 0,
) -> list[Image.Image]:
    """Split a sprite sheet back into individual frames.

    Args:
        sheet: The sprite sheet image.
        frame_width: Width of each frame.
        frame_height: Height of each frame.
        columns: Number of columns (0 = auto-detect from sheet width).
        padding: Padding between frames.
        margin: Margin around the sheet.
        frame_count: Expected number of frames (0 = extract all possible).

    Returns:
        List of frame images.
    """
    if columns <= 0:
        columns = (sheet.width - 2 * margin + padding) // (frame_width + padding)
    rows = (sheet.height - 2 * margin + padding) // (frame_height + padding)

    max_frames = columns * rows
    if frame_count > 0:
        max_frames = min(max_frames, frame_count)

    frames: list[Image.Image] = []
    for i in range(max_frames):
        col = i % columns
        row = i // columns
        x = margin + col * (frame_width + padding)
        y = margin + row * (frame_height + padding)
        frame = sheet.crop((x, y, x + frame_width, y + frame_height)).copy()
        frames.append(frame.convert("RGBA"))

    return frames


# ===================================================================
# Convenience functions
# ===================================================================

def compile_from_directory(
    directory: Union[str, Path],
    output_path: Union[str, Path],
    config: Optional[SheetConfig] = None,
    pattern: str = "*.png",
) -> tuple[Path, SheetMetadata]:
    """Load frames from a directory and compile into a sprite sheet.

    Also saves the metadata JSON alongside the sheet.

    Returns:
        Tuple of (sheet PNG path, metadata).
    """
    loaded = load_frames_from_directory(directory, pattern)
    if not loaded:
        raise FileNotFoundError(f"No frames found in {directory} matching {pattern}")

    frames = [img for img, _ in loaded]
    names = [name for _, name in loaded]

    sheet, meta = compile_sheet(frames, config, names)
    out = Path(output_path)
    save_png(sheet, out)
    meta.save(out.with_suffix(".json"))
    return out, meta


def compile_from_files(
    file_paths: Sequence[Union[str, Path]],
    output_path: Union[str, Path],
    config: Optional[SheetConfig] = None,
) -> tuple[Path, SheetMetadata]:
    """Load frames from file paths and compile into a sprite sheet.

    Returns:
        Tuple of (sheet PNG path, metadata).
    """
    loaded = load_frames_from_files(file_paths)
    if not loaded:
        raise ValueError("No frames could be loaded")

    frames = [img for img, _ in loaded]
    names = [name for _, name in loaded]

    sheet, meta = compile_sheet(frames, config, names)
    out = Path(output_path)
    save_png(sheet, out)
    meta.save(out.with_suffix(".json"))
    return out, meta


# ===================================================================
# Demo
# ===================================================================

if __name__ == "__main__":
    print("sheet_compiler.py - Sprite Sheet Compiler")
    print("=" * 50)

    out_dir = Path(__file__).parent / "output"

    # Create some test frames
    from pixel_artist import draw_circle, draw_filled_rect, rgb, rgba

    test_frames: list[Image.Image] = []
    colors = [
        rgb(200, 60, 60),
        rgb(60, 200, 60),
        rgb(60, 60, 200),
        rgb(200, 200, 60),
        rgb(200, 60, 200),
        rgb(60, 200, 200),
    ]
    for i, color in enumerate(colors):
        frame = create_image(16, 16)
        draw_filled_rect(frame, 2, 2, 12, 12, color)
        draw_circle(frame, 8, 8, 4 + i % 3, (255, 255, 255, 180))
        test_frames.append(frame)

    # Compile with default config (one row)
    sheet1, meta1 = compile_sheet(test_frames)
    save_png(sheet1, out_dir / "sheet_one_row.png")
    save_png(scale_nearest(sheet1, 4), out_dir / "sheet_one_row_4x.png")
    meta1.save(out_dir / "sheet_one_row.json")
    print(f"One row: {meta1.sheet_width}x{meta1.sheet_height}, "
          f"{meta1.frame_count} frames, {meta1.columns} columns")

    # Compile with grid layout
    grid_cfg = SheetConfig(columns=3, padding=1, auto_grid=False)
    sheet2, meta2 = compile_sheet(test_frames, grid_cfg)
    save_png(sheet2, out_dir / "sheet_grid.png")
    save_png(scale_nearest(sheet2, 4), out_dir / "sheet_grid_4x.png")
    meta2.save(out_dir / "sheet_grid.json")
    print(f"Grid (3 cols): {meta2.sheet_width}x{meta2.sheet_height}, "
          f"{meta2.columns}x{meta2.rows}")

    # Compile with auto-grid and padding
    auto_cfg = SheetConfig(padding=2, margin=1, auto_grid=True)
    sheet3, meta3 = compile_sheet(test_frames, auto_cfg)
    save_png(sheet3, out_dir / "sheet_auto.png")
    save_png(scale_nearest(sheet3, 4), out_dir / "sheet_auto_4x.png")
    meta3.save(out_dir / "sheet_auto.json")
    print(f"Auto grid: {meta3.sheet_width}x{meta3.sheet_height}, "
          f"{meta3.columns}x{meta3.rows}")

    # Power-of-two sheet
    pot_cfg = SheetConfig(columns=4, power_of_two=True)
    sheet4, meta4 = compile_sheet(test_frames, pot_cfg)
    save_png(sheet4, out_dir / "sheet_pot.png")
    print(f"Power-of-two: {meta4.sheet_width}x{meta4.sheet_height}")

    # Trim demo
    padded_frames: list[Image.Image] = []
    for i, frame in enumerate(test_frames):
        big = create_image(32, 32)
        stamp(big, frame, 8 + i % 3, 8 + i % 4)
        padded_frames.append(big)

    trim_cfg = SheetConfig(columns=6, trim=True)
    sheet5, meta5 = compile_sheet(padded_frames, trim_cfg)
    save_png(scale_nearest(sheet5, 4), out_dir / "sheet_trimmed_4x.png")
    meta5.save(out_dir / "sheet_trimmed.json")
    print(f"Trimmed: {meta5.sheet_width}x{meta5.sheet_height} "
          f"(frames: {meta5.frame_width}x{meta5.frame_height})")

    # Split demo: round-trip
    recovered_frames = split_sheet(
        sheet2, meta2.frame_width, meta2.frame_height,
        columns=meta2.columns, padding=meta2.padding,
    )
    print(f"Split: recovered {len(recovered_frames)} frames from grid sheet")

    print(f"\nAll sheets saved to {out_dir}")
