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
