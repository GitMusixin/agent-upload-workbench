# Agent Upload Workbench

Agent Upload Workbench is a small Python CLI for planning safe, repeatable asset uploads across multiple environments.

It was built for agent-assisted development workflows where files are prepared locally, normalized with UUID-style names, and reviewed before any cloud upload command is executed.

## Highlights

- Scan a local folder and generate upload plans for multiple environments.
- Plan UUID source-file renames by default, then apply them only when requested.
- Skip UUID renaming when a file name is already UUID-like.
- Preserve nested folder paths when recursive mode is enabled.
- Validate environment configuration without storing secrets.
- Run in `dry-run` mode by default, making it safe for demos and CI.

## Why This Exists

Manual asset upload scripts often drift between demo test and demo production buckets. This project turns that process into an explicit planning step:

1. Discover local files.
2. Decide whether each source file already has a UUID-style name.
3. Build the planned local file name and cloud object key.
4. Print the upload plan for every selected environment.
5. Apply local UUID renames only when `--apply-renames` is explicitly passed.
6. Leave real S3 execution to a separate authenticated deploy step.

That separation makes the workflow easier to review with AI coding agents and safer to use in teams.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
agent-upload-workbench plan examples/sample_uploads --env test --env prod --uuid-file-name
```

Example output:

```text
Environment: test
Bucket: demo-test-bucket
Source file: examples/sample_uploads/banner.webp
Planned file: examples/sample_uploads/<uuid>.webp
Target key: uploads/image/<uuid>.webp
Action: would-rename
```

## Configuration

Create a YAML file like this:

```yaml
prefix: uploads/image
environments:
  test:
    bucket: demo-test-bucket
    region: demo-region-1
  prod:
    bucket: demo-prod-bucket
    region: demo-region-1
```

Run with:

```bash
agent-upload-workbench plan ./upload --config upload-workbench.yml --env test --env prod
```

To actually rename local source files after reviewing the plan:

```bash
agent-upload-workbench plan ./upload \
  --config upload-workbench.yml \
  --env test \
  --env prod \
  --uuid-file-name \
  --apply-renames
```

## Agent Workflow Fit

This repository is intentionally small, but it demonstrates a real agent-friendly engineering loop:

- A human describes an operational problem: local files can be routed to the wrong demo bucket or object prefix.
- The agent inspects the existing script behavior and separates risky cloud writes from deterministic local planning.
- The CLI turns hidden upload decisions into reviewable output.
- Tests cover UUID detection, source-file rename behavior, multi-environment planning, and nested path preservation.
- The README and sample config make it possible for another developer or reviewer to run the workflow without credentials.

## Safety Notes

This project intentionally does not contain cloud credentials. For public demos, keep it as a planner and validator. If you wire it to a real uploader, use IAM policies and environment variables outside the repository.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```
