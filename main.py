"""Optional command-line entry point for Dataset Quality Checker."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from modules.advanced_checks import check_types_and_outliers
from modules.basic_checks import check_missing_and_duplicates
from modules.data_loader import load_dataset
from modules.report_generator import generate_report

DEFAULT_SAMPLE_PATH = Path("data/sample_dataset.csv")


def main() -> int:
    """Run quality checks on a dataset from the command line."""
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SAMPLE_PATH
    try:
        df = load_dataset(target)
        basic_results = check_missing_and_duplicates(df)
        advanced_results = check_types_and_outliers(df)
        report = generate_report(df, basic_results, advanced_results)
    except NotImplementedError as exc:
        print(f"Pending implementation: {exc}")
        return 0
    except ValueError as exc:
        print(f"Error loading dataset: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(report, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
