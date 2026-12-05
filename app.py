"""Streamlit entry point for the Dataset Quality Checker application."""

import streamlit as st

from modules.advanced_checks import check_types_and_outliers
from modules.basic_checks import check_missing_and_duplicates
from modules.data_loader import SUPPORTED_EXTENSIONS, load_dataset
from modules.report_generator import generate_report

UPLOAD_TYPES = [ext.lstrip(".") for ext in SUPPORTED_EXTENSIONS]


def main() -> None:
    """Render the Dataset Quality Checker Streamlit interface skeleton."""
    st.set_page_config(page_title="Dataset Quality Checker", layout="wide")
    st.title("Dataset Quality Checker")
    st.write(
        "Upload a dataset (CSV, TSV, Excel, JSON, JSONL, XML, or SQLite) to "
        "preview its contents, run automated quality checks (missing values, "
        "duplicates, data types, and outliers), and download a quality report."
    )

    uploaded_file = st.file_uploader("Upload a dataset", type=UPLOAD_TYPES)

    if uploaded_file is None:
        formatted_types = ", ".join(f"`.{ext}`" for ext in UPLOAD_TYPES)
        st.info(f"Upload a supported dataset ({formatted_types}) to get started.")
        return

    try:
        df = load_dataset(uploaded_file)
    except NotImplementedError as exc:
        st.warning(f"Setup skeleton active: {exc}")
        return
    except ValueError as exc:
        st.error(str(exc))
        return

    st.subheader("Dataset Preview")
    col1, col2 = st.columns(2)
    col1.metric("Rows", len(df))
    col2.metric("Columns", len(df.columns))
    st.dataframe(df.head(10), use_container_width=True)

    if st.button("Run Quality Check", type="primary"):
        try:
            basic_results = check_missing_and_duplicates(df)
            advanced_results = check_types_and_outliers(df)
            report = generate_report(df, basic_results, advanced_results)
        except NotImplementedError as exc:
            st.warning(f"Setup skeleton active: {exc}")
            return

        st.subheader("Quality Check Results")
        st.json(report)


if __name__ == "__main__":
    main()
