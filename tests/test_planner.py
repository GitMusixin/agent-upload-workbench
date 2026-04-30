from __future__ import annotations

from pathlib import Path

from agent_upload_workbench.config import parse_config
from agent_upload_workbench.planner import create_plans, is_uuid_file_name


def test_uuid_file_name_detection() -> None:
    assert is_uuid_file_name(Path("6dd60f3a3f134fca8392baaee5016e08.webp"))
    assert is_uuid_file_name(Path("6dd60f3a-3f13-4fca-8392-baaee5016e08.webp"))
    assert not is_uuid_file_name(Path("banner.webp"))


def test_create_plans_renames_source_file(tmp_path: Path) -> None:
    source = tmp_path / "banner.WEBP"
    source.write_text("demo", encoding="utf-8")
    config = parse_config(
        {
            "prefix": "uploads/image",
            "environments": {"test": {"bucket": "demo-test-bucket"}},
        }
    )

    plans = create_plans(tmp_path, config, ["test"], use_uuid_file_name=True, apply_renames=True)

    assert len(plans) == 1
    assert plans[0].action == "rename-and-plan"
    assert plans[0].planned_file.exists()
    assert plans[0].planned_file.name != "banner.WEBP"
    assert plans[0].planned_file.suffix == ".webp"
    assert plans[0].object_key.startswith("uploads/image/")


def test_create_plans_dry_run_does_not_rename_source_file(tmp_path: Path) -> None:
    source = tmp_path / "banner.WEBP"
    source.write_text("demo", encoding="utf-8")
    config = parse_config(
        {
            "prefix": "uploads/image",
            "environments": {"test": {"bucket": "demo-test-bucket"}},
        }
    )

    plans = create_plans(tmp_path, config, ["test"], use_uuid_file_name=True)

    assert plans[0].action == "would-rename"
    assert source.exists()
    assert not plans[0].planned_file.exists()
    assert plans[0].planned_file.suffix == ".webp"


def test_create_plans_skips_existing_uuid_name(tmp_path: Path) -> None:
    source = tmp_path / "6dd60f3a3f134fca8392baaee5016e08.webp"
    source.write_text("demo", encoding="utf-8")
    config = parse_config(
        {
            "prefix": "uploads/image",
            "environments": {"prod": {"bucket": "demo-prod-bucket"}},
        }
    )

    plans = create_plans(tmp_path, config, ["prod"], use_uuid_file_name=True)

    assert plans[0].action == "uuid-already-present"
    assert plans[0].source_file == source
    assert plans[0].planned_file == source
    assert plans[0].object_key == "uploads/image/6dd60f3a3f134fca8392baaee5016e08.webp"


def test_recursive_plan_preserves_nested_path(tmp_path: Path) -> None:
    nested = tmp_path / "static" / "icon.png"
    nested.parent.mkdir()
    nested.write_text("demo", encoding="utf-8")
    config = parse_config(
        {
            "prefix": "uploads/image",
            "environments": {
                "test": {"bucket": "demo-test-bucket"},
                "prod": {"bucket": "demo-prod-bucket"},
            },
        }
    )

    plans = create_plans(tmp_path, config, ["test", "prod"], use_uuid_file_name=False, recursive=True)

    assert len(plans) == 2
    assert {plan.environment.name for plan in plans} == {"test", "prod"}
    assert {plan.object_key for plan in plans} == {"uploads/image/static/icon.png"}
