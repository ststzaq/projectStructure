#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
test.py

Generate a visual directory tree image using Graphviz.

Usage:
    python test.py "C:\\Your\\Path" --files --max-depth 3 --output tree.png
"""

from pathlib import Path
import argparse
import sys
import uuid
from typing import Optional
from graphviz import Digraph


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate visual directory tree image."
    )
    parser.add_argument("path", type=str, help="Root directory path")
    parser.add_argument("--files", action="store_true", help="Include files")
    parser.add_argument("--max-depth", type=int, default=None)
    parser.add_argument("--output", type=str, default="directory_tree.png")
    return parser.parse_args()


def add_nodes(
    graph: Digraph,
    path: Path,
    include_files: bool,
    max_depth: Optional[int],
    current_depth: int,
    parent_id: Optional[str] = None,
) -> None:
    """
    Recursively add nodes and edges to graph.
    """

    if max_depth is not None and current_depth > max_depth:
        return

    node_id = str(uuid.uuid4())
    label = path.name if path.name else str(path)

    if path.is_dir():
        graph.node(node_id, label, shape="folder")
    else:
        graph.node(node_id, label, shape="note")

    if parent_id:
        graph.edge(parent_id, node_id)

    if path.is_dir():
        try:
            children = sorted(
                path.iterdir(),
                key=lambda p: (p.is_file(), p.name.lower()),
            )
        except PermissionError:
            return

        if not include_files:
            children = [c for c in children if c.is_dir()]

        for child in children:
            add_nodes(
                graph,
                child,
                include_files,
                max_depth,
                current_depth + 1,
                node_id,
            )


def main() -> None:
    args = parse_args()
    root = Path(args.path)

    if not root.exists() or not root.is_dir():
        print("Invalid directory path.", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output)
    output_format = output_path.suffix.replace(".", "") or "png"

    graph = Digraph("DirectoryTree", format=output_format)
    graph.attr(rankdir="TB")  # top to bottom layout

    add_nodes(
        graph=graph,
        path=root,
        include_files=args.files,
        max_depth=args.max_depth,
        current_depth=0,
    )

    graph.render(
        filename=output_path.stem,
        directory=str(output_path.parent),
        cleanup=True,
    )

    print(f"Tree image generated: {output_path.resolve()}")


if __name__ == "__main__":
    main()

