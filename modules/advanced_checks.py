"""Advanced data quality checks: data type inconsistencies and numerical outliers."""

from __future__ import annotations

from typing import Any

import pandas as pd


def check_types_and_outliers(
    df: pd.DataFrame,
    expected_types: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Detect type inconsistencies and IQR-based numerical outliers.

    Rules:
        - Must not mutate ``df``.
        - Missing cells must not be reported as type inconsistencies.
        - Outliers represent possible anomalies, not guaranteed errors.
        - Small or constant columns must be handled safely.
        - Row positions use 1-based data row numbering.

    Args:
        df: Input dataset as a Pandas DataFrame.
        expected_types: Optional mapping of column name to expected type
            (e.g., ``{"Age": "numeric", "Student": "string"}``).

    Returns:
        Dictionary with ``"data_types"`` and ``"outliers"`` keys::

            {
                "data_types": {
                    "total_inconsistencies": int,
                    "columns": {
                        "<column>": {
                            "expected_type": str,
                            "issue_count": int,
                            "row_positions": list[int],
                            "example_values": list[Any],
                        }
                    },
                },
                "outliers": {
                    "total_outliers": int,
                    "columns": {
                        "<column>": {
                            "issue_count": int,
                            "row_positions": list[int],
                            "example_values": list[float],
                            "lower_bound": float,
                            "upper_bound": float,
                        }
                    },
                },
            }
    """
    raise NotImplementedError("check_types_and_outliers is not implemented yet.")
