"""MCP server registry loader.

Reads ``<content_root>/mcp_registry/registry.yaml`` and returns immutable
:class:`McpServer` entries. ``${workspace}`` placeholders inside ``args``
are kept as-is here — substitution happens later, at install time, when
the workspace path is known (see ``commands/mcp.py``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from qrush.core.content import content_root


class RegistryError(Exception):
    """Raised when ``registry.yaml`` is missing required fields or unparseable."""


@dataclass(frozen=True, slots=True)
class McpServer:
    name: str
    description: str
    command: str
    args: tuple[str, ...]
    homepage: str | None


@dataclass(frozen=True, slots=True)
class Registry:
    servers: tuple[McpServer, ...] = field(default_factory=tuple)

    def find(self, name: str) -> McpServer | None:
        for server in self.servers:
            if server.name == name:
                return server
        return None


def _registry_path(root: Path | None) -> Path:
    return (root or content_root()) / "mcp_registry" / "registry.yaml"


def load_registry(root: Path | None = None) -> Registry:
    path = _registry_path(root)
    if not path.exists():
        return Registry()

    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise RegistryError(f"failed to parse {path}: {exc}") from exc

    if raw is None:
        return Registry()
    if not isinstance(raw, dict):
        raise RegistryError(f"{path}: top-level must be a mapping, got {type(raw).__name__}")

    servers_raw = raw.get("servers") or {}
    if not isinstance(servers_raw, dict):
        raise RegistryError(
            f"{path}: 'servers' must be a mapping, got {type(servers_raw).__name__}"
        )

    servers: list[McpServer] = []
    for name, spec in servers_raw.items():
        if not isinstance(name, str) or not name.strip():
            raise RegistryError(f"{path}: server names must be non-empty strings")
        if not isinstance(spec, dict):
            raise RegistryError(f"{path}: server '{name}' must be a mapping")

        command = spec.get("command")
        if not isinstance(command, str) or not command.strip():
            raise RegistryError(f"{path}: server '{name}' missing required 'command' field")

        args_raw = spec.get("args") or []
        if not isinstance(args_raw, list) or not all(isinstance(a, str) for a in args_raw):
            raise RegistryError(f"{path}: server '{name}' 'args' must be a list of strings")

        description = spec.get("description") or ""
        if not isinstance(description, str):
            raise RegistryError(f"{path}: server '{name}' 'description' must be a string")

        homepage = spec.get("homepage")
        if homepage is not None and not isinstance(homepage, str):
            raise RegistryError(f"{path}: server '{name}' 'homepage' must be a string or omitted")

        servers.append(
            McpServer(
                name=name.strip(),
                description=description.strip(),
                command=command.strip(),
                args=tuple(args_raw),
                homepage=homepage,
            )
        )

    return Registry(servers=tuple(servers))
