"""Pure-function tests for the MCP config merge.

Sprint doc §6 mandates these tests be written *before* the merge code.
``merge_mcp_config`` does no IO — every behaviour can be verified in
isolation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from qrush.commands.mcp import merge_mcp_config, serve
from qrush.core.harness import Harness

# ─── pure merge ─────────────────────────────────────────────────────


def _spec(name: str = "fs") -> dict[str, Any]:
    return {"command": "npx", "args": ["-y", f"@mcp/{name}"]}


def test_merge_into_empty_config_creates_bucket_with_server() -> None:
    out = merge_mcp_config({}, "filesystem", _spec(), "claude")
    assert out == {"mcpServers": {"filesystem": _spec()}}


def test_merge_preserves_existing_servers_under_same_bucket() -> None:
    existing = {
        "mcpServers": {
            "git": _spec("git"),
            "fetch": _spec("fetch"),
        }
    }
    out = merge_mcp_config(existing, "filesystem", _spec(), "claude")
    assert set(out["mcpServers"]) == {"git", "fetch", "filesystem"}
    # Pre-existing entries untouched (deep equal, including args list).
    assert out["mcpServers"]["git"] == _spec("git")
    assert out["mcpServers"]["fetch"] == _spec("fetch")


def test_merge_preserves_other_top_level_keys() -> None:
    existing = {
        "defaultModel": "claude-opus-4",
        "telemetry": {"enabled": False},
    }
    out = merge_mcp_config(existing, "filesystem", _spec(), "claude")
    assert out["defaultModel"] == "claude-opus-4"
    assert out["telemetry"] == {"enabled": False}
    assert out["mcpServers"] == {"filesystem": _spec()}


def test_merge_overwrites_existing_server_with_same_name() -> None:
    existing = {"mcpServers": {"filesystem": {"command": "old", "args": []}}}
    new_spec = {"command": "npx", "args": ["-y", "@mcp/fs"]}
    out = merge_mcp_config(existing, "filesystem", new_spec, "claude")
    assert out["mcpServers"]["filesystem"] == new_spec


def test_merge_uses_servers_key_for_copilot() -> None:
    out = merge_mcp_config({}, "filesystem", _spec(), "copilot")
    assert "servers" in out
    assert "mcpServers" not in out
    assert out["servers"] == {"filesystem": _spec()}


def test_merge_handles_existing_bucket_being_non_dict() -> None:
    """Defensive: if a user has corrupted the file (e.g. mcpServers: null),
    we still write a clean bucket rather than blowing up."""
    existing = {"mcpServers": None}
    out = merge_mcp_config(existing, "filesystem", _spec(), "claude")
    assert out["mcpServers"] == {"filesystem": _spec()}


# ─── end-to-end serve ──────────────────────────────────────────────


@pytest.fixture
def env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path, Path]:
    content_root = tmp_path / "content"
    project_cwd = tmp_path / "project"
    host_home = tmp_path / "home"
    for p in (content_root / "mcp_registry", project_cwd, host_home):
        p.mkdir(parents=True)
    (content_root / "mcp_registry" / "registry.yaml").write_text(
        """\
servers:
  filesystem:
    description: Sandboxed file IO
    command: npx
    args: ["-y", "@modelcontextprotocol/server-filesystem", "${workspace}"]
  git:
    description: Git ops
    command: uvx
    args: ["mcp-server-git", "--repository", "${workspace}"]
""",
        encoding="utf-8",
    )
    monkeypatch.setenv("QRUSH_CONTENT_ROOT", str(content_root))
    monkeypatch.setenv("QRUSH_HOST_HOME", str(host_home))
    monkeypatch.setenv("QRUSH_HOST_PWD", str(project_cwd))
    monkeypatch.chdir(project_cwd)
    return content_root, project_cwd, host_home


def test_serve_writes_project_claude_config(env: tuple[Path, Path, Path]) -> None:
    import json

    _, project, _ = env
    target = serve("filesystem", scope="project", harness="claude")
    assert target == project / ".mcp.json"
    data = json.loads(target.read_text(encoding="utf-8"))
    fs = data["mcpServers"]["filesystem"]
    assert fs["command"] == "npx"
    # ${workspace} substituted with the host pwd we set in the fixture.
    assert str(project) in fs["args"][-1]


def test_serve_into_existing_config_preserves_other_servers(
    env: tuple[Path, Path, Path],
) -> None:
    import json

    _, project, _ = env
    cfg = project / ".mcp.json"
    cfg.write_text(
        json.dumps({"mcpServers": {"jira": {"command": "x", "args": []}}}),
        encoding="utf-8",
    )
    serve("filesystem", scope="project", harness="claude")
    data = json.loads(cfg.read_text(encoding="utf-8"))
    assert set(data["mcpServers"]) == {"jira", "filesystem"}
    assert data["mcpServers"]["jira"] == {"command": "x", "args": []}


def test_serve_global_claude_writes_to_home(env: tuple[Path, Path, Path]) -> None:
    _, _, home = env
    target = serve("git", scope="global", harness="claude")
    assert target == home / ".claude.json"
    assert target.exists()


def test_serve_unknown_server_exits_nonzero(env: tuple[Path, Path, Path]) -> None:
    import typer

    with pytest.raises(typer.Exit):
        serve("does-not-exist", scope="project", harness="claude")


# ─── parametrised: workspace substitution covers both harnesses ─────


@pytest.mark.parametrize("harness", ["claude", "copilot"])
def test_workspace_placeholder_substituted_for_both_harnesses(
    env: tuple[Path, Path, Path], harness: Harness
) -> None:
    import json

    _, project, _ = env
    target = serve("filesystem", scope="project", harness=harness)
    data = json.loads(target.read_text(encoding="utf-8"))
    bucket = "mcpServers" if harness == "claude" else "servers"
    fs = data[bucket]["filesystem"]
    assert "${workspace}" not in str(fs["args"])
    assert str(project) in fs["args"][-1]
