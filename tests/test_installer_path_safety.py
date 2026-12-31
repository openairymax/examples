# SPDX-FileCopyrightText: 2025-2026 SPHARX Ltd.
# SPDX-License-Identifier: AGPL-3.0-or-later OR Apache-2.0

"""B10-11 regression tests for installer path safety."""

from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest

from markets.agents.installer.core import AgentInstaller
from markets.agents.installer.path_safety import (
    agent_path,
    valid_agent_id,
    valid_version,
)


class _FakeClient:
    def __init__(self):
        self.request = None

    def ping(self):
        return True

    def search_agents(self, params):
        return [SimpleNamespace(agent_id="demo", name="demo", version="1.2.3")]

    def install_agent(self, request):
        self.request = request
        return SimpleNamespace(
            success=True,
            installed_version=request.version,
            install_path=str(Path(request.install_path) / request.id),
            message="",
        )


def test_traversal_agent_id_rejected(tmp_path):
    assert valid_agent_id("../../x") is False
    assert valid_agent_id("/etc/passwd") is False
    assert valid_agent_id("demo/../escape") is False
    with pytest.raises(ValueError):
        agent_path(tmp_path, "../../x")
    assert agent_path(tmp_path, "airymax/demo", "1.0.0") == (
        tmp_path.resolve() / "airymax" / "demo" / "1.0.0"
    )


def test_latest_rejected_for_path(tmp_path):
    assert valid_version("latest") is False
    with pytest.raises(ValueError):
        agent_path(tmp_path, "demo", "latest")
    with pytest.raises(ValueError):
        agent_path(tmp_path, "demo", "../1.0.0")


def test_uninstall_and_info_reject_traversal(tmp_path):
    installer = AgentInstaller(str(tmp_path))
    assert asyncio.run(installer.uninstall("../../x")) is False
    assert asyncio.run(installer.uninstall("demo", "latest")) is False
    assert asyncio.run(installer.get_agent_info("../../x")) is None
    assert asyncio.run(installer.get_agent_info("demo", "latest")) is None


def test_registry_resolves_latest_alias(tmp_path):
    installer = AgentInstaller(str(tmp_path))
    client = _FakeClient()
    installer._market_client = client
    result = asyncio.run(
        installer.install_from_registry("community/demo", version="latest")
    )
    assert result.success is True
    assert client.request is not None
    assert client.request.version == "1.2.3"
    assert result.version == "1.2.3"
