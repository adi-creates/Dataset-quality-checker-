"""Unit test placeholders for modules.advanced_checks."""

import pytest

from modules.advanced_checks import check_types_and_outliers


@pytest.mark.skip(reason="Pending check_types_and_outliers implementation")
def test_mixed_type_column():
    pass


@pytest.mark.skip(reason="Pending check_types_and_outliers implementation")
def test_numerical_outliers():
    pass


@pytest.mark.skip(reason="Pending check_types_and_outliers implementation")
def test_no_numerical_columns():
    pass


@pytest.mark.skip(reason="Pending check_types_and_outliers implementation")
def test_small_or_constant_columns():
    assert callable(check_types_and_outliers)
