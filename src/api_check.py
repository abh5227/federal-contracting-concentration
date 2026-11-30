"""Check 14 (optional): obligations by awarding agency from the USAspending v2 API.

Endpoint (per the API contract in fedspendingtransparency/usaspending-api,
api_contracts/contracts/v2/search/spending_by_category/awarding_agency.md):

    POST https://api.usaspending.gov/api/v2/search/spending_by_category/awarding_agency/

At spending_level "transactions" (the default) each agency's `amount` is the
sum of transaction federal_action_obligation with action_date inside the
time period - the same definition as summing the archive file. The archive's
"Contracts" file holds every FPDS transaction (contract awards AND IDVs), so
all 12 procurement award type codes are requested.

Network is used only when the pipeline is run with --api-check. The response
is cached under data/external/ so the reconciliation can be rerun offline.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from . import config

ENDPOINT = "https://api.usaspending.gov/api/v2/search/spending_by_category/awarding_agency/"
DOCS_URL = ("https://github.com/fedspendingtransparency/usaspending-api/blob/master/usaspending_api/"
            "api_contracts/contracts/v2/search/spending_by_category/awarding_agency.md")
CONTRACT_CODES = ["A", "B", "C", "D"]
IDV_CODES = ["IDV_A", "IDV_B", "IDV_B_A", "IDV_B_B", "IDV_B_C", "IDV_C", "IDV_D", "IDV_E"]
MAX_ATTEMPTS = 3


def cache_path(fiscal_year: int) -> Path:
    return config.EXTERNAL_DIR / f"usaspending_api_awarding_agency_fy{fiscal_year}.json"


def request_body(fiscal_year: int, page: int) -> dict:
    return {
        "filters": {
            "time_period": [{"start_date": f"{fiscal_year - 1}-10-01", "end_date": f"{fiscal_year}-09-30",
                             "date_type": "action_date"}],
            "award_type_codes": CONTRACT_CODES + IDV_CODES,
        },
        "spending_level": "transactions",
        "limit": 100,
        "page": page,
    }


def fetch(fiscal_year: int, log=print) -> dict:
    """Call the API (paging until hasNext is false) and cache the raw response text."""
    import requests

    pages = []
    page = 1
    while True:
        body = request_body(fiscal_year, page)
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                r = requests.post(ENDPOINT, json=body, timeout=120)
                r.raise_for_status()
                text = r.text
                payload = _parse(text)
                break
            except Exception as e:  # noqa: BLE001 - any failure counts as an attempt
                log(f"  API attempt {attempt}/{MAX_ATTEMPTS} for page {page} failed: {e}")
                if attempt == MAX_ATTEMPTS:
                    raise
                time.sleep(5 * attempt)
        pages.append({"request": body, "response_text": text})
        if not payload.get("page_metadata", {}).get("hasNext"):
            break
        page += 1
    cached = {"endpoint": ENDPOINT, "docs": DOCS_URL,
              "retrieved_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "pages": pages}
    config.EXTERNAL_DIR.mkdir(parents=True, exist_ok=True)
    cache_path(fiscal_year).write_text(json.dumps(cached, indent=1), encoding="utf-8")
    return _with_results(cached)


def _parse(text: str) -> dict:
    # Amounts arrive as JSON numbers; parse them straight to Decimal, never float.
    return json.loads(text, parse_float=Decimal, parse_int=Decimal)


def _with_results(cached: dict) -> dict:
    results = []
    for p in cached["pages"]:
        results.extend(_parse(p["response_text"]).get("results", []))
    return {**cached, "results": results}


def load_cached(fiscal_year: int) -> dict | None:
    p = cache_path(fiscal_year)
    return _with_results(json.loads(p.read_text(encoding="utf-8"))) if p.exists() else None
