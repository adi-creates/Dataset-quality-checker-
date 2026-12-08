import pandas as pd

from corecheck import analyze_dataframe, main


def test_analyze_dataframe_finds_all_core_issues():
    df = pd.DataFrame(
        {
            "age": ["20", "21", "Twenty", None, "20", "22", "19"],
            "score": [10, 11, 12, 13, 10, 15, 1000],
        }
    )

    results = analyze_dataframe(df)

    assert results["missing"] == {"age": 1}
    assert results["duplicate_positions"] == [5]
    assert results["type_inconsistencies"] == {"age": [(3, "Twenty")]}
    assert results["outliers"]["score"]["rows"] == [(7, 1000.0)]


def test_main_prints_checks_for_default_sample(capsys):
    assert main([]) == 0

    output = capsys.readouterr().out
    assert "Missing values:" in output
    assert "Duplicate records:" in output
    assert "Inconsistent data types:" in output
    assert "Numerical outliers (IQR method):" in output
