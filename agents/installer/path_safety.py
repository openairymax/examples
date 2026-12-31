# SPDX-FileCopyrightText: 2025-2026 SPHARX Ltd.
# SPDX-License-Identifier: AGPL-3.0-or-later OR Apache-2.0

"""Path component validation for locally installed agent artefacts."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

_SEGMENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def valid_agent_id(agent_id: str) -> bool:
    if not isinstance(agent_id, str) or not agent_id or len(agent_id) > 128:
        return False
    return all(_SEGMENT.fullmatch(part) for part in agent_id.split("/"))


def valid_version(version: str) -> bool:
    if not isinstance(version, str) or version == "latest":
        return False
    return bool(_SEGMENT.fullmatch(version))


def agent_path(root, agent_id: str, version: Optional[str] = None) -> Path:
    if not valid_agent_id(agent_id):
        raise ValueError(f"invalid agent_id for local path: {agent_id!r}")
    parts = agent_id.split("/")
    if version is not None:
        if not valid_version(version):
            raise ValueError(f"invalid concrete version: {version!r}")
        parts.append(version)
    base = Path(root).resolve()
    target = base.joinpath(*parts).resolve()
    if target == base or base not in target.parents:
        raise ValueError(f"agent path escapes install root: {agent_id!r}")
    return target
