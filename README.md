# IC Substrate R&D Lakehouse

Synthetic R&D IC-substrate manufacturing data platform built on Azure Databricks.

> **Disclaimer:** 100% synthetic data generated programmatically. Contains no real employer, customer, or proprietary process data.

## Quickstart

```zsh
uv sync
uv run simulate --days 30 --seed 42
uv run ruff check .
uv run pytest -v
```
