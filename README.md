# Dataset Quality Checker

A Python & Streamlit web application to upload tabular datasets (CSV, TSV, Excel, JSON, JSONL, XML, SQLite), preview data, run automated data quality checks, view findings on a dashboard, and export downloadable reports without modifying the original dataset.

## Core Checks
- **Missing Values:** Count and percentage of missing values per column.
- **Duplicate Records:** Detection and count/percentage of duplicate rows.
- **Inconsistent Data Types:** Identification of values conflicting with expected column types.
- **Numerical Outliers:** Outlier detection using the Interquartile Range (IQR) method.

## Tech Stack
- **Frontend / UI:** Streamlit
- **Backend:** Python 3, Pandas, NumPy (`openpyxl` for Excel support)
- **Reports:** JSON (and optional HTML)

## Project Structure
```text
dataset-quality-checker/
├── app.py                   # Streamlit frontend / entry point
├── main.py                  # Optional command-line runner
├── corecheck.py             # Standalone CSV quality checks (terminal output)
├── modules/
│   ├── __init__.py
│   ├── data_loader.py       # Multi-format dataset loading
│   ├── basic_checks.py      # Missing values & duplicates
│   ├── advanced_checks.py   # Data type inconsistencies & outliers
│   └── report_generator.py  # Combined report & exports
├── data/
│   └── sample_dataset.csv
├── reports/
├── tests/
│   ├── test_loader.py
│   ├── test_basic_checks.py
│   └── test_advanced_checks.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Setup & Run Instructions
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Run the core checks in the terminal

Run the standalone checker against the included sample CSV:

```bash
python corecheck.py
```

Or pass a CSV file path:

```bash
python corecheck.py path/to/dataset.csv
```

The checker prints missing-value counts, duplicate row positions, likely
numeric data-type inconsistencies, and numeric outliers detected with the
IQR method. Without an expected schema, a non-numeric value is reported as a
type inconsistency only when its column also contains numeric values. Outlier
checks require at least four numeric values in a column. Row positions are
1-based and exclude the header row.
