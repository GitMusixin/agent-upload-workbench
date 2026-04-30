# Application Notes

This document explains how Agent Upload Workbench maps to an AI/Agent creator application without overstating what the project does.

## Real Problem

The source workflow came from a common internal tooling issue: uploads could target different demo buckets and prefixes in test and production, and a one-off script made it easy to confuse local file names, generated UUID names, and final object keys.

## What The Project Demonstrates

- Multi-environment upload planning for test and production.
- UUID-style file naming with an explicit skip path for files that are already normalized.
- A safe dry-run mode that avoids accidental local mutation.
- An explicit `--apply-renames` mode when local source-file renaming is desired.
- Config-driven bucket and prefix mapping, with no secrets committed.
- Unit-testable core planning logic separated from the CLI layer.

## Agent-Assisted Development Loop

An AI coding agent is useful in this workflow because the work is not just code generation. The agent can:

1. Read existing operational scripts and infer hidden assumptions.
2. Identify where a cloud operation should be separated from local planning.
3. Generate targeted tests for risky edge cases.
4. Explain the final behavior in a form that teammates can review.
5. Iterate on naming, CLI ergonomics, and documentation quickly.

## Honest Scope

This repository does not claim to be a production S3 uploader. It is a planning and validation layer that can sit before a production upload step. That scope is deliberate because it keeps the public demo safe, reproducible, and free of private credentials.

## Suggested Application Description

I built Agent Upload Workbench as a small CLI that demonstrates how I use AI Agents to turn fragile operational scripts into safer developer tools. It scans local asset folders, checks whether file names already follow UUID conventions, builds demo test/prod upload plans from config, preserves nested paths when requested, and only mutates local source file names when an explicit apply flag is passed. The project is intentionally credential-free, so reviewers can run the planning workflow locally without access to private buckets. It reflects my normal Agent workflow: inspect existing behavior, isolate risky side effects, implement testable core logic, and document the result for handoff.
