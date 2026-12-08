"""Run core data-quality checks on a CSV file and print the findings."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


DEFAULT_DATASET = Path(__file__).parent / "data" / "sample_dataset.csv"
MIN_OUTLIER_SAMPLE_SIZE = 4


def analyze_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    """Find missing values, duplicate rows, type mismatches, and IQR outliers."""
    missing = {
        str(column): int(count)
        for column, count in df.isna().sum().items()
        if count
    }

    duplicate_positions = (
        np.flatnonzero(df.duplicated(keep="first").to_numpy()) + 1
    ).tolist()

    type_inconsistencies: dict[str, list[tuple[int, Any]]] = {}
    outliers: dict[str, dict[str, Any]] = {}

    for column in df.columns:
        values = df[column]
        numeric_values = pd.to_numeric(values, errors="coerce")
        observed = values.notna()
        parsed_numeric = numeric_values.notna()

        if parsed_numeric.any() and (observed & ~parsed_numeric).any():
            positions = np.flatnonzero((observed & ~parsed_numeric).to_numpy())
            type_inconsistencies[str(column)] = [
                (int(position + 1), values.iloc[position])
                for position in positions
            ]

        finite_values = numeric_values[np.isfinite(numeric_values)].to_numpy(
            dtype=float
        )
        if finite_values.size < MIN_OUTLIER_SAMPLE_SIZE:
            continue

        lower_quartile, upper_quartile = np.percentile(
            finite_values, [25, 75]
        )
        interquartile_range = upper_quartile - lower_quartile
        lower_bound = lower_quartile - 1.5 * interquartile_range
        upper_bound = upper_quartile + 1.5 * interquartile_range
        outlier_mask = (
            numeric_values.notna()
            & np.isfinite(numeric_values)
            & ((numeric_values < lower_bound) | (numeric_values > upper_bound))
        )
        positions = np.flatnonzero(outlier_mask.to_numpy())

        if positions.size:
            outliers[str(column)] = {
                "rows": [
                    (int(position + 1), float(numeric_values.iloc[position]))
                    for position in positions
                ],
                "lower_bound": float(lower_bound),
                "upper_bound": float(upper_bound),
            }

    return {
        "missing": missing,
        "duplicate_positions": duplicate_positions,
        "type_inconsistencies": type_inconsistencies,
        "outliers": outliers,
    }


def print_report(df: pd.DataFrame, results: dict[str, Any], dataset: Path) -> None:
    """Print a human-readable summary of the checks."""
    print(f"Dataset: {dataset}")
    print(f"Shape: {len(df)} rows x {len(df.columns)} columns")

    print("\nMissing values:")
    if results["missing"]:
        for column, count in results["missing"].items():
            print(f"  {column}: {count}")
    else:
        print("  None found.")

    print("\nDuplicate records:")
    positions = results["duplicate_positions"]
    if positions:
        print(f"  {len(positions)} duplicate row(s) after the first occurrence.")
        print(f"  Data row positions (1-based): {', '.join(map(str, positions))}")
    else:
        print("  None found.")

    print("\nInconsistent data types:")
    inconsistencies = results["type_inconsistencies"]
    if inconsistencies:
        print("  Non-numeric values in columns that contain numeric values:")
        for column, items in inconsistencies.items():
            details = ", ".join(
                f"row {row}={value!r}" for row, value in items
            )
            print(f"  {column}: {details}")
    else:
        print("  None found.")

    print("\nNumerical outliers (IQR method):")
    outliers = results["outliers"]
    if outliers:
        for column, findings in outliers.items():
            details = ", ".join(
                f"row {row}={value:g}" for row, value in findings["rows"]
            )
            print(
                f"  {column}: {details} "
                f"(bounds: {findings['lower_bound']:g} to "
                f"{findings['upper_bound']:g})"
            )
    else:
        print(
            "  None found (columns need at least "
            f"{MIN_OUTLIER_SAMPLE_SIZE} numeric values)."
        )


def main(argv: list[str] | None = None) -> int:
    """Load a CSV file, run the checks, and display their results."""
    parser = argparse.ArgumentParser(
        description="Check a CSV dataset for common data-quality issues."
    )
    parser.add_argument(
        "dataset",
        nargs="?",
        type=Path,
        default=DEFAULT_DATASET,
        help=f"CSV file to check (default: {DEFAULT_DATASET})",
    )
    args = parser.parse_args(argv)

    try:
        df = pd.read_csv(args.dataset, low_memory=False)
    except (OSError, UnicodeDecodeError, pd.errors.ParserError) as exc:
        print(f"Error reading {args.dataset}: {exc}", file=sys.stderr)
        return 1

    results = analyze_dataframe(df)
    print_report(df, results, args.dataset)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())