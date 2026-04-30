from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class Environment:
    name: str
    bucket: str
    region: str | None = None


@dataclass(frozen=True)
class WorkbenchConfig:
    prefix: str
    recursive: bool
    environments: dict[str, Environment]


def load_config(path: Path) -> WorkbenchConfig:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return parse_config(data)


def parse_config(data: dict[str, Any]) -> WorkbenchConfig:
    prefix = str(data.get("prefix", "uploads/image")).strip("/")
    recursive = bool(data.get("recursive", False))
    raw_envs = data.get("environments", {})

    if not isinstance(raw_envs, dict) or not raw_envs:
        raise ValueError("config must define at least one environment")

    environments: dict[str, Environment] = {}
    for name, raw_env in raw_envs.items():
        if not isinstance(raw_env, dict):
            raise ValueError(f"environment {name!r} must be a mapping")
        bucket = str(raw_env.get("bucket", "")).strip()
        if not bucket:
            raise ValueError(f"environment {name!r} is missing bucket")
        region = raw_env.get("region")
        environments[str(name)] = Environment(name=str(name), bucket=bucket, region=region)

    return WorkbenchConfig(prefix=prefix, recursive=recursive, environments=environments)

