"""File system tools for Friday."""

import os
from pathlib import Path
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock

# Sandbox: restrict file operations to the workspace folder
WORKSPACE = Path("./workspace")
WORKSPACE.mkdir(exist_ok=True)


def _safe_path(filename: str) -> Path:
    """Resolve path and ensure it stays inside the workspace directory."""
    target = (WORKSPACE / filename).resolve()
    if not str(target).startswith(str(WORKSPACE.resolve())):
        raise PermissionError(f"Access denied: '{filename}' is outside the workspace.")
    return target


def read_file(filename: str) -> ToolResponse:
    """Read the contents of a text file from the workspace.

    Args:
        filename (str):
            Name of the file to read (e.g. 'notes.txt', 'data/report.md').
    """
    try:
        path = _safe_path(filename)
        if not path.exists():
            return ToolResponse(content=[TextBlock(type="text", text=f"File not found: '{filename}'")])
        content = path.read_text(encoding="utf-8")
        lines = content.splitlines()
        preview = "\n".join(lines[:100])
        suffix = f"\n... ({len(lines) - 100} more lines)" if len(lines) > 100 else ""
        return ToolResponse(content=[TextBlock(type="text", text=f"Contents of '{filename}':\n\n{preview}{suffix}")])
    except Exception as exc:
        return ToolResponse(content=[TextBlock(type="text", text=f"Error reading file: {exc}")])


def write_file(filename: str, content: str, mode: str = "overwrite") -> ToolResponse:
    """Write text content to a file in the workspace.

    Args:
        filename (str):
            Name of the file to write (e.g. 'notes.txt').
        content (str):
            The text content to write into the file.
        mode (str):
            How to write — either 'overwrite' (default) or 'append'.
    """
    try:
        path = _safe_path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)
        write_mode = "a" if mode == "append" else "w"
        with path.open(write_mode, encoding="utf-8") as f:
            f.write(content)
        action = "Appended to" if mode == "append" else "Wrote"
        size = path.stat().st_size
        return ToolResponse(content=[TextBlock(type="text", text=f"{action} '{filename}' ({size} bytes).")])
    except Exception as exc:
        return ToolResponse(content=[TextBlock(type="text", text=f"Error writing file: {exc}")])


def list_directory(directory: str = ".") -> ToolResponse:
    """List files and subdirectories inside the workspace (or a sub-folder).

    Args:
        directory (str):
            Subdirectory to list within the workspace. Defaults to the root workspace.
    """
    try:
        path = _safe_path(directory) if directory != "." else WORKSPACE.resolve()
        if not path.is_dir():
            return ToolResponse(content=[TextBlock(type="text", text=f"'{directory}' is not a directory.")])
        entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name))
        lines = []
        for entry in entries:
            if entry.is_dir():
                lines.append(f"📁  {entry.name}/")
            else:
                size = entry.stat().st_size
                lines.append(f"📄  {entry.name}  ({size} bytes)")
        if not lines:
            lines = ["(empty directory)"]
        return ToolResponse(content=[TextBlock(type="text", text="Workspace contents:\n" + "\n".join(lines))])
    except Exception as exc:
        return ToolResponse(content=[TextBlock(type="text", text=f"Error listing directory: {exc}")])