from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from filesystem.backend.filesystem import FilesystemBackend, FilesystemEntry


@dataclass
class TreeNode:
    entry: FilesystemEntry
    expanded: bool = False
    children_loaded: bool = False
    children: list["TreeNode"] = field(default_factory=list)


class TreeService:
    """Maintains the logical expandable filesystem tree."""

    def __init__(self, backend: FilesystemBackend | None = None) -> None:
        self.backend = backend or FilesystemBackend()
        self.nodes: dict[Path, TreeNode] = {}

    def create_root(self, path: Path | str) -> TreeNode:
        resolved = Path(path).expanduser().resolve(strict=False)
        entry = FilesystemEntry(
            path=resolved,
            name=resolved.name or str(resolved),
            is_dir=resolved.is_dir(),
            is_file=resolved.is_file(),
            is_symlink=resolved.is_symlink(),
        )
        node = TreeNode(entry=entry)
        self.nodes[resolved] = node
        return node

    def expand(self, node: TreeNode) -> list[TreeNode]:
        if not node.entry.is_dir:
            return []

        if not node.children_loaded:
            node.children = [
                TreeNode(entry=entry)
                for entry in self.backend.list_directory(node.entry.path)
            ]
            node.children_loaded = True

            for child in node.children:
                self.nodes[child.entry.path] = child

        node.expanded = True
        return node.children

    def collapse(self, node: TreeNode) -> None:
        node.expanded = False

    def toggle(self, node: TreeNode) -> list[TreeNode]:
        if node.expanded:
            self.collapse(node)
            return node.children
        return self.expand(node)

    def refresh(self, node: TreeNode) -> list[TreeNode]:
        node.children_loaded = False
        node.children = []
        return self.expand(node)

    def get_visible_nodes(
        self,
        root: TreeNode,
    ) -> list[tuple[TreeNode, int]]:
        visible: list[tuple[TreeNode, int]] = []

        def visit(node: TreeNode, depth: int) -> None:
            visible.append((node, depth))
            if node.expanded:
                for child in node.children:
                    visit(child, depth + 1)

        visit(root, 0)
        return visible
