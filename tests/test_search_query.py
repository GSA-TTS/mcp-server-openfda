"""Tests for openFDA search-query construction and URL encoding.

openFDA's query DSL uses spaces inside range (``[a TO b]``) and boolean
(``a AND b``) expressions. In a URL those spaces are what encode to ``+``.
If the query string is built with literal ``+`` characters instead, an HTTP
client percent-encodes them to ``%2B`` and openFDA receives literal plus
signs, which breaks the query.
"""

from __future__ import annotations

import httpx

from openfda_server.clients.openfda import build_request_params, build_search_query
from openfda_server.constants.device_510k import (
    DEVICE_510K_ENDPOINT,
    OPENFDA_API_BASE_URL,
)


def test_clause_join_uses_spaces_not_plus() -> None:
    query = build_search_query({"device_name": "catheter", "decision_code": "SESE"})
    assert query is not None
    assert " AND " in query
    assert "+AND+" not in query


def test_date_range_uses_spaces_not_plus() -> None:
    query = build_search_query(
        {"date_received_from": "20200101", "date_received_to": "20201231"}
    )
    assert query is not None
    assert "date_received:[20200101 TO 20201231]" in query
    assert "+TO+" not in query


def test_wire_url_does_not_percent_encode_joiners() -> None:
    params = build_request_params(
        filters={
            "device_name": "catheter",
            "decision_code": "SESE",
            "date_received_from": "20200101",
            "date_received_to": "20201231",
        },
        limit=1,
    )
    url = str(
        httpx.Request(
            "GET", OPENFDA_API_BASE_URL + DEVICE_510K_ENDPOINT, params=params
        ).url
    )
    # Spaces in the DSL encode to '+'; a literal '+' would encode to '%2B'
    # and openFDA would reject the request.
    assert "%2B" not in url
    assert "+AND+" in url
    assert "+TO+" in url
