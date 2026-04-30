from __future__ import annotations

import argparse
from pathlib import Path

from .config import load_config
from .planner import create_plans


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-upload-workbench",
        description="Plan multi-environment uploads with safe UUID file normalization.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan = subparsers.add_parser("plan", help="Generate a dry-run upload plan.")
    plan.add_argument("path", type=Path, help="File or folder to scan.")
    plan.add_argument("--config", type=Path, default=Path("upload-workbench.yml"))
    plan.add_argument("--env", action="append", required=True, help="Environment to include.")
    plan.add_argument("--uuid-file-name", action="store_true", help="Rename files to UUID names.")
    plan.add_argument(
        "--apply-renames",
        action="store_true",
        help="Actually rename local source files. Without this flag, the command is a dry run.",
    )
    plan.add_argument("--recursive", action="store_true", help="Scan nested folders.")

    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "plan":
        config = load_config(args.config)
        plans = create_plans(
            root=args.path,
            config=config,
            selected_envs=args.env,
            use_uuid_file_name=args.uuid_file_name,
            recursive=args.recursive,
            apply_renames=args.apply_renames,
        )
        for plan in plans:
            print(f"Environment: {plan.environment.name}")
            print(f"Bucket: {plan.environment.bucket}")
            if plan.environment.region:
                print(f"Region: {plan.environment.region}")
            print(f"Source file: {plan.source_file}")
            print(f"Planned file: {plan.planned_file}")
            print(f"Target key: {plan.object_key}")
            print(f"Action: {plan.action}")
            print()


if __name__ == "__main__":
    main()
