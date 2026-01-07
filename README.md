# MetaGPT (Modified) for Concurrent Requests and Isolated Workspaces

This repository is modified from the original **MetaGPT** framework.

The upstream MetaGPT README is available here:
https://github.com/FoundationAgents/MetaGPT/blob/main/README.md

## Overview

This fork adapts MetaGPT for an evaluation or serving setting where multiple agent runs may happen concurrently and must not interfere with each other.

Most significant modifications:
- **Concurrent requests support**: enable multiple independent runs to be triggered in parallel.
- **Separated workspaces via `contextvars`**: isolate per-request workspace paths to avoid cross-run collisions.
- **Service entrypoint (`MetaGPT/app.py`)**: adds a Quart-based API server intended for Quartz initialization and remote triggering of MetaGPT tasks.

## Key Design Changes

### 1. Workspace isolation with `contextvars`
Upstream MetaGPT assumes a largely global workspace layout. In a concurrent setting, this can cause:
- file clashes (same output directories)
- mixed artifacts across runs
- nondeterministic behavior under parallel execution

This fork introduces a **request-scoped workspace root** using Python `contextvars` so each run can safely read/write under its own workspace directory, even when runs overlap in time.

High-level behavior:
- a per-run workspace root is set at the beginning of execution
- all workspace-dependent paths resolve through `get_workspace_root()`
- artifact directories (storage, outputs, temp files, etc.) become workspace-relative

### 2. Concurrent triggering model
A lightweight HTTP endpoint is added to allow external orchestration (for example, Quartz workflows or benchmark harnesses) to trigger MetaGPT runs concurrently. The server is implemented with **Quart** and uses asynchronous execution to avoid blocking the event loop per request.

### 3. Quartz-facing entrypoint (`MetaGPT/app.py`)
`MetaGPT/app.py` is introduced as the main integration point for:
- initializing runtime configuration
- receiving task requests
- dispatching runs (for example via subprocess execution of an internal runner utility)

This is intended to make MetaGPT usable as a component in larger pipelines without manually invoking CLI commands.

## What Changed (File-level Highlights)

The following areas are modified or added in this fork:
- `MetaGPT/app.py`: Quart server entrypoint for remote execution.
- `metagpt/const.py`: workspace root management via `contextvars`, plus workspace-relative path helpers.
- `metagpt/configs/workspace_config.py`: workspace configuration model updated to support dynamic workspace roots.
- `metagpt/deployment_utils.py`: utility to write config and assist launching tasks in an isolated workspace.
- `metagpt/provider/openai_api.py`: provider-level adjustments to better support async or concurrent execution paths.
- `metagpt/schema.py`: serialization paths adjusted to respect workspace isolation.
- `metagpt/software_company.py`: runtime wiring updated to align with the new workspace and execution model.

Additional directories or utilities may also be included for experimentation and pipeline integration, as reflected in the commit diff snapshots.

## Quick Start

### 1. Install
From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate

pip install -U pip
pip install -e .
pip install quart

## credit given to Michael Wang for orchestrating and doing following work