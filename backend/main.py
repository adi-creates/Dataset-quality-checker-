"""FastAPI Application & Integration Layer (Member 4).

Connects modules owned by:
- Member 1: modules.data_loader.load_dataset
- Member 2: modules.universal_checks.run_universal_checks
- Member 3: modules.profiler.profile_dataset
            modules.semantic_engine.detect_semantics
            modules.domain_rules.retail.run_domain_rules
- Member 4: modules.quality_metrics.calculate_quality_metrics
            modules.report_generator.generate_report

This file does NOT implement other members' modules. When a teammate's module
is not yet merged, endpoints clearly report which module is missing (HTTP 503)
so integration status is easy to inspect.
"""

from __future__ import annotations

import importlib
import inspect
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

# Allow running either from repo root or from inside backend/.
BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from modules.quality_metrics import calculate_quality_metrics
from modules.report_generator import generate_report

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}
MAX_UPLOAD_SIZE_BYTES = 25 * 1024 * 1024  # 25 MB safety limit

# Simple in-memory store so the user can confirm semantics and download reports
# without re-uploading the dataset. Keeps a read-only copy of the DataFrame.
ANALYSIS_STORE: dict[str, dict[str, Any]] = {}


class ConfirmSemanticsRequest(BaseModel):
    """Request body when the user confirms or overrides column meanings."""

    confirmed_semantics: dict[str, str] = Field(default_factory=dict)
    domain: str | None = Field(default="retail")


app = FastAPI(
    title="Universal Dataset Quality Analyzer API",
    description=(
        "FastAPI integration layer connecting data ingestion, universal quality "
        "checks, profiling/semantics/domain rules, metrics, and reporting."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_callable(module_path: str, func_name: str, owner: str) -> Any | None:
    """Safely import a teammate's function without failing if not merged yet."""
    try:
        module = importlib.import_module(module_path)
    except ModuleNotFoundError:
        return None
    except Exception:
        return None
    return getattr(module, func_name, None)


def get_module_status() -> dict[str, dict[str, Any]]:
    """Check which member modules are currently importable."""
    checks = {
        "member1_data_loader": ("modules.data_loader", "load_dataset", "Member 1"),
        "member2_universal_checks": ("modules.universal_checks", "run_universal_checks", "Member 2"),
        "member3_profiler": ("modules.profiler", "profile_dataset", "Member 3"),
        "member3_semantic_engine": ("modules.semantic_engine", "detect_semantics", "Member 3"),
        "member3_retail_rules": ("modules.domain_rules.retail", "run_domain_rules", "Member 3"),
    }
    status: dict[str, dict[str, Any]] = {}
    for key, (mod_path, fn_name, owner) in checks.items():
        fn = _get_callable(mod_path, fn_name, owner)
        status[key] = {
            "owner": owner,
            "module": f"{mod_path}.{fn_name}",
            "available": fn is not None,
        }
    status["member4_quality_metrics"] = {
        "owner": "Member 4",
        "module": "modules.quality_metrics.calculate_quality_metrics",
        "available": True,
    }
    status["member4_report_generator"] = {
        "owner": "Member 4",
        "module": "modules.report_generator.generate_report",
        "available": True,
    }
    return status


def _require_callable(module_path: str, func_name: str, owner: str) -> Any:
    """Fetch a teammate's function or raise HTTP 503 with a clear message."""
    fn = _get_callable(module_path, func_name, owner)
    if fn is None:
        raise HTTPException(
            status_code=503,
            detail=(
                f"{owner} module is not integrated yet: "
                f"missing {module_path}.{func_name}."
            ),
        )
    return fn


def _call_load_dataset(load_fn: Any, file_path: Path, original_filename: str) -> tuple[Any, dict[str, Any]]:
    """Call Member 1's load_dataset(file_path) and normalize the returned metadata."""
    result = load_fn(str(file_path))
    if isinstance(result, tuple) and len(result) == 2:
        df, metadata = result
        meta_dict = dict(metadata) if isinstance(metadata, dict) else {}
    else:
        df = result
        meta_dict = {}

    meta_dict.setdefault("filename", original_filename)
    meta_dict["filename"] = original_filename
    meta_dict.setdefault("format", Path(original_filename).suffix.lstrip(".").lower())
    meta_dict.setdefault("row_count", int(len(df)))
    meta_dict.setdefault("column_count", int(len(df.columns)))
    meta_dict.setdefault("columns", [str(col) for col in df.columns])
    return df, meta_dict


def _call_domain_rules(
    domain_fn: Any,
    df: Any,
    domain: str,
    confirmed_semantics: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Call Member 3's run_domain_rules respecting its signature."""
    sig = inspect.signature(domain_fn)
    kwargs: dict[str, Any] = {}
    if "domain" in sig.parameters:
        kwargs["domain"] = domain
    if confirmed_semantics and "confirmed_semantics" in sig.parameters:
        kwargs["confirmed_semantics"] = confirmed_semantics
    return domain_fn(df.copy(), **kwargs)


def _normalize_universal_output(raw: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return {"findings": [], "cell_classifications": {}}
    return {
        **raw,
        "findings": raw.get("findings") or [],
        "cell_classifications": raw.get("cell_classifications") or {},
    }


def _normalize_profile_output(raw: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return {"columns": {}, "anomalies": []}
    return {
        **raw,
        "columns": raw.get("columns") or {},
        "anomalies": raw.get("anomalies") or [],
    }


def _normalize_semantic_output(raw: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return {"suggestions": []}
    return {
        **raw,
        "suggestions": raw.get("suggestions") or [],
    }


def _build_json_safe(value: Any) -> Any:
    """Convert numpy/pandas scalar values so FastAPI can serialize JSON cleanly."""
    if isinstance(value, dict):
        return {str(k): _build_json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_build_json_safe(v) for v in value]
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            return str(value)
    if value != value:  # NaN check without importing pandas/numpy
        return None
    return value


def _build_preview_rows(df: Any, limit: int = 5) -> list[dict[str, Any]]:
    """Return a small read-only sample of rows for the dashboard table."""
    try:
        sample = df.head(limit)
        records = sample.to_dict(orient="records")
        return _build_json_safe(records)
    except Exception:
        return []


def _format_response(
    analysis_id: str,
    metadata: dict[str, Any],
    universal_checks: dict[str, Any],
    profile: dict[str, Any],
    semantics: dict[str, Any],
    domain_results: dict[str, Any] | None,
    metrics: dict[str, Any],
    confirmed_semantics: dict[str, str],
    preview_rows: list[dict[str, Any]],
    warnings: list[str],
) -> dict[str, Any]:
    return _build_json_safe({
        "analysis_id": analysis_id,
        "analyzed_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "metadata": metadata,
        "preview_rows": preview_rows,
        "metrics": metrics,
        "universal_checks": universal_checks,
        "profile": profile,
        "semantics": semantics,
        "domain_results": domain_results,
        "confirmed_semantics": confirmed_semantics,
        "integration_warnings": warnings,
    })


@app.get("/api/health")
def health_check() -> dict[str, Any]:
    """Basic health check that also shows which member modules are connected."""
    modules = get_module_status()
    missing = [info["module"] for info in modules.values() if not info["available"]]
    return {
        "status": "ok",
        "missing_modules": missing,
        "modules": modules,
    }


@app.post("/api/analyze")
async def analyze_dataset(
    file: UploadFile = File(...),
    domain: str | None = Form(default=None),
) -> dict[str, Any]:
    """Upload a CSV/Excel dataset and run the full quality analysis pipeline."""
    filename = file.filename or ""
    suffix = Path(filename).suffix.lower()

    if not filename:
        raise HTTPException(status_code=400, detail="No file name provided.")
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported file format '{suffix or 'unknown'}'. "
                f"Allowed formats: {', '.join(sorted(ALLOWED_EXTENSIONS))}."
            ),
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds maximum allowed size ({MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)} MB).",
        )

    # Check required backend modules before doing analysis work.
    load_fn = _require_callable("modules.data_loader", "load_dataset", "Member 1")
    universal_fn = _require_callable(
        "modules.universal_checks", "run_universal_checks", "Member 2"
    )
    profile_fn = _require_callable("modules.profiler", "profile_dataset", "Member 3")
    semantic_fn = _require_callable(
        "modules.semantic_engine", "detect_semantics", "Member 3"
    )

    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(content)
            temp_path = Path(tmp.name)

        try:
            df, metadata = _call_load_dataset(load_fn, temp_path, filename)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        if temp_path and temp_path.exists():
            try:
                os.unlink(temp_path)
            except OSError:
                pass

    metadata["file_size_bytes"] = len(content)
    integration_warnings: list[str] = []

    # Run analytical engines on copies so the original DataFrame is never modified.
    universal_checks = _normalize_universal_output(universal_fn(df.copy()))
    profile = _normalize_profile_output(profile_fn(df.copy()))
    semantics = _normalize_semantic_output(semantic_fn(df.copy()))

    # Only run domain rules when the user explicitly selects a domain.
    # Semantic guesses never silently trigger business rules on their own.
    domain_results: dict[str, Any] | None = None
    selected_domain = (domain or "").strip().lower()
    if selected_domain:
        domain_fn = _get_callable(
            "modules.domain_rules.retail", "run_domain_rules", "Member 3"
        )
        if domain_fn is not None:
            domain_results = _call_domain_rules(domain_fn, df, domain=selected_domain)
        else:
            integration_warnings.append(
                "Member 3 domain rules module (modules.domain_rules.retail.run_domain_rules) "
                "is not integrated yet; universal checks completed without domain rules."
            )

    metrics = calculate_quality_metrics(
        universal_results=universal_checks,
        profile_results=profile,
        domain_results=domain_results,
        metadata=metadata,
    )

    analysis_id = uuid4().hex[:12]
    preview_rows = _build_preview_rows(df)
    response_payload = _format_response(
        analysis_id=analysis_id,
        metadata=metadata,
        universal_checks=universal_checks,
        profile=profile,
        semantics=semantics,
        domain_results=domain_results,
        metrics=metrics,
        confirmed_semantics={},
        preview_rows=preview_rows,
        warnings=integration_warnings,
    )

    ANALYSIS_STORE[analysis_id] = {
        "df": df.copy(),
        "result": response_payload,
    }
    return response_payload


@app.get("/api/analysis/{analysis_id}")
def get_analysis(analysis_id: str) -> dict[str, Any]:
    """Return a previously computed analysis result."""
    record = ANALYSIS_STORE.get(analysis_id)
    if not record:
        raise HTTPException(status_code=404, detail="Analysis session not found.")
    return record["result"]


@app.post("/api/analysis/{analysis_id}/confirm-semantics")
def confirm_semantics(
    analysis_id: str,
    payload: ConfirmSemanticsRequest,
) -> dict[str, Any]:
    """Save user-confirmed column meanings and optionally run domain rules."""
    record = ANALYSIS_STORE.get(analysis_id)
    if not record:
        raise HTTPException(status_code=404, detail="Analysis session not found.")

    df = record["df"]
    previous = record["result"]
    warnings: list[str] = []

    confirmed = {
        str(col): str(meaning).strip()
        for col, meaning in payload.confirmed_semantics.items()
        if str(meaning).strip()
    }

    # Update suggestion statuses so the dashboard reflects user confirmation.
    suggestions = []
    for item in (previous.get("semantics") or {}).get("suggestions") or []:
        updated = dict(item)
        col = str(updated.get("column", ""))
        if col in confirmed:
            updated["confirmed_type"] = confirmed[col]
            updated["needs_confirmation"] = False
            updated["status"] = "confirmed"
        suggestions.append(updated)
    updated_semantics = {**(previous.get("semantics") or {}), "suggestions": suggestions}

    # Re-run domain rules if a domain is active and Member 3's module exists.
    domain_results = previous.get("domain_results")
    selected_domain = (payload.domain or "").strip().lower()
    if selected_domain:
        domain_fn = _get_callable(
            "modules.domain_rules.retail", "run_domain_rules", "Member 3"
        )
        if domain_fn is not None:
            domain_results = _call_domain_rules(
                domain_fn,
                df,
                domain=selected_domain,
                confirmed_semantics=confirmed,
            )
        else:
            warnings.append(
                "Semantic confirmations saved, but Member 3 domain rules module "
                "(modules.domain_rules.retail.run_domain_rules) is not integrated yet."
            )
    else:
        domain_results = None

    # Recalculate metrics while keeping domain violations separate.
    metrics = calculate_quality_metrics(
        universal_results=previous["universal_checks"],
        profile_results=previous["profile"],
        domain_results=domain_results,
        metadata=previous["metadata"],
    )

    updated_result = _format_response(
        analysis_id=analysis_id,
        metadata=previous["metadata"],
        universal_checks=previous["universal_checks"],
        profile=previous["profile"],
        semantics=updated_semantics,
        domain_results=domain_results,
        metrics=metrics,
        confirmed_semantics=confirmed,
        preview_rows=previous.get("preview_rows") or [],
        warnings=warnings,
    )
    record["result"] = updated_result
    return updated_result


@app.get("/api/analysis/{analysis_id}/report")
def download_report(
    analysis_id: str,
    report_format: str = Query(default="csv", alias="format"),
) -> Response:
    """Download the generated analysis report as CSV, Excel, or PDF."""
    record = ANALYSIS_STORE.get(analysis_id)
    if not record:
        raise HTTPException(status_code=404, detail="Analysis session not found.")

    try:
        file_bytes = generate_report(record["result"], report_format=report_format)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    fmt = report_format.strip().lower()
    base_name = Path(record["result"]["metadata"].get("filename", "dataset")).stem

    if fmt == "csv":
        media_type = "text/csv; charset=utf-8"
        ext = "csv"
    elif fmt in {"excel", "xlsx"}:
        media_type = (
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        ext = "xlsx"
    else:
        media_type = "application/pdf"
        ext = "pdf"

    return Response(
        content=file_bytes,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{base_name}_quality_report.{ext}"'
        },
    )
