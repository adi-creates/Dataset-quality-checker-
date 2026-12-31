"""API integration tests for Member 4's FastAPI backend.

Mocks Member 1, 2, and 3 modules in-memory so we test Member 4's API wiring,
error handling, semantic confirmation flow, and report downloads without
writing code for any other member.
"""

import io
import sys
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main as api_main

client = TestClient(api_main.app)


def _mock_registry(with_domain: bool = True):
    sample_df = pd.DataFrame(
        {
            "order_id": [1, 2, 3, 4],
            "price": [10.0, -5.0, 20.0, 999.0],
        }
    )

    def fake_load(file_path):
        return sample_df.copy(), {
            "filename": "orders.csv",
            "format": "csv",
            "row_count": 4,
            "column_count": 2,
        }

    def fake_universal(df, expected_types=None):
        return {
            "cell_classifications": {
                "order_id": {"valid": 4, "invalid": 0, "missing": 0},
                "price": {"valid": 3, "invalid": 1, "missing": 0},
            },
            "findings": [
                {
                    "rule_id": "UNI-RANGE-001",
                    "status": "invalid",
                    "column": "price",
                    "row": 2,
                    "value": -5.0,
                    "explanation": "Value failed basic range check.",
                }
            ],
            "duplicate_rows": {"duplicate_row_count": 0, "evaluated_rows": 4},
            "consistency_checks": {"passed_rows": 4, "evaluated_rows": 4},
        }

    def fake_profile(df):
        return {
            "columns": {
                "price": {"dtype": "float64", "numeric_count": 4, "missing_count": 0}
            },
            "anomalies": [
                {
                    "rule_id": "PROF-IQR-001",
                    "status": "warning",
                    "column": "price",
                    "row": 4,
                    "value": 999.0,
                    "explanation": "Possible statistical outlier.",
                }
            ],
            "evaluated_observations": 4,
        }

    def fake_semantics(df):
        return {
            "suggestions": [
                {
                    "column": "price",
                    "suggested_type": "unit_price",
                    "confidence": 0.65,
                    "needs_confirmation": True,
                    "status": "uncertain",
                    "reason": "Ambiguous numeric column; confirm meaning.",
                }
            ]
        }

    def fake_domain(df, domain="retail", confirmed_semantics=None):
        return {
            "domain": domain,
            "findings": [
                {
                    "rule_id": "RET-PRICE-001",
                    "status": "invalid",
                    "column": "price",
                    "row": 2,
                    "value": -5.0,
                    "explanation": "Retail price cannot be negative.",
                }
            ],
        }

    mapping = {
        ("modules.data_loader", "load_dataset", "Member 1"): fake_load,
        ("modules.universal_checks", "run_universal_checks", "Member 2"): fake_universal,
        ("modules.profiler", "profile_dataset", "Member 3"): fake_profile,
        ("modules.semantic_engine", "detect_semantics", "Member 3"): fake_semantics,
    }
    if with_domain:
        mapping[("modules.domain_rules.retail", "run_domain_rules", "Member 3")] = fake_domain

    def fake_get_callable(mod_path, fn_name, owner):
        return mapping.get((mod_path, fn_name, owner))

    return fake_get_callable


def test_health_endpoint_reports_member_modules():
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["modules"]["member4_quality_metrics"]["available"] is True
    assert body["modules"]["member4_report_generator"]["available"] is True


def test_analyze_rejects_unsupported_extension():
    response = client.post(
        "/api/analyze",
        files={"file": ("notes.txt", io.BytesIO(b"hello"), "text/plain")},
    )
    assert response.status_code == 400
    assert "Unsupported file format" in response.json()["detail"]


def test_analyze_returns_503_when_teammate_modules_missing():
    with patch.object(api_main, "_get_callable", return_value=None):
        response = client.post(
            "/api/analyze",
            files={"file": ("data.csv", io.BytesIO(b"a,b\n1,2\n"), "text/csv")},
        )
    assert response.status_code == 503
    assert "Member 1 module is not integrated yet" in response.json()["detail"]


def test_full_analyze_confirm_and_report_flow():
    with patch.object(api_main, "_get_callable", side_effect=_mock_registry(with_domain=True)):
        # 1. Analyze without domain selected (semantic guesses shouldn't trigger retail rules)
        res = client.post(
            "/api/analyze",
            files={"file": ("orders.csv", io.BytesIO(b"order_id,price\n1,10\n"), "text/csv")},
        )
        assert res.status_code == 200
        body = res.json()
        analysis_id = body["analysis_id"]
        assert body["metadata"]["filename"] == "orders.csv"
        assert body["metrics"]["metrics"]["completeness"]["percentage"] == 100.0
        assert body["domain_results"] is None

        # 2. Confirm semantic meanings and enable retail domain rules
        confirm = client.post(
            f"/api/analysis/{analysis_id}/confirm-semantics",
            json={"confirmed_semantics": {"price": "unit_price"}, "domain": "retail"},
        )
        assert confirm.status_code == 200
        updated = confirm.json()
        assert updated["confirmed_semantics"] == {"price": "unit_price"}
        assert updated["domain_results"]["domain"] == "retail"
        assert updated["metrics"]["domain_summary"]["violation_count"] == 1
        # Universal validity stays 87.5% (7 / 8), unaffected by retail rule count.
        assert updated["metrics"]["metrics"]["validity"]["percentage"] == 87.5

    # 3. Download CSV, Excel, and PDF reports
    for fmt, expected_prefix in [
        ("csv", b"Universal Dataset Quality Analyzer"),
        ("excel", b"PK"),
        ("pdf", b"%PDF"),
    ]:
        report = client.get(f"/api/analysis/{analysis_id}/report?format={fmt}")
        assert report.status_code == 200
        assert report.content.startswith(expected_prefix)
