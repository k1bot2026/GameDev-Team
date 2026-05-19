#!/usr/bin/env python3
"""Generate Godot .tscn scene files programmatically."""

from pathlib import Path
from typing import Optional


class SceneBuilder:
    """Build Godot .tscn scene files."""

    def __init__(self):
        self.ext_resources = []
        self.sub_resources = []
        self.nodes = []
        self._ext_id_counter = 0
        self._sub_id_counter = 0

    def add_ext_resource(self, resource_type: str, path: str) -> str:
        """Add an external resource. Returns the resource ID."""
        self._ext_id_counter += 1
        rid = str(self._ext_id_counter)
        self.ext_resources.append({
            "type": resource_type,
            "path": path,
            "id": rid
        })
        return rid

    def add_sub_resource(self, resource_type: str, properties: dict = None) -> str:
        """Add a sub resource. Returns the resource ID."""
        self._sub_id_counter += 1
        rid = f"SubResource(\"{self._sub_id_counter}\")"
        self.sub_resources.append({
            "type": resource_type,
            "id": str(self._sub_id_counter),
            "properties": properties or {}
        })
        return rid

    def add_node(self, name: str, node_type: str, parent: str = None,
                 properties: dict = None, groups: list = None):
        """Add a node to the scene."""
        self.nodes.append({
            "name": name,
            "type": node_type,
            "parent": parent,
            "properties": properties or {},
            "groups": groups or []
        })

    def build(self) -> str:
        """Build the .tscn content string."""
        lines = []
        load_steps = 1 + len(self.ext_resources) + len(self.sub_resources)

        lines.append(f'[gd_scene load_steps={load_steps} format=3]')
        lines.append('')

        # External resources
        for res in self.ext_resources:
            lines.append(f'[ext_resource type="{res["type"]}" path="{res["path"]}" id="{res["id"]}"]')

        if self.ext_resources:
            lines.append('')

        # Sub resources
        for res in self.sub_resources:
            lines.append(f'[sub_resource type="{res["type"]}" id="{res["id"]}"]')
            for key, value in res["properties"].items():
                lines.append(f'{key} = {_format_value(value)}')
            lines.append('')

        # Nodes
        for node in self.nodes:
            parts = [f'name="{node["name"]}"', f'type="{node["type"]}"']
            if node["parent"] is not None:
                parts.append(f'parent="{node["parent"]}"')
            if node["groups"]:
                groups_str = ", ".join(f'"{g}"' for g in node["groups"])
                parts.append(f'groups=[{groups_str}]')

            lines.append(f'[node {" ".join(parts)}]')
            for key, value in node["properties"].items():
                lines.append(f'{key} = {_format_value(value)}')
            lines.append('')

        return '\n'.join(lines)

    def save(self, path: Path):
        """Save the scene to a file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.build())
        print(f"Scene saved: {path}")


def _format_value(value) -> str:
    """Format a value for .tscn format."""
    if isinstance(value, bool):
        return "true" if value else "false"
    elif isinstance(value, (int, float)):
        return str(value)
    elif isinstance(value, str):
        if value.startswith(("ExtResource", "SubResource", "Vector2", "Color", "Rect2")):
            return value
        return f'"{value}"'
    elif isinstance(value, list):
        items = ", ".join(_format_value(v) for v in value)
        return f'[{items}]'
    return str(value)


def create_basic_scene(name: str, root_type: str = "Node2D") -> SceneBuilder:
    """Create a basic scene with a root node."""
    builder = SceneBuilder()
    builder.add_node(name, root_type)
    return builder


if __name__ == "__main__":
    # Example: create a simple player scene
    scene = SceneBuilder()
    script_id = scene.add_ext_resource("Script", "res://scripts/player/player.gd")

    scene.add_node("Player", "CharacterBody2D", properties={
        "script": f'ExtResource("{script_id}")'
    })
    scene.add_node("Sprite2D", "Sprite2D", parent=".")
    scene.add_node("CollisionShape2D", "CollisionShape2D", parent=".")

    print(scene.build())
