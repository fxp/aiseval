# Notes for coding agents working on aiseval

This directory is one agent of the `ai-buzzwords-agents` repository (`agents/aiseval/`); the root `AGENTS.md` has the rules shared by all agents. Run every command below from this directory.

Read `README.md`, then `SPEC.md` and `schema/aiseval.v1.json`.

## Commands

```bash
uv venv && source .venv/bin/activate && uv pip install -e ".[dev]"
pytest
ruff check .
aiseval validate examples/goldbach_demo.json
aiseval score examples/goldbach_demo.json
aiseval probes
```

## Rules

- Core code uses only the standard library and Python 3.10 syntax.
- The scorer never emits a single “IQ” total for a model; reports are multi-axis and multi-ledger.
- Keys never appear in this package; evaluation is offline on frozen snapshots.
- Normative text lives in `SPEC.md`; machine checks live in `schema/` and `src/aiseval/`. Keep them aligned.
- Ask the user before changing the standard version major digit or the licence holder.
