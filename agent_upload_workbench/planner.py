from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4
import re

from .config import Environment, WorkbenchConfig

UUID_STEM_RE = re.compile(
    r"^[0-9a-f]{8}-?[0-9a-f]{4}-?[0-9a-f]{4}-?[0-9a-f]{4}-?[0-9a-f]{12}$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class UploadPlan:
    environment: Environment
    source_file: Path
    planned_file: Path
    object_key: str
    action: str


def is_uuid_file_name(path: Path) -> bool:
    return bool(UUID_STEM_RE.fullmatch(path.stem))


def discover_files(root: Path, recursive: bool) -> list[Path]:
    if not root.exists():
        raise FileNotFoundError(f"input path does not exist: {root}")
    if root.is_file():
        return [root]

    pattern = "**/*" if recursive else "*"
    return sorted(path for path in root.glob(pattern) if path.is_file())


def normalize_file_name(path: Path, use_uuid_file_name: bool, apply_renames: bool) -> tuple[Path, str]:
    if not use_uuid_file_name:
        return path, "plan"
    if is_uuid_file_name(path):
        return path, "uuid-already-present"

    target = path.with_name(f"{uuid4().hex}{path.suffix.lower()}")
    if apply_renames:
        path.rename(target)
        return target, "rename-and-plan"
    return target, "would-rename"


def build_object_key(root: Path, file_path: Path, prefix: str, recursive: bool) -> str:
    if recursive and root.is_dir():
        relative_path = file_path.relative_to(root)
    else:
        relative_path = Path(file_path.name)
    return "/".join([prefix.strip("/"), relative_path.as_posix().strip("/")])


def create_plans(
    root: Path,
    config: WorkbenchConfig,
    selected_envs: list[str],
    use_uuid_file_name: bool,
    recursive: bool | None = None,
    apply_renames: bool = False,
) -> list[UploadPlan]:
    use_recursive = config.recursive if recursive is None else recursive
    files = discover_files(root, use_recursive)
    if not files:
        raise ValueError(f"no files found under {root}")

    missing = [name for name in selected_envs if name not in config.environments]
    if missing:
        raise ValueError(f"unknown environments: {', '.join(missing)}")

    normalized_files: list[tuple[Path, Path, str]] = [
        (path, *normalize_file_name(path, use_uuid_file_name, apply_renames)) for path in files
    ]

    plans: list[UploadPlan] = []
    for env_name in selected_envs:
        environment = config.environments[env_name]
        for source_file, planned_file, action in normalized_files:
            object_key = build_object_key(root, planned_file, config.prefix, use_recursive)
            plans.append(
                UploadPlan(
                    environment=environment,
                    source_file=source_file,
                    planned_file=planned_file,
                    object_key=object_key,
                    action=action,
                )
            )
    return plans
