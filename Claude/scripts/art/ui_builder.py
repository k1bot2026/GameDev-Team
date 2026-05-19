"""
ui_builder.py - UI Element Generator

Generate pixel-art UI components for indie games:
- Buttons (normal, hover, pressed states)
- Panel / window frames with 9-slice info
- Health bar / progress bar
- Inventory slots
- Dialog box frames
- Icon frames
- Menu item styles
- Export with metadata for Godot NinePatchRect

Requirements: Pillow, pixel_artist.py
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Union

from PIL import Image

from pixel_artist import (
    Color,
    TRANSPARENT,
    BLACK,
    WHITE,
    composite,
    create_image,
    darken,
    draw_filled_rect,
    draw_line,
    draw_rect,
    draw_text,
    lighten,
    put_pixel,
    get_pixel,
    rgba,
    rgb,
    save_png,
    scale_nearest,
    stamp,
)


# ===================================================================
# UI color themes
# ===================================================================

@dataclass
class UITheme:
    """Color theme for UI elements."""
    # Panel / frame
    panel_bg: Color = rgb(45, 45, 60)
    panel_border: Color = rgb(30, 30, 42)
    panel_highlight: Color = rgb(70, 70, 90)
    panel_shadow: Color = rgb(20, 20, 30)

    # Button
    button_bg: Color = rgb(80, 80, 110)
    button_border: Color = rgb(50, 50, 70)
    button_highlight: Color = rgb(110, 110, 140)
    button_shadow: Color = rgb(40, 40, 55)
    button_text: Color = rgb(230, 230, 240)
    button_hover_bg: Color = rgb(100, 100, 135)
    button_pressed_bg: Color = rgb(60, 60, 85)

    # Health bar
    health_bg: Color = rgb(40, 15, 15)
    health_fill: Color = rgb(200, 50, 50)
    health_fill_bright: Color = rgb(240, 80, 80)
    health_border: Color = rgb(30, 10, 10)

    # Mana / energy bar
    mana_fill: Color = rgb(50, 80, 200)
    mana_fill_bright: Color = rgb(80, 120, 240)

    # Experience bar
    exp_fill: Color = rgb(200, 180, 50)
    exp_fill_bright: Color = rgb(240, 220, 80)

    # Inventory
    slot_bg: Color = rgb(35, 35, 50)
    slot_border: Color = rgb(55, 55, 75)
    slot_highlight: Color = rgb(75, 75, 100)
    slot_selected: Color = rgb(200, 180, 80)

    # Dialog
    dialog_bg: Color = rgb(30, 30, 45)
    dialog_border: Color = rgb(60, 55, 80)
    dialog_text: Color = rgb(220, 220, 230)

    # General
    text_color: Color = rgb(220, 220, 230)
    text_shadow: Color = rgb(20, 20, 30)


DEFAULT_THEME = UITheme()


# ===================================================================
# Nine-slice metadata
# ===================================================================

@dataclass
class NineSliceInfo:
    """Nine-slice / 9-patch metadata for resizable UI elements.

    Defines the non-stretchable border widths.
    """
    left: int = 3
    right: int = 3
    top: int = 3
    bottom: int = 3

    def to_dict(self) -> dict:
        return {
            "left": self.left,
            "right": self.right,
            "top": self.top,
            "bottom": self.bottom,
        }


# ===================================================================
# Button generator
# ===================================================================

def create_button(
    width: int = 48,
    height: int = 16,
    theme: Optional[UITheme] = None,
    border_radius: int = 1,
) -> dict[str, Image.Image]:
    """Generate button images for normal, hover, and pressed states.

    Returns:
        Dict with keys 'normal', 'hover', 'pressed', each an RGBA Image.
    """
    t = theme or DEFAULT_THEME
    states: dict[str, Image.Image] = {}

    for state_name, bg, highlight, shadow in [
        ("normal", t.button_bg, t.button_highlight, t.button_shadow),
        ("hover", t.button_hover_bg, lighten(t.button_highlight, 0.1),
         t.button_shadow),
        ("pressed", t.button_pressed_bg, t.button_shadow,
         lighten(t.button_highlight, 0.1)),
    ]:
        img = create_image(width, height)

        # Background fill
        draw_filled_rect(img, 1, 1, width - 2, height - 2, bg)

        # Border
        draw_line(img, 1, 0, width - 2, 0, t.button_border)          # top
        draw_line(img, 1, height - 1, width - 2, height - 1, t.button_border)  # bottom
        draw_line(img, 0, 1, 0, height - 2, t.button_border)          # left
        draw_line(img, width - 1, 1, width - 1, height - 2, t.button_border)   # right

        # Highlight (top inner edge)
        draw_line(img, 1, 1, width - 2, 1, highlight)

        # Shadow (bottom inner edge)
        draw_line(img, 1, height - 2, width - 2, height - 2, shadow)

        # For pressed, shift content down (swap highlight/shadow already done above)
        states[state_name] = img

    return states


def create_button_with_label(
    text: str,
    width: int = 48,
    height: int = 16,
    theme: Optional[UITheme] = None,
) -> dict[str, Image.Image]:
    """Generate labeled button images for all three states."""
    t = theme or DEFAULT_THEME
    buttons = create_button(width, height, t)

    for state, img in buttons.items():
        # Center text approximately
        text_x = max(2, (width - len(text) * 6) // 2)
        text_y = (height - 8) // 2
        if state == "pressed":
            text_y += 1  # Shift text down when pressed
        draw_text(img, text_x + 1, text_y + 1, text, t.text_shadow)
        draw_text(img, text_x, text_y, text, t.button_text)

    return buttons


# ===================================================================
# Panel / window frame
# ===================================================================

def create_panel(
    width: int = 64,
    height: int = 48,
    theme: Optional[UITheme] = None,
    border_width: int = 2,
    title: Optional[str] = None,
) -> tuple[Image.Image, NineSliceInfo]:
    """Generate a panel / window frame.

    Returns:
        Tuple of (panel Image, NineSliceInfo for 9-slice resizing).
    """
    t = theme or DEFAULT_THEME
    img = create_image(width, height)

    # Outer border
    draw_filled_rect(img, 0, 0, width, height, t.panel_border)

    # Inner background
    draw_filled_rect(
        img, border_width, border_width,
        width - 2 * border_width, height - 2 * border_width,
        t.panel_bg,
    )

    # Top highlight line
    draw_line(img, border_width, border_width, width - border_width - 1,
              border_width, t.panel_highlight)

    # Bottom shadow line
    draw_line(img, border_width, height - border_width - 1,
              width - border_width - 1, height - border_width - 1, t.panel_shadow)

    # Left highlight
    draw_line(img, border_width, border_width, border_width,
              height - border_width - 1, t.panel_highlight)

    # Right shadow
    draw_line(img, width - border_width - 1, border_width,
              width - border_width - 1, height - border_width - 1, t.panel_shadow)

    # Title bar
    if title:
        title_height = 10
        draw_filled_rect(img, border_width, border_width,
                         width - 2 * border_width, title_height,
                         darken(t.panel_bg, 0.15))
        draw_line(img, border_width, border_width + title_height,
                  width - border_width - 1, border_width + title_height,
                  t.panel_border)
        text_x = border_width + 3
        text_y = border_width + 1
        draw_text(img, text_x, text_y, title, t.text_color)

    nine_slice = NineSliceInfo(
        left=border_width + 1,
        right=border_width + 1,
        top=border_width + (11 if title else 1),
        bottom=border_width + 1,
    )
    return img, nine_slice


# ===================================================================
# Health bar / progress bar
# ===================================================================

def create_health_bar(
    width: int = 48,
    height: int = 8,
    fill_ratio: float = 1.0,
    theme: Optional[UITheme] = None,
    bar_type: str = "health",
) -> Image.Image:
    """Generate a health / mana / experience bar.

    Args:
        width: Total bar width in pixels.
        height: Total bar height in pixels.
        fill_ratio: 0.0 to 1.0, how full the bar is.
        theme: UI color theme.
        bar_type: 'health', 'mana', or 'exp'.

    Returns:
        RGBA Image of the bar.
    """
    t = theme or DEFAULT_THEME
    img = create_image(width, height)

    # Choose fill colors
    if bar_type == "mana":
        fill_color = t.mana_fill
        bright_color = t.mana_fill_bright
    elif bar_type == "exp":
        fill_color = t.exp_fill
        bright_color = t.exp_fill_bright
    else:
        fill_color = t.health_fill
        bright_color = t.health_fill_bright

    # Border
    draw_rect(img, 0, 0, width, height, t.health_border)

    # Background
    draw_filled_rect(img, 1, 1, width - 2, height - 2, t.health_bg)

    # Fill
    fill_ratio = max(0.0, min(1.0, fill_ratio))
    fill_width = int((width - 2) * fill_ratio)
    if fill_width > 0:
        draw_filled_rect(img, 1, 1, fill_width, height - 2, fill_color)
        # Bright highlight on top row of fill
        draw_line(img, 1, 1, fill_width, 1, bright_color)
        # Darker shadow on bottom row
        draw_line(img, 1, height - 2, fill_width, height - 2,
                  darken(fill_color, 0.2))

    return img


def create_segmented_health_bar(
    width: int = 48,
    height: int = 8,
    segments: int = 5,
    filled: int = 3,
    theme: Optional[UITheme] = None,
) -> Image.Image:
    """Generate a segmented health bar (like hearts or discrete segments)."""
    t = theme or DEFAULT_THEME
    img = create_image(width, height)

    seg_width = max(2, (width - 2) // segments)
    total_inner = seg_width * segments

    # Border
    draw_rect(img, 0, 0, total_inner + 2, height, t.health_border)
    draw_filled_rect(img, 1, 1, total_inner, height - 2, t.health_bg)

    for i in range(segments):
        x = 1 + i * seg_width
        if i < filled:
            draw_filled_rect(img, x, 1, seg_width - 1, height - 2,
                             t.health_fill)
            draw_line(img, x, 1, x + seg_width - 2, 1,
                      t.health_fill_bright)
        # Segment separator
        if i > 0:
            draw_line(img, x - 1, 1, x - 1, height - 2,
                      darken(t.health_bg, 0.3))

    return img


# ===================================================================
# Inventory slot
# ===================================================================

def create_inventory_slot(
    size: int = 18,
    theme: Optional[UITheme] = None,
    selected: bool = False,
) -> Image.Image:
    """Generate a single inventory slot.

    Args:
        size: Slot size in pixels (square).
        theme: UI color theme.
        selected: If True, draw a highlight border for selection state.

    Returns:
        RGBA Image of the slot.
    """
    t = theme or DEFAULT_THEME
    img = create_image(size, size)

    border = t.slot_selected if selected else t.slot_border

    # Background
    draw_filled_rect(img, 0, 0, size, size, border)
    draw_filled_rect(img, 1, 1, size - 2, size - 2, t.slot_bg)

    # Inner highlight (top-left)
    draw_line(img, 1, 1, size - 2, 1, t.slot_highlight)
    draw_line(img, 1, 1, 1, size - 2, t.slot_highlight)

    # Inner shadow (bottom-right)
    shadow = darken(t.slot_bg, 0.2)
    draw_line(img, 1, size - 2, size - 2, size - 2, shadow)
    draw_line(img, size - 2, 1, size - 2, size - 2, shadow)

    return img


def create_inventory_grid(
    cols: int = 5,
    rows: int = 3,
    slot_size: int = 18,
    padding: int = 2,
    theme: Optional[UITheme] = None,
) -> Image.Image:
    """Generate an inventory grid of slots."""
    t = theme or DEFAULT_THEME
    grid_w = cols * slot_size + (cols - 1) * padding + 4
    grid_h = rows * slot_size + (rows - 1) * padding + 4

    # Panel background
    panel, _ = create_panel(grid_w, grid_h, t, border_width=2)

    for row in range(rows):
        for col in range(cols):
            slot = create_inventory_slot(slot_size, t)
            x = 2 + col * (slot_size + padding)
            y = 2 + row * (slot_size + padding)
            stamp(panel, slot, x, y)

    return panel


# ===================================================================
# Dialog box
# ===================================================================

def create_dialog_box(
    width: int = 128,
    height: int = 40,
    theme: Optional[UITheme] = None,
    show_arrow: bool = True,
) -> tuple[Image.Image, NineSliceInfo]:
    """Generate a dialog / text box frame.

    Args:
        width: Box width.
        height: Box height.
        theme: UI color theme.
        show_arrow: If True, add a small downward-pointing arrow indicator.

    Returns:
        Tuple of (dialog Image, NineSliceInfo).
    """
    t = theme or DEFAULT_THEME
    img = create_image(width, height)

    # Outer border (2px)
    draw_filled_rect(img, 0, 0, width, height, t.dialog_border)
    # Inner fill
    draw_filled_rect(img, 2, 2, width - 4, height - 4, t.dialog_bg)

    # Inner highlight
    draw_line(img, 2, 2, width - 3, 2, lighten(t.dialog_border, 0.15))
    draw_line(img, 2, 2, 2, height - 3, lighten(t.dialog_border, 0.15))

    # Inner shadow
    draw_line(img, 2, height - 3, width - 3, height - 3,
              darken(t.dialog_bg, 0.2))
    draw_line(img, width - 3, 2, width - 3, height - 3,
              darken(t.dialog_bg, 0.2))

    # Continue arrow indicator (bottom-right)
    if show_arrow:
        ax = width - 8
        ay = height - 6
        for i in range(3):
            put_pixel(img, ax + i, ay, t.dialog_text)
        put_pixel(img, ax + 1, ay + 1, t.dialog_text)

    nine_slice = NineSliceInfo(left=3, right=3, top=3, bottom=3)
    return img, nine_slice


# ===================================================================
# Icon frame
# ===================================================================

def create_icon_frame(
    size: int = 20,
    inner_size: int = 16,
    theme: Optional[UITheme] = None,
    rarity_color: Optional[Color] = None,
) -> Image.Image:
    """Generate an icon frame (e.g., for item icons, skill icons).

    Args:
        size: Total frame size.
        inner_size: Size of the icon area inside the frame.
        theme: UI color theme.
        rarity_color: Optional border glow color for rarity indication.

    Returns:
        RGBA Image of the icon frame.
    """
    t = theme or DEFAULT_THEME
    img = create_image(size, size)
    border = rarity_color or t.slot_border

    # Frame border
    draw_filled_rect(img, 0, 0, size, size, border)
    # Background
    pad = (size - inner_size) // 2
    draw_filled_rect(img, pad, pad, inner_size, inner_size, t.slot_bg)

    # Highlight / shadow bevels
    draw_line(img, pad, pad, pad + inner_size - 1, pad,
              lighten(t.slot_bg, 0.15))
    draw_line(img, pad, pad, pad, pad + inner_size - 1,
              lighten(t.slot_bg, 0.15))
    draw_line(img, pad, pad + inner_size - 1,
              pad + inner_size - 1, pad + inner_size - 1,
              darken(t.slot_bg, 0.2))
    draw_line(img, pad + inner_size - 1, pad,
              pad + inner_size - 1, pad + inner_size - 1,
              darken(t.slot_bg, 0.2))

    return img


# ===================================================================
# Menu item
# ===================================================================

def create_menu_item(
    width: int = 80,
    height: int = 14,
    theme: Optional[UITheme] = None,
    state: str = "normal",
) -> Image.Image:
    """Generate a menu item background.

    Args:
        state: 'normal', 'hover', or 'disabled'.
    """
    t = theme or DEFAULT_THEME
    img = create_image(width, height)

    if state == "hover":
        bg = lighten(t.panel_bg, 0.15)
        # Selection highlight bar
        draw_filled_rect(img, 0, 0, width, height, bg)
        draw_line(img, 0, 0, 0, height - 1, t.slot_selected)  # Left accent
    elif state == "disabled":
        draw_filled_rect(img, 0, 0, width, height, t.panel_bg)
    else:
        draw_filled_rect(img, 0, 0, width, height, t.panel_bg)

    # Subtle bottom separator
    draw_line(img, 2, height - 1, width - 3, height - 1,
              darken(t.panel_bg, 0.1))

    return img


def create_menu(
    items: list[str],
    width: int = 80,
    item_height: int = 14,
    theme: Optional[UITheme] = None,
    selected_index: int = -1,
) -> Image.Image:
    """Generate a full menu with multiple items."""
    t = theme or DEFAULT_THEME
    total_height = len(items) * item_height + 4
    panel, _ = create_panel(width + 4, total_height, t, border_width=2)

    for i, item_text in enumerate(items):
        state = "hover" if i == selected_index else "normal"
        item_bg = create_menu_item(width, item_height, t, state)
        y = 2 + i * item_height
        stamp(panel, item_bg, 2, y)
        text_color = t.text_color if state != "disabled" else darken(t.text_color, 0.4)
        draw_text(panel, 6, y + 3, item_text, text_color)

    return panel


# ===================================================================
# Export with Godot NinePatchRect metadata
# ===================================================================

def export_ui_element(
    img: Image.Image,
    path: Path,
    nine_slice: Optional[NineSliceInfo] = None,
    element_type: str = "panel",
    states: Optional[dict[str, Image.Image]] = None,
) -> dict[str, Path]:
    """Export a UI element with metadata for Godot.

    If *states* is provided (e.g., button states), each state is saved
    separately and a JSON metadata file is generated.

    Returns:
        Dict mapping state names (or 'image') to saved file paths.
    """
    out_dir = path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, Path] = {}

    if states:
        for state_name, state_img in states.items():
            state_path = path.with_stem(f"{path.stem}_{state_name}")
            save_png(state_img, state_path)
            results[state_name] = state_path
    else:
        save_png(img, path)
        results["image"] = path

    # Generate metadata JSON
    meta: dict = {
        "type": element_type,
        "width": img.width,
        "height": img.height,
    }
    if nine_slice:
        meta["nine_slice"] = nine_slice.to_dict()
        meta["godot_ninepatch"] = {
            "margin_left": nine_slice.left,
            "margin_right": nine_slice.right,
            "margin_top": nine_slice.top,
            "margin_bottom": nine_slice.bottom,
            "axis_stretch_horizontal": 0,  # Tile
            "axis_stretch_vertical": 0,    # Tile
        }
    if states:
        meta["states"] = {name: str(p.name) for name, p in results.items()}

    json_path = path.with_suffix(".json")
    json_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    results["metadata"] = json_path

    return results


def export_godot_ninepatch_tres(
    image_path: Path,
    nine_slice: NineSliceInfo,
    output_path: Optional[Path] = None,
) -> Path:
    """Generate a Godot .tres resource file for a NinePatchRect.

    This creates a theme override that can be loaded in Godot.
    """
    tres_path = output_path or image_path.with_suffix(".tres")
    rel_image = image_path.name

    content = f"""[gd_resource type="StyleBoxTexture" format=3]

[ext_resource type="Texture2D" path="res://{rel_image}" id="1"]

[resource]
texture = ExtResource("1")
texture_margin_left = {nine_slice.left}.0
texture_margin_top = {nine_slice.top}.0
texture_margin_right = {nine_slice.right}.0
texture_margin_bottom = {nine_slice.bottom}.0
axis_stretch_horizontal = 2
axis_stretch_vertical = 2
"""
    tres_path.write_text(content, encoding="utf-8")
    return tres_path


# ===================================================================
# Demo
# ===================================================================

if __name__ == "__main__":
    print("ui_builder.py - UI Element Generator")
    print("=" * 50)

    out_dir = Path(__file__).parent / "output"
    theme = DEFAULT_THEME

    # Buttons
    buttons = create_button(48, 16, theme)
    for state, img in buttons.items():
        save_png(scale_nearest(img, 4), out_dir / f"button_{state}_4x.png")

    labeled_buttons = create_button_with_label("START", 48, 16, theme)
    for state, img in labeled_buttons.items():
        save_png(scale_nearest(img, 4), out_dir / f"button_label_{state}_4x.png")

    # Panel
    panel, panel_ns = create_panel(64, 48, theme, title="Inventory")
    save_png(scale_nearest(panel, 4), out_dir / "panel_4x.png")
    export_godot_ninepatch_tres(out_dir / "panel.png", panel_ns,
                                out_dir / "panel_stylebox.tres")

    # Health bars
    for ratio in [1.0, 0.7, 0.3, 0.0]:
        bar = create_health_bar(48, 8, ratio, theme)
        name = f"health_{int(ratio * 100)}"
        save_png(scale_nearest(bar, 4), out_dir / f"{name}_4x.png")

    mana_bar = create_health_bar(48, 8, 0.6, theme, bar_type="mana")
    save_png(scale_nearest(mana_bar, 4), out_dir / "mana_60_4x.png")

    exp_bar = create_health_bar(48, 8, 0.45, theme, bar_type="exp")
    save_png(scale_nearest(exp_bar, 4), out_dir / "exp_45_4x.png")

    seg_bar = create_segmented_health_bar(48, 8, 5, 3, theme)
    save_png(scale_nearest(seg_bar, 4), out_dir / "health_segmented_4x.png")

    # Inventory
    slot = create_inventory_slot(18, theme)
    save_png(scale_nearest(slot, 4), out_dir / "inv_slot_4x.png")

    slot_sel = create_inventory_slot(18, theme, selected=True)
    save_png(scale_nearest(slot_sel, 4), out_dir / "inv_slot_selected_4x.png")

    grid = create_inventory_grid(5, 3, 18, 2, theme)
    save_png(scale_nearest(grid, 4), out_dir / "inv_grid_4x.png")

    # Dialog box
    dialog, dialog_ns = create_dialog_box(128, 40, theme)
    save_png(scale_nearest(dialog, 4), out_dir / "dialog_4x.png")

    # Icon frames
    icon = create_icon_frame(20, 16, theme)
    save_png(scale_nearest(icon, 4), out_dir / "icon_frame_4x.png")

    icon_rare = create_icon_frame(20, 16, theme, rarity_color=rgb(130, 80, 200))
    save_png(scale_nearest(icon_rare, 4), out_dir / "icon_frame_rare_4x.png")

    icon_legend = create_icon_frame(20, 16, theme, rarity_color=rgb(220, 170, 40))
    save_png(scale_nearest(icon_legend, 4), out_dir / "icon_frame_legendary_4x.png")

    # Menu
    menu = create_menu(["New Game", "Continue", "Options", "Quit"],
                       80, 14, theme, selected_index=0)
    save_png(scale_nearest(menu, 4), out_dir / "menu_4x.png")

    # Export with metadata
    export_ui_element(panel, out_dir / "panel_export.png", panel_ns,
                      element_type="panel")
    export_ui_element(dialog, out_dir / "dialog_export.png", dialog_ns,
                      element_type="dialog")
    export_ui_element(buttons["normal"], out_dir / "button_export.png",
                      element_type="button", states=buttons)

    print(f"All UI elements saved to {out_dir}")
