"""Tests for the MCP registry loader."""

from __future__ import annotations

from pathlib import Path

import pytest

from qrush.core.registry import RegistryError, load_registry


def _write_registry(tmp_path: Path, body: str) -> Path:
    reg_dir = tmp_path / "mcp_registry"
    reg_dir.mkdir(parents=True, exist_ok=True)
    path = reg_dir / "registry.yaml"
    path.write_text(body, encoding="utf-8")
    return path


def test_missing_file_returns_empty_registry(tmp_path: Path) -> None:
    reg = load_registry(tmp_path)
    assert reg.servers == ()


def test_empty_yaml_returns_empty_registry(tmp_path: Path) -> None:
    _write_registry(tmp_path, "")
    reg = load_registry(tmp_path)
    assert reg.servers == ()


def test_empty_servers_block_returns_empty_registry(tmp_path: Path) -> None:
    _write_registry(tmp_path, "servers: {}\n")
    reg = load_registry(tmp_path)
    assert reg.servers == ()


def test_well_formed_registry_loads_three_servers(tmp_path: Path) -> None:
    _write_registry(
        tmp_path,
        """\
servers:
  filesystem:
    description: Read/write files in a sandboxed dir
    command: npx
    args: ["-y", "@modelcontextprotocol/server-filesystem", "${workspace}"]
    homepage: https://example.test/fs
  git:
    description: Git on the current repo
    command: uvx
    args: ["mcp-server-git", "--repository", "${workspace}"]
  fetch:
    description: Fetch web content as markdown
    command: uvx
    args: ["mcp-server-fetch"]
""",
    )
    reg = load_registry(tmp_path)
    assert len(reg.servers) == 3
    fs = reg.find("filesystem")
    assert fs is not None
    assert fs.command == "npx"
    assert "${workspace}" in fs.args[-1]
    assert fs.homepage == "https://example.test/fs"
    assert reg.find("git") is not None
    assert reg.find("missing") is None


def test_invalid_yaml_raises_registry_error(tmp_path: Path) -> None:
    _write_registry(tmp_path, "servers:\n  filesystem: [broken\n")
    with pytest.raises(RegistryError, match="failed to parse"):
        load_registry(tmp_path)


def test_server_missing_command_raises(tmp_path: Path) -> None:
    _write_registry(
        tmp_path,
        """\
servers:
  broken:
    description: missing command
    args: []
""",
    )
    with pytest.raises(RegistryError, match="broken"):
        load_registry(tmp_path)


def test_server_with_non_list_args_raises(tmp_path: Path) -> None:
    _write_registry(
        tmp_path,
        """\
servers:
  broken:
    description: bad args
    command: npx
    args: not-a-list
""",
    )
    with pytest.raises(RegistryError, match="broken"):
        load_registry(tmp_path)


def test_top_level_must_be_mapping(tmp_path: Path) -> None:
    _write_registry(tmp_path, "- a list at top\n- not allowed\n")
    with pytest.raises(RegistryError, match="must be a mapping"):
        load_registry(tmp_path)
