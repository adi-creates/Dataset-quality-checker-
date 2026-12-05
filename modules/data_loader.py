"""Dataset loading and validation utilities."""

from __future__ import annotations

from pathlib import Path
from typing import IO, Union

import pandas as pd

SUPPORTED_EXTENSIONS: tuple[str, ...] = (
    ".csv",
    ".tsv",
    ".xlsx",
    ".json",
    ".jsonl",
    ".xml",
    ".sqlite",
    ".db",
)


def load_dataset(
    file: Union[str, Path, IO[bytes]],
    table_name: str | None = None,
) -> pd.DataFrame:
    """Load a tabular dataset into a Pandas DataFrame.

    Supported formats (see ``SUPPORTED_EXTENSIONS``):
        - Delimited text: ``.csv``, ``.tsv``
        - Excel: ``.xlsx``
        - JSON: ``.json``, ``.jsonl``
        - XML: ``.xml`` (using ``parser="etree"`` so no extra dependency is required)
        - SQLite: ``.sqlite``, ``.db`` (reads ``table_name`` or the first table)

    Args:
        file: Path to a local file or an uploaded file object (e.g., Streamlit
            UploadedFile) exposing a ``.name`` attribute.
        table_name: Optional table or sheet name when loading multi-table
            formats such as SQLite or Excel.

    Returns:
        A Pandas DataFrame containing the raw dataset without modifying values.

    Raises:
        ValueError: If the file format is unsupported, empty, or unreadable.
    """
    raise NotImplementedError("load_dataset is not implemented yet.")
