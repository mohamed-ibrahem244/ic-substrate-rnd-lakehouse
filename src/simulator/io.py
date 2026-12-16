"""Shared CSV writing helper so all 6 generators reuse the same clean I/O code."""

import csv
from collections.abc import Sequence
from pathlib import Path

from pydantic import BaseModel


def write_models_csv(
    rows: Sequence[BaseModel],
    model_cls: type[BaseModel],
    output_path: Path,
) -> None:
    """Write a sequence of Pydantic model rows to a CSV file (always writes header)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(model_cls.model_fields.keys())
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.model_dump(mode="json"))
