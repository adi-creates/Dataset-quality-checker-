"""Dataset loading and validation utilities."""

from __future__ import annotations

from pathlib import Path
from typing import IO, Union

import pandas as pd


def load_dataset(file: Union[str, Path, IO[bytes]]) -> pd.DataFrame:
    """Load a CSV or Excel dataset into a Pandas DataFrame.

    Args:
        file: Path to a local file or an uploaded file object (e.g., Streamlit
            UploadedFile) exposing a ``.name`` attribute.

    Returns:
        A Pandas DataFrame containing the raw dataset without modifying values.

    Raises:
        ValueError: If the file format is unsupported, empty, or unreadable.
    """
    raise NotImplementedError("load_dataset is not implemented yet.")
