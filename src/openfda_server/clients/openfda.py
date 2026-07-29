"""Async client and query helpers for openFDA."""

from __future__ import annotations

import json
from typing import Any

import httpx

from openfda_server.constants.device_510k import DEVICE_510K_ENDPOINT, OPENFDA_API_BASE_URL

SEARCH_FIELD_QUERY_MAP = {
    "k_number": "k_number",
    "applicant": "applicant",
    "device_name": "device_name",
    "product_code": "product_code",
    "advisory_committee": "advisory_committee",
    "decision_code": "decision_code",
    "decision_description": "decision_description",
    "regulation_number": "openfda.regulation_number",
    "clearance_type": "clearance_type",
}


class OpenFDAClientError(Exception):
    """Raised when an openFDA request fails."""


class OpenFDAClient:
    """Small async client for read-only openFDA dataset access."""

    def __init__(self, base_url: str = OPENFDA_API_BASE_URL, timeout: float = 30.0) -> None:
        self._client = httpx.AsyncClient(base_url=base_url, timeout=timeout)

    async def close(self) -> None:
        await self._client.aclose()

    async def get_device_510k(self, *, params: dict[str, Any]) -> dict[str, Any]:
        try:
            response = await self._client.get(DEVICE_510K_ENDPOINT, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            detail = _extract_openfda_error(exc.response)
            raise OpenFDAClientError(detail) from exc
        except httpx.HTTPError as exc:
            raise OpenFDAClientError(f"Request to openFDA failed: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise OpenFDAClientError("openFDA returned invalid JSON.") from exc


def quote_openfda_value(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def build_search_query(filters: dict[str, Any], raw_search: str | None = None) -> str | None:
    clauses: list[str] = []

    for field_name in (
        "k_number",
        "applicant",
        "device_name",
        "product_code",
        "advisory_committee",
        "decision_code",
        "decision_description",
        "regulation_number",
        "clearance_type",
    ):
        value = filters.get(field_name)
        if value:
            query_field = SEARCH_FIELD_QUERY_MAP[field_name]
            clauses.append(f"{query_field}:{quote_openfda_value(str(value))}")

    date_pairs = (
        ("date_received", filters.get("date_received_from"), filters.get("date_received_to")),
        ("decision_date", filters.get("decision_date_from"), filters.get("decision_date_to")),
    )
    for field_name, start_value, end_value in date_pairs:
        if start_value or end_value:
            start = start_value or "19000101"
            end = end_value or "29991231"
            clauses.append(f"{field_name}:[{start} TO {end}]")

    if raw_search:
        clauses.append(f"({raw_search})")

    if not clauses:
        return None
    return " AND ".join(clauses)


def build_request_params(
    *,
    filters: dict[str, Any],
    raw_search: str | None = None,
    sort: str | None = None,
    limit: int | None = None,
    skip: int | None = None,
    count: str | None = None,
) -> dict[str, Any]:
    params: dict[str, Any] = {}
    search_query = build_search_query(filters, raw_search=raw_search)
    if search_query:
        params["search"] = search_query
    if sort:
        params["sort"] = sort
    if limit is not None:
        params["limit"] = limit
    if skip is not None:
        params["skip"] = skip
    if count:
        params["count"] = count
    return params


def summarize_510k_record(record: dict[str, Any]) -> dict[str, Any]:
    openfda = record.get("openfda") or {}
    return {
        "k_number": record.get("k_number"),
        "device_name": record.get("device_name"),
        "applicant": record.get("applicant"),
        "decision_date": record.get("decision_date"),
        "decision_code": record.get("decision_code"),
        "decision_description": record.get("decision_description"),
        "clearance_type": record.get("clearance_type"),
        "date_received": record.get("date_received"),
        "product_code": record.get("product_code"),
        "regulation_number": record.get("regulation_number") or openfda.get("regulation_number"),
        "advisory_committee": record.get("advisory_committee"),
        "advisory_committee_description": record.get("advisory_committee_description"),
        "openfda_device_class": openfda.get("device_class"),
        "openfda_medical_specialty_description": openfda.get("medical_specialty_description"),
    }


def summarize_search_response(data: dict[str, Any], *, include_raw: bool) -> dict[str, Any]:
    meta = data.get("meta", {})
    meta_results = meta.get("results", {})
    records = data.get("results", []) or []

    response: dict[str, Any] = {
        "dataset": "device_510k",
        "total": meta_results.get("total", len(records)),
        "skip": meta_results.get("skip", 0),
        "limit": meta_results.get("limit", len(records)),
        "count": len(records),
        "results": [summarize_510k_record(record) for record in records],
    }
    if include_raw:
        response["raw_results"] = records
    return response


def summarize_count_response(data: dict[str, Any]) -> dict[str, Any]:
    meta = data.get("meta", {})
    return {
        "dataset": "device_510k",
        "last_updated": meta.get("last_updated"),
        "results": data.get("results", []),
    }


def _extract_openfda_error(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except json.JSONDecodeError:
        return f"openFDA request failed with status {response.status_code}."

    error = payload.get("error") or {}
    message = error.get("message")
    code = error.get("code")
    if code and message:
        return f"openFDA error {code}: {message}"
    if message:
        return f"openFDA error: {message}"
    return f"openFDA request failed with status {response.status_code}."
