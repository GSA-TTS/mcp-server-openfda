"""Input models for the openFDA device 510(k) tools."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from openfda_server.constants.device_510k import (
    COMMON_COUNT_FIELDS,
    COMMON_SEARCH_FIELDS,
    DEFAULT_COUNT_LIMIT,
    DEFAULT_SEARCH_LIMIT,
    MAX_COUNT_LIMIT,
    MAX_SEARCH_LIMIT,
    MAX_SKIP,
)


def _normalize_date_value(value: str | date | datetime | None) -> str | None:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date().strftime("%Y%m%d")
    if isinstance(value, date):
        return value.strftime("%Y%m%d")

    text = str(value).strip()
    if not text:
        return None

    for fmt in ("%Y-%m-%d", "%Y%m%d"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y%m%d")
        except ValueError:
            continue

    raise ValueError("Dates must be in YYYY-MM-DD or YYYYMMDD format.")


class OpenFDABaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Get510kInput(OpenFDABaseModel):
    k_number: str = Field(description="FDA 510(k) submission number, for example K251300.")
    include_raw: bool = Field(default=False, description="Include the full raw openFDA record in the response.")


class Search510kInput(OpenFDABaseModel):
    k_number: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["k_number"])
    applicant: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["applicant"])
    device_name: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["device_name"])
    product_code: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["product_code"])
    advisory_committee: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["advisory_committee"])
    decision_code: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["decision_code"])
    decision_description: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["decision_description"])
    regulation_number: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["regulation_number"])
    clearance_type: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["clearance_type"])
    date_received_from: str | None = Field(default=None, description="Start of the FDA received date range.")
    date_received_to: str | None = Field(default=None, description="End of the FDA received date range.")
    decision_date_from: str | None = Field(default=None, description="Start of the decision date range.")
    decision_date_to: str | None = Field(default=None, description="End of the decision date range.")
    search: str | None = Field(default=None, description="Optional raw openFDA search expression to combine with structured filters.")
    sort: str | None = Field(default=None, description="Optional sort clause such as decision_date:desc.")
    limit: int = Field(default=DEFAULT_SEARCH_LIMIT, ge=1, le=MAX_SEARCH_LIMIT, description="Maximum number of results to return.")
    skip: int = Field(default=0, ge=0, le=MAX_SKIP, description="Number of records to skip for pagination.")
    include_raw: bool = Field(default=False, description="Include raw openFDA records alongside normalized summaries.")

    @field_validator("date_received_from", "date_received_to", "decision_date_from", "decision_date_to", mode="before")
    @classmethod
    def normalize_dates(cls, value: str | date | datetime | None) -> str | None:
        return _normalize_date_value(value)

    @model_validator(mode="after")
    def validate_ranges(self) -> "Search510kInput":
        if self.date_received_from and self.date_received_to and self.date_received_from > self.date_received_to:
            raise ValueError("date_received_from must be on or before date_received_to.")
        if self.decision_date_from and self.decision_date_to and self.decision_date_from > self.decision_date_to:
            raise ValueError("decision_date_from must be on or before decision_date_to.")
        return self

    def to_filters(self) -> dict[str, Any]:
        return self.model_dump(
            exclude_none=True,
            exclude={"search", "sort", "limit", "skip", "include_raw"},
        )


class Count510kInput(OpenFDABaseModel):
    count_by: str = Field(description="Field to aggregate on, for example product_code or applicant.")
    k_number: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["k_number"])
    applicant: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["applicant"])
    device_name: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["device_name"])
    product_code: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["product_code"])
    advisory_committee: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["advisory_committee"])
    decision_code: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["decision_code"])
    decision_description: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["decision_description"])
    regulation_number: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["regulation_number"])
    clearance_type: str | None = Field(default=None, description=COMMON_SEARCH_FIELDS["clearance_type"])
    date_received_from: str | None = Field(default=None, description="Start of the FDA received date range.")
    date_received_to: str | None = Field(default=None, description="End of the FDA received date range.")
    decision_date_from: str | None = Field(default=None, description="Start of the decision date range.")
    decision_date_to: str | None = Field(default=None, description="End of the decision date range.")
    search: str | None = Field(default=None, description="Optional raw openFDA search expression to combine with structured filters.")
    limit: int = Field(default=DEFAULT_COUNT_LIMIT, ge=1, le=MAX_COUNT_LIMIT, description="Maximum number of count buckets to return.")

    @field_validator("date_received_from", "date_received_to", "decision_date_from", "decision_date_to", mode="before")
    @classmethod
    def normalize_dates(cls, value: str | date | datetime | None) -> str | None:
        return _normalize_date_value(value)

    @field_validator("count_by")
    @classmethod
    def validate_count_by(cls, value: str) -> str:
        if value not in COMMON_COUNT_FIELDS:
            supported = ", ".join(sorted(COMMON_COUNT_FIELDS))
            raise ValueError(f"count_by must be one of: {supported}")
        return value

    @model_validator(mode="after")
    def validate_ranges(self) -> "Count510kInput":
        if self.date_received_from and self.date_received_to and self.date_received_from > self.date_received_to:
            raise ValueError("date_received_from must be on or before date_received_to.")
        if self.decision_date_from and self.decision_date_to and self.decision_date_from > self.decision_date_to:
            raise ValueError("decision_date_from must be on or before decision_date_to.")
        return self

    def to_filters(self) -> dict[str, Any]:
        return self.model_dump(
            exclude_none=True,
            exclude={"count_by", "search", "limit"},
        )


class Fields510kInput(OpenFDABaseModel):
    category: str = Field(default="common", description="Field catalog to return: common or all.")

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str) -> str:
        normalized = value.lower()
        if normalized not in {"common", "all"}:
            raise ValueError("category must be either 'common' or 'all'.")
        return normalized

