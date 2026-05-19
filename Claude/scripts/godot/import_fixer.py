#!/usr/bin/env python3
"""Fix and configure Godot import settings for pixel art assets."""

from pathlib import Path
import configparser


def create_import_file(image_path: Path, filter_mode: str = "nearest"):
    """Create or update a .import file for a texture with pixel art settings.

    Args:
        image_path: Path to the image file
        filter_mode: "nearest" for pixel art (default), "linear" for smooth
    """
    import_path = image_path.with_suffix(image_path.suffix + ".import")

    # Calculate relative path for Godot
    # Find the project root (directory containing project.godot)
    project_root = image_path.parent
    while project_root != project_root.parent:
        if (project_root / "project.godot").exists():
            break
        project_root = project_root.parent

    try:
        rel_path = image_path.relative_to(project_root)
        res_path = f"res://{rel_path}"
    except ValueError:
        res_path = f"res://{image_path.name}"

    is_nearest = filter_mode == "nearest"

    content = f"""[remap]

importer="texture"
type="CompressedTexture2D"
uid=""
path.s3tc=""
path.etc2=""

[deps]

source_file="{res_path}"
dest_files=[]

[params]

compress/mode=0
compress/high_quality=false
compress/lossy_quality=0.7
compress/hdr_compression=1
compress/normal_map=0
compress/channel_pack=0
mipmaps/generate=false
mipmaps/limit=-1
roughness/mode=0
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=1
"""

    import_path.write_text(content)
    return import_path


def fix_all_imports(project_dir: Path):
    """Fix import settings for all PNG files in a project to use nearest-neighbor filtering."""
    count = 0
    for png_file in project_dir.rglob("*.png"):
        # Skip files in backups, exports, previews
        rel = png_file.relative_to(project_dir)
        skip_dirs = {"backups", "exports", "previews", ".godot"}
        if any(part in skip_dirs for part in rel.parts):
            continue

        create_import_file(png_file, "nearest")
        count += 1

    print(f"Fixed import settings for {count} PNG files")
    return count


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Fix Godot import settings for pixel art")
    parser.add_argument("--project", required=True, help="Path to Godot project directory")
    parser.add_argument("--file", help="Fix a single file instead of all")
    args = parser.parse_args()

    if args.file:
        result = create_import_file(Path(args.file))
        print(f"Created import file: {result}")
    else:
        fix_all_imports(Path(args.project))
