"""Unit test placeholders for modules.data_loader."""

import pytest

from modules.data_loader import load_dataset


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_valid_csv():
    df = load_dataset("data/sample_dataset.csv")
    assert len(df) == 7


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_empty_file():
    pass


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_unsupported_extension():
    pass


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_valid_excel():
    pass
