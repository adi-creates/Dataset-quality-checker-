"""Unit test placeholders for modules.data_loader."""

import pytest

from modules.data_loader import SUPPORTED_EXTENSIONS, load_dataset


def test_supported_extensions_contract():
    for ext in (".csv", ".tsv", ".xlsx", ".json", ".jsonl", ".xml", ".sqlite", ".db"):
        assert ext in SUPPORTED_EXTENSIONS


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_valid_csv():
    df = load_dataset("data/sample_dataset.csv")
    assert len(df) == 7


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_valid_tsv():
    pass


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_valid_excel():
    pass


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_valid_json_and_jsonl():
    pass


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_valid_xml():
    pass


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_valid_sqlite():
    pass


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_empty_file():
    pass


@pytest.mark.skip(reason="Pending load_dataset implementation")
def test_load_unsupported_extension():
    pass
