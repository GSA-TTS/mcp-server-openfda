"""Constants for the openFDA device 510(k) dataset."""

OPENFDA_API_BASE_URL = "https://api.fda.gov"
DEVICE_510K_ENDPOINT = "/device/510k.json"

DEFAULT_SEARCH_LIMIT = 10
MAX_SEARCH_LIMIT = 100
DEFAULT_COUNT_LIMIT = 25
MAX_COUNT_LIMIT = 100
MAX_SKIP = 25000

COMMON_SEARCH_FIELDS: dict[str, str] = {
    "k_number": "FDA 510(k) submission number, for example K251300.",
    "applicant": "Submitting company or organization name.",
    "device_name": "Reported device name for the 510(k) record.",
    "product_code": "FDA product code for the device type.",
    "advisory_committee": "Two-letter advisory committee code, for example HO.",
    "advisory_committee_description": "Human-readable advisory committee description.",
    "decision_code": "FDA decision code, for example SESE.",
    "decision_description": "Human-readable FDA decision description.",
    "regulation_number": "CFR regulation number, for example 880.6850.",
    "clearance_type": "510(k) clearance type, for example Traditional.",
    "date_received": "Date the submission was received by FDA.",
    "decision_date": "Date the FDA decision was issued.",
    "state": "Applicant state or province.",
    "city": "Applicant city.",
    "country_code": "Applicant country code.",
    "openfda.device_class": "Normalized device class from the openFDA enrichment block.",
    "openfda.medical_specialty_description": "Normalized medical specialty description.",
}

COMMON_COUNT_FIELDS: dict[str, str] = {
    "applicant": "Count submissions grouped by applicant.",
    "product_code": "Count submissions grouped by product code.",
    "advisory_committee": "Count submissions grouped by advisory committee code.",
    "advisory_committee_description": "Count submissions grouped by advisory committee description.",
    "decision_code": "Count submissions grouped by FDA decision code.",
    "decision_description": "Count submissions grouped by decision description.",
    "clearance_type": "Count submissions grouped by clearance type.",
    "state": "Count submissions grouped by applicant state.",
    "country_code": "Count submissions grouped by applicant country code.",
    "openfda.device_class": "Count submissions grouped by normalized device class.",
    "openfda.medical_specialty_description": "Count submissions grouped by normalized medical specialty.",
}

STRUCTURED_FILTER_FIELDS: tuple[str, ...] = (
    "k_number",
    "applicant",
    "device_name",
    "product_code",
    "advisory_committee",
    "decision_code",
    "decision_description",
    "regulation_number",
    "clearance_type",
)

DATE_FILTER_FIELDS: tuple[str, ...] = ("date_received", "decision_date")

TOOL_FIELD_CATEGORIES: dict[str, dict[str, str]] = {
    "common_search": COMMON_SEARCH_FIELDS,
    "common_count": COMMON_COUNT_FIELDS,
    "all": {**COMMON_SEARCH_FIELDS, **COMMON_COUNT_FIELDS},
}

