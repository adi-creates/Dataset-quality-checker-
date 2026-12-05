"""Basic data quality checks: missing values and duplicate records."""

from __future__ import annotations

from typing import Any

import pandas as pd


def check_missing_and_duplicates(df: pd.DataFrame) -> dict[str, Any]:
    """Compute missing value statistics and duplicate row findings.

    Row numbering convention: 1-based data row positions (``index + 1`` on a
    0-based DataFrame index). Must not mutate ``df``.

    Args:
        df: Input dataset as a Pandas DataFrame.

    Returns:
        Dictionary following the shared contract::

            {
                "missing_values": {
                    "total_missing_cells": int,
                    "by_column": {
                        "<column>": {"count": int, "percentage": float},
                    },
                },
                "duplicates": {
                    "duplicate_row_count": int,
                    "duplicate_percentage": float,
                    "row_positions": list[int],
                },
            }
    """
    raise NotImplementedError("check_missing_and_duplicates is not implemented yet.")
