"""MCP tools for the openFDA device 510(k) dataset."""

from __future__ import annotations

import json

from fastmcp import FastMCP

from openfda_server.clients.openfda import (
    OpenFDAClient,
    OpenFDAClientError,
    build_request_params,
    summarize_count_response,
    summarize_search_response,
    summarize_510k_record,
)
from openfda_server.constants.device_510k import COMMON_COUNT_FIELDS, COMMON_SEARCH_FIELDS
from openfda_server.models.device_510k import (
    Count510kInput,
    Fields510kInput,
    Get510kInput,
    Search510kInput,
)


def register_device_510k_tools(mcp: FastMCP) -> None:
    """Register the first-pass read-only tools for the 510(k) dataset."""

    @mcp.tool(
        name="openfda_510k_get",
        annotations={
            "title": "Get openFDA 510(k) Record",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def openfda_510k_get(params: Get510kInput) -> str:
        """Fetch a single 510(k) record by its FDA submission number."""
        client = OpenFDAClient()
        try:
            request_params = build_request_params(
                filters={"k_number": params.k_number},
                limit=1,
            )
            data = await client.get_device_510k(params=request_params)
            records = data.get("results", [])
            if not records:
                return json.dumps(
                    {
                        "dataset": "device_510k",
                        "k_number": params.k_number,
                        "message": "No 510(k) record found for the given k_number.",
                    },
                    indent=2,
                )

            record = records[0]
            payload = {
                "dataset": "device_510k",
                "record": summarize_510k_record(record),
            }
            if params.include_raw:
                payload["raw_record"] = record
            return json.dumps(payload, indent=2)
        except OpenFDAClientError as exc:
            return json.dumps({"error": str(exc)}, indent=2)
        finally:
            await client.close()

    @mcp.tool(
        name="openfda_510k_search",
        annotations={
            "title": "Search openFDA 510(k) Records",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def openfda_510k_search(params: Search510kInput) -> str:
        """Search the 510(k) dataset with structured filters and optional raw search syntax."""
        client = OpenFDAClient()
        try:
            request_params = build_request_params(
                filters=params.to_filters(),
                raw_search=params.search,
                sort=params.sort,
                limit=params.limit,
                skip=params.skip,
            )
            data = await client.get_device_510k(params=request_params)
            return json.dumps(
                summarize_search_response(data, include_raw=params.include_raw),
                indent=2,
            )
        except OpenFDAClientError as exc:
            return json.dumps({"error": str(exc)}, indent=2)
        finally:
            await client.close()

    @mcp.tool(
        name="openfda_510k_count",
        annotations={
            "title": "Count openFDA 510(k) Records",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
    async def openfda_510k_count(params: Count510kInput) -> str:
        """Return grouped counts for the 510(k) dataset using the openFDA count parameter."""
        client = OpenFDAClient()
        try:
            request_params = build_request_params(
                filters=params.to_filters(),
                raw_search=params.search,
                count=params.count_by,
                limit=params.limit,
            )
            data = await client.get_device_510k(params=request_params)
            return json.dumps(summarize_count_response(data), indent=2)
        except OpenFDAClientError as exc:
            return json.dumps({"error": str(exc)}, indent=2)
        finally:
            await client.close()

    @mcp.tool(
        name="openfda_510k_fields",
        annotations={
            "title": "List openFDA 510(k) Fields",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    )
    async def openfda_510k_fields(params: Fields510kInput) -> str:
        """Return the curated field catalog supported by this server for the 510(k) dataset."""
        if params.category == "all":
            payload = {
                "category": "all",
                "search_fields": COMMON_SEARCH_FIELDS,
                "count_fields": COMMON_COUNT_FIELDS,
            }
        else:
            payload = {
                "category": "common",
                "search_fields": COMMON_SEARCH_FIELDS,
                "count_fields": COMMON_COUNT_FIELDS,
            }
        return json.dumps(payload, indent=2)
