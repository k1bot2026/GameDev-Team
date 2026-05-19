#!/usr/bin/env python3
"""
palette_validator.py — DiceDungeon Option C palette compliance scanner.

Scans all PNG files under a given root directory and reports any pixel that
does not match one of the 8 canonical Option C colors. Exits non-zero if
violations are found so it can be used as a pre-commit gate.

Usage:
    python3 palette_validator.py [--root <dir>] [--fix] [--quiet] [--strict] [--exceptions FILE]

    --root DIR          Root directory to scan (default: current directory)
    --fix               Snap all violating pixels to the nearest palette color in-place
    --quiet             Only print summary; suppress per-file details
    --ext EXT           File extension to scan (default: .png)
    --strict            Ignore exceptions whitelist; every pixel must match Option C exactly.
                        Use for final content art CI gate.
    --exceptions FILE   Path to palette-exceptions.json (default: auto-detected from script dir)
"""

import argparse
import fnmatch
import json
import os
import sys
from PIL import Image

# Option C 8-color locked palette
PALETTE = [
    (10,  14,  39),   # VOID    #0A0E27
    (31,  37,  65),   # SLATE   #1F2541
    (90,  99,  136),  # ASH     #5A6388
    (232, 220, 196),  # BONE    #E8DCC4
    (140, 156, 176),  # IRON    #8C9CB0
    (93,  217, 232),  # CRYSTAL #5DD9E8
    (79,  209, 121),  # LIFE    #4FD179
    (242, 193, 78),   # GOLD    #F2C14E
]

PALETTE_NAMES = ["VOID", "SLATE", "ASH", "BONE", "IRON", "CRYSTAL", "LIFE", "GOLD"]

# Default exceptions file relative to this script
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_EXCEPTIONS_PATH = os.path.normpath(
    os.path.join(_SCRIPT_DIR, "../../references/palette-exceptions.json")
)


def load_exceptions(path: str) -> list:
    """Load palette exceptions JSON. Returns list of exception dicts, or [] on error."""
    if not os.path.isfile(path):
        return []
    try:
        with open(path, "r") as f:
            data = json.load(f)
        return data.get("exceptions", [])
    except (json.JSONDecodeError, OSError):
        return []


def _file_matches_exception(rel_path: str, exception: dict) -> bool:
    """True if rel_path matches any pattern in exception['applies_to_patterns'].
    Matches against the full rel_path AND the basename alone so callers don't
    need to know the scan root depth."""
    basename = os.path.basename(rel_path)
    for pattern in exception.get("applies_to_patterns", []):
        if fnmatch.fnmatch(rel_path, pattern):
            return True
        # Also match against the pattern's filename part alone
        pattern_base = os.path.basename(pattern)
        if fnmatch.fnmatch(basename, pattern_base):
            return True
    return False


def get_allowed_colors_for_file(rel_path: str, exceptions: list) -> set:
    """
    Returns set of (r,g,b) tuples allowed in addition to PALETTE for this file.
    Empty set means only the 8-color palette is allowed.
    """
    extra = set()
    for exc in exceptions:
        if _file_matches_exception(rel_path, exc):
            rgb = exc.get("color_rgb")
            if rgb and len(rgb) == 3:
                extra.add(tuple(rgb))
    return extra


def nearest_palette_color(r: int, g: int, b: int) -> tuple:
    best, bd = PALETTE[0], float("inf")
    for c in PALETTE:
        d = (r - c[0]) ** 2 + (g - c[1]) ** 2 + (b - c[2]) ** 2
        if d < bd:
            bd, best = d, c
    return best


def check_image(path: str, rel_path: str, fix: bool = False, allowed_extra: set = None) -> int:
    """Return count of palette violations. If fix=True, snap in-place and save."""
    if allowed_extra is None:
        allowed_extra = set()
    palette_set = set(PALETTE)
    allowed = palette_set | allowed_extra

    img = Image.open(path).convert("RGBA")
    data = list(img.getdata())
    violations = 0
    new_data = []
    for r, g, b, a in data:
        if a == 0:
            new_data.append((r, g, b, a))
            continue
        if (r, g, b) in allowed:
            new_data.append((r, g, b, a))
        else:
            violations += 1
            snapped = nearest_palette_color(r, g, b)
            new_data.append(snapped + (a,))
    if fix and violations > 0:
        img.putdata(new_data)
        img.save(path)
    return violations


def scan_directory(root: str, ext: str, fix: bool, quiet: bool,
                   exceptions: list, strict: bool) -> dict:
    results = {}
    for dirpath, _, filenames in os.walk(root):
        for fname in filenames:
            if fname.lower().endswith(ext):
                fpath = os.path.join(dirpath, fname)
                rel = os.path.relpath(fpath, root)
                allowed_extra = set() if strict else get_allowed_colors_for_file(rel, exceptions)
                violations = check_image(fpath, rel, fix=fix, allowed_extra=allowed_extra)
                results[fpath] = violations
                if not quiet and violations > 0:
                    action = " [FIXED]" if fix else ""
                    print(f"  FAIL  {violations:>6} violations  {rel}{action}")
    return results


def main():
    parser = argparse.ArgumentParser(description="DiceDungeon Option C palette validator")
    parser.add_argument("--root", default=".", help="Root directory to scan")
    parser.add_argument("--fix", action="store_true", help="Snap violations in-place")
    parser.add_argument("--quiet", action="store_true", help="Summary only")
    parser.add_argument("--ext", default=".png", help="File extension to check")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Ignore exceptions whitelist; enforce pure 8-color palette everywhere. Use for content art CI.",
    )
    parser.add_argument(
        "--exceptions",
        default=DEFAULT_EXCEPTIONS_PATH,
        help="Path to palette-exceptions.json (default: auto-detected)",
    )
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print(f"ERROR: {root} is not a directory")
        sys.exit(2)

    exceptions = []
    if not args.strict:
        exceptions = load_exceptions(args.exceptions)

    print(f"Scanning {root} for Option C palette compliance...")
    if args.fix:
        print("  (--fix enabled: violations will be snapped in-place)")
    if args.strict:
        print("  (--strict: palette-exceptions.json ignored)")
    elif exceptions:
        print(f"  (exceptions loaded: {len(exceptions)} system-color slot(s) whitelisted)")

    results = scan_directory(root, args.ext, args.fix, args.quiet, exceptions, args.strict)

    total_files = len(results)
    failing_files = sum(1 for v in results.values() if v > 0)
    total_violations = sum(results.values())

    print()
    print("=" * 60)
    print(f"Files scanned:      {total_files}")
    print(f"Files with issues:  {failing_files}")
    print(f"Total violations:   {total_violations}")
    if args.fix and total_violations > 0:
        print("All violations snapped to nearest Option C color.")
    print("=" * 60)

    if total_violations > 0 and not args.fix:
        print()
        print("Run with --fix to auto-snap all violations.")
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
