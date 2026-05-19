#!/usr/bin/env python3
"""
Extract individual sprites from Yu-Gi-Oh! The Sacred Cards sprite sheets.

Extracts:
- Walking sprite frames (4 directions x 3 frames per character)
- Portrait/mugshot images
- Individual card images from card grid sheets

Background colors (green #00FF00 or transparent) are converted to transparency.
"""

import os
import sys
from PIL import Image
from pathlib import Path


# ── Project paths ──────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parents[3] / "Games" / "DuelLegends"
SPRITES_DIR = PROJECT_ROOT / "assets" / "sprites"
EXTRACT_DIR = SPRITES_DIR / "extracted"

CHARACTERS_OUT = EXTRACT_DIR / "characters"
PORTRAITS_OUT = EXTRACT_DIR / "portraits"
CARDS_OUT = EXTRACT_DIR / "cards"


# ── Character sprite sheet definitions ─────────────────────────────────────────
# Each entry: (filename, short_name, category, walk_region, portrait_regions)
#   walk_region: (x_start, x_end) — walking sprites are always in a vertical column
#   portrait_regions: list of (x_start, x_end) for portrait content groups

CHARACTER_SHEETS = [
    # Player
    {
        "file": "player/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Yugi.png",
        "name": "yugi",
        "category": "player",
        "walk_x": (0, 71),
    },
    {
        "file": "player/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Yami Yugi.png",
        "name": "yami_yugi",
        "category": "player",
        "walk_x": (0, 73),
    },
    {
        "file": "player/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Yami Yugi 2.png",
        "name": "yami_yugi_2",
        "category": "player",
        "walk_x": (516, 637),  # Walk sprites on the right side
    },
    # NPCs
    {
        "file": "npcs/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Joey Wheeler.png",
        "name": "joey",
        "category": "npcs",
        "walk_x": (0, 68),
    },
    {
        "file": "npcs/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Tea.png",
        "name": "tea",
        "category": "npcs",
        "walk_x": (0, 50),
    },
    {
        "file": "npcs/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Tristan.png",
        "name": "tristan",
        "category": "npcs",
        "walk_x": (0, 59),
    },
    {
        "file": "npcs/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Kaiba.png",
        "name": "kaiba",
        "category": "npcs",
        "walk_x": (0, 51),
    },
    {
        "file": "npcs/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Bakura.png",
        "name": "bakura",
        "category": "npcs",
        "walk_x": (0, 55),
    },
    {
        "file": "npcs/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Marik Ishtar.png",
        "name": "marik",
        "category": "npcs",
        "walk_x": None,  # No clear walking sprites
    },
    {
        "file": "npcs/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Mai Valentine.png",
        "name": "mai",
        "category": "npcs",
        "walk_x": (0, 68),
    },
    {
        "file": "npcs/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Rex Raptor.png",
        "name": "rex",
        "category": "npcs",
        "walk_x": (0, 53),
    },
    # Enemies
    {
        "file": "enemies/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Bonz.png",
        "name": "bonz",
        "category": "enemies",
        "walk_x": (0, 63),
    },
    {
        "file": "enemies/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Characters - Bandit Keith.png",
        "name": "bandit_keith",
        "category": "enemies",
        "walk_x": None,  # Only portraits
    },
]

# Card sheet definitions
CARD_SHEETS = [
    f"cards/Game Boy Advance - Yu-Gi-Oh!_ The Sacred Cards - Cards - Cards {r}.png"
    for r in ["1-100", "101-200", "201-300", "301-400", "401-500",
              "501-600", "601-700", "701-800", "801-900"]
]

# Card grid: 10 columns x 10 rows, 29px col spacing, 33px row spacing
# Card art starts at (3, 3) offset, each card image is 22x22 pixels
# Full cell including label area is 22x28
CARD_GRID_COLS = 10
CARD_GRID_ROWS = 10
CARD_COL_SPACING = 29
CARD_ROW_SPACING = 33
CARD_OFFSET_X = 3
CARD_OFFSET_Y = 3
CARD_ART_W = 22
CARD_ART_H = 22
CARD_FULL_H = 28  # Including label area below art

DIRECTION_NAMES = ["down", "left", "right", "up"]


# ── Helper functions ───────────────────────────────────────────────────────────

def is_background(pixel):
    """Check if a pixel is background (green or transparent)."""
    if len(pixel) == 4 and pixel[3] == 0:
        return True
    return pixel[0] == 0 and pixel[1] == 255 and pixel[2] == 0


def make_transparent(img):
    """Convert green (#00FF00) background pixels to transparent."""
    img = img.convert("RGBA")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if r == 0 and g == 255 and b == 0:
                px[x, y] = (0, 0, 0, 0)
    return img


def find_content_groups(img, px, x_start, x_end, y_start, y_end, axis="row"):
    """Find groups of rows or columns that contain non-background content."""
    groups = []
    in_group = False
    start = 0

    if axis == "row":
        scan_range = range(y_start, y_end + 1)
    else:
        scan_range = range(x_start, x_end + 1)

    for i in scan_range:
        has_content = False
        if axis == "row":
            for x in range(x_start, x_end + 1):
                if not is_background(px[x, i]):
                    has_content = True
                    break
        else:
            for y in range(y_start, y_end + 1):
                if not is_background(px[i, y]):
                    has_content = True
                    break

        if has_content and not in_group:
            start = i
            in_group = True
        elif not has_content and in_group:
            groups.append((start, i - 1))
            in_group = False

    if in_group:
        if axis == "row":
            groups.append((start, y_end))
        else:
            groups.append((start, x_end))

    return groups


def find_sprite_bbox(img, px, x_start, x_end, y_start, y_end):
    """Find tight bounding box of non-background content in a region."""
    min_x, min_y = x_end + 1, y_end + 1
    max_x, max_y = x_start - 1, y_start - 1

    for y in range(y_start, y_end + 1):
        for x in range(x_start, x_end + 1):
            if not is_background(px[x, y]):
                min_x = min(min_x, x)
                max_x = max(max_x, x)
                min_y = min(min_y, y)
                max_y = max(max_y, y)

    if max_x < min_x:
        return None
    return (min_x, min_y, max_x, max_y)


# ── Character extraction ──────────────────────────────────────────────────────

def extract_walk_sprites(img, char_def):
    """Extract walking sprite frames from a character sheet."""
    if char_def["walk_x"] is None:
        return []

    img = img.convert("RGBA")
    px = img.load()
    w, h = img.size
    x_start, x_end = char_def["walk_x"]

    # Find direction rows (horizontal bands of sprites)
    row_groups = find_content_groups(img, px, x_start, x_end, 0, h - 1, axis="row")

    # Filter out tiny groups (artifacts, text lines)
    row_groups = [(s, e) for s, e in row_groups if e - s + 1 >= 15]

    # Limit to max 4 directions
    row_groups = row_groups[:4]

    frames = []
    for dir_idx, (row_start, row_end) in enumerate(row_groups):
        direction = DIRECTION_NAMES[dir_idx] if dir_idx < 4 else f"dir{dir_idx}"

        # Find individual frame columns within this direction row
        col_groups = find_content_groups(
            img, px, x_start, x_end, row_start, row_end, axis="col"
        )

        # Filter tiny artifacts
        col_groups = [(s, e) for s, e in col_groups if e - s + 1 >= 8]

        # Take up to 3 frames per direction
        for frame_idx, (col_start, col_end) in enumerate(col_groups[:3]):
            bbox = find_sprite_bbox(img, px, col_start, col_end, row_start, row_end)
            if bbox is None:
                continue

            bx, by, bx2, by2 = bbox
            frame_img = img.crop((bx, by, bx2 + 1, by2 + 1))
            frame_img = make_transparent(frame_img)

            frames.append({
                "direction": direction,
                "frame": frame_idx,
                "image": frame_img,
                "size": frame_img.size,
            })

    return frames


def extract_portraits(img, char_def):
    """Extract portrait/mugshot images from a character sheet."""
    img = img.convert("RGBA")
    px = img.load()
    w, h = img.size

    # Find all content column groups across the full width
    col_groups = find_content_groups(img, px, 0, w - 1, 0, h - 1, axis="col")

    # Filter out the walking sprite region and tiny groups
    walk_x = char_def.get("walk_x")
    portraits = []

    for col_start, col_end in col_groups:
        group_w = col_end - col_start + 1

        # Skip small groups (walking sprites or artifacts)
        if group_w < 40:
            continue

        # Skip if this overlaps with the walk region
        if walk_x:
            wx_s, wx_e = walk_x
            if col_start <= wx_e and col_end >= wx_s and group_w < 100:
                continue

        # Find the actual content bbox
        bbox = find_sprite_bbox(img, px, col_start, col_end, 0, h - 1)
        if bbox is None:
            continue

        bx, by, bx2, by2 = bbox
        portrait_img = img.crop((bx, by, bx2 + 1, by2 + 1))
        portrait_img = make_transparent(portrait_img)

        # Try to split large portrait groups into individual portraits
        pw = bx2 - bx + 1
        ph = by2 - by + 1

        if pw > 200:
            # This is likely multiple portraits side by side
            # Find vertical separator gaps within this region
            sub_cols = find_content_groups(img, px, bx, bx2, by, by2, axis="col")
            sub_cols = [(s, e) for s, e in sub_cols if e - s + 1 > 30]

            for sub_start, sub_end in sub_cols:
                sub_bbox = find_sprite_bbox(img, px, sub_start, sub_end, by, by2)
                if sub_bbox:
                    sx, sy, sx2, sy2 = sub_bbox
                    sub_img = img.crop((sx, sy, sx2 + 1, sy2 + 1))
                    sub_img = make_transparent(sub_img)
                    portraits.append(sub_img)
        else:
            portraits.append(portrait_img)

    return portraits


def extract_character(char_def, report):
    """Extract all sprites for a character."""
    filepath = SPRITES_DIR / char_def["file"]
    if not filepath.exists():
        report.append(f"  SKIP: {char_def['file']} not found")
        return

    img = Image.open(filepath)
    name = char_def["name"]

    # Extract walking sprites
    walk_frames = extract_walk_sprites(img, char_def)
    if walk_frames:
        char_dir = CHARACTERS_OUT / name
        char_dir.mkdir(parents=True, exist_ok=True)

        for frame_data in walk_frames:
            direction = frame_data["direction"]
            frame_idx = frame_data["frame"]
            frame_img = frame_data["image"]
            out_path = char_dir / f"walk_{direction}_{frame_idx}.png"
            frame_img.save(out_path)

        report.append(
            f"  {name}: {len(walk_frames)} walk frames "
            f"({len(set(f['direction'] for f in walk_frames))} directions)"
        )

        # Create a combined walk sprite sheet (all directions, padded to uniform size)
        create_walk_spritesheet(name, walk_frames)
    else:
        report.append(f"  {name}: no walk frames found")

    # Extract portraits
    portraits = extract_portraits(img, char_def)
    if portraits:
        portrait_dir = PORTRAITS_OUT / name
        portrait_dir.mkdir(parents=True, exist_ok=True)

        for idx, portrait in enumerate(portraits):
            out_path = portrait_dir / f"portrait_{idx}.png"
            portrait.save(out_path)

        report.append(
            f"  {name}: {len(portraits)} portraits "
            f"(sizes: {', '.join(f'{p.size[0]}x{p.size[1]}' for p in portraits)})"
        )


def create_walk_spritesheet(name, walk_frames):
    """Create a uniform walk sprite sheet from extracted frames.

    Output: 3 columns (frames) x 4 rows (down, left, right, up)
    Each cell padded to the maximum frame size, centered.
    """
    if not walk_frames:
        return

    # Find max frame dimensions
    max_w = max(f["image"].size[0] for f in walk_frames)
    max_h = max(f["image"].size[1] for f in walk_frames)

    # Pad to even numbers for Godot
    max_w = max_w + (max_w % 2)
    max_h = max_h + (max_h % 2)

    cols = 3
    rows = 4
    sheet = Image.new("RGBA", (cols * max_w, rows * max_h), (0, 0, 0, 0))

    dir_to_row = {"down": 0, "left": 1, "right": 2, "up": 3}

    for frame_data in walk_frames:
        direction = frame_data["direction"]
        frame_idx = frame_data["frame"]
        frame_img = frame_data["image"]

        if direction not in dir_to_row or frame_idx >= cols:
            continue

        row = dir_to_row[direction]
        # Center the frame in the cell, anchored at the bottom
        fw, fh = frame_img.size
        x_offset = (max_w - fw) // 2
        y_offset = max_h - fh  # Bottom-aligned

        sheet.paste(frame_img, (row * 0 + frame_idx * max_w + x_offset,
                                row * max_h + y_offset), frame_img)

    # Fix: correct x position
    sheet2 = Image.new("RGBA", (cols * max_w, rows * max_h), (0, 0, 0, 0))
    for frame_data in walk_frames:
        direction = frame_data["direction"]
        frame_idx = frame_data["frame"]
        frame_img = frame_data["image"]

        if direction not in dir_to_row or frame_idx >= cols:
            continue

        row = dir_to_row[direction]
        fw, fh = frame_img.size
        x_pos = frame_idx * max_w + (max_w - fw) // 2
        y_pos = row * max_h + (max_h - fh)

        sheet2.paste(frame_img, (x_pos, y_pos), frame_img)

    out_path = CHARACTERS_OUT / name / f"{name}_walk_sheet.png"
    sheet2.save(out_path)


# ── Card extraction ───────────────────────────────────────────────────────────

def extract_cards(report):
    """Extract individual card images from card grid sheets."""
    CARDS_OUT.mkdir(parents=True, exist_ok=True)
    total_cards = 0

    for sheet_idx, sheet_file in enumerate(CARD_SHEETS):
        filepath = SPRITES_DIR / sheet_file
        if not filepath.exists():
            report.append(f"  SKIP: {sheet_file} not found")
            continue

        img = Image.open(filepath).convert("RGBA")

        # Determine card number range from filename
        # e.g., "Cards 1-100" -> start_num = 1
        parts = sheet_file.split("Cards ")[-1].replace(".png", "")
        range_start = int(parts.split("-")[0])

        sheet_cards = 0
        for row in range(CARD_GRID_ROWS):
            for col in range(CARD_GRID_COLS):
                card_num = range_start + row * CARD_GRID_COLS + col

                x = CARD_OFFSET_X + col * CARD_COL_SPACING
                y = CARD_OFFSET_Y + row * CARD_ROW_SPACING

                # Check if the position is within image bounds
                if x + CARD_ART_W > img.size[0] or y + CARD_FULL_H > img.size[1]:
                    continue

                # Extract card art (22x22)
                card_art = img.crop((x, y, x + CARD_ART_W, y + CARD_ART_H))

                # Extract full card (art + label, 22x28)
                card_full = img.crop((x, y, x + CARD_ART_W, y + CARD_FULL_H))

                # Check if card has actual content (not just separator color)
                px = card_art.load()
                has_content = False
                for cy in range(CARD_ART_H):
                    for cx in range(CARD_ART_W):
                        r, g, b, a = px[cx, cy]
                        if not (r == 40 and g == 40 and b == 40) and not (r == 0 and g == 255 and b == 0):
                            has_content = True
                            break
                    if has_content:
                        break

                if not has_content:
                    continue

                # Save card art
                card_art_path = CARDS_OUT / f"card_{card_num:04d}_art.png"
                card_art.save(card_art_path)

                # Save full card (with label)
                card_full_path = CARDS_OUT / f"card_{card_num:04d}.png"
                card_full.save(card_full_path)

                sheet_cards += 1
                total_cards += 1

        report.append(
            f"  {Path(sheet_file).stem}: {sheet_cards} cards extracted"
        )

    report.append(f"  Total cards: {total_cards}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Yu-Gi-Oh! Sacred Cards - Sprite Extraction")
    print("=" * 60)

    # Ensure output directories exist
    for d in [CHARACTERS_OUT, PORTRAITS_OUT, CARDS_OUT]:
        d.mkdir(parents=True, exist_ok=True)

    report = []

    # Extract characters
    print("\n--- Extracting character sprites ---")
    report.append("\n=== CHARACTER WALK SPRITES ===")
    for char_def in CHARACTER_SHEETS:
        extract_character(char_def, report)

    # Extract cards
    print("\n--- Extracting card sprites ---")
    report.append("\n=== CARD SPRITES ===")
    extract_cards(report)

    # Print report
    print("\n" + "=" * 60)
    print("EXTRACTION REPORT")
    print("=" * 60)
    for line in report:
        print(line)

    # Summary
    walk_count = sum(
        len(list((CHARACTERS_OUT / c["name"]).glob("walk_*.png")))
        for c in CHARACTER_SHEETS
        if (CHARACTERS_OUT / c["name"]).exists()
    )
    portrait_count = sum(
        len(list((PORTRAITS_OUT / c["name"]).glob("portrait_*.png")))
        for c in CHARACTER_SHEETS
        if (PORTRAITS_OUT / c["name"]).exists()
    )
    card_count = len(list(CARDS_OUT.glob("card_*_art.png")))

    print(f"\n--- TOTALS ---")
    print(f"Walk frames:  {walk_count}")
    print(f"Portraits:    {portrait_count}")
    print(f"Card images:  {card_count}")
    print(f"\nOutput: {EXTRACT_DIR}")


if __name__ == "__main__":
    os.chdir(PROJECT_ROOT)
    main()
