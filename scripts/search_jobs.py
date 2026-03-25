#!/usr/bin/env python3
"""Search jobs from the professional-network-data provider."""

from __future__ import annotations

import argparse
import sys

from common import RequestContext, ensure_nonempty, get_json, run_endpoint, success_payload

ENDPOINT = "/search-jobs"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search jobs using the professional-network-data RapidAPI provider."
    )
    parser.add_argument("--keywords", required=True, help="Search keywords, for example 'golang'.")
    parser.add_argument("--location-id", required=True, help="Resolved locationId, for example '92000000'.")
    parser.add_argument(
        "--date-posted",
        default="anyTime",
        help="Date filter understood by the provider, default: anyTime.",
    )
    parser.add_argument(
        "--sort",
        default="mostRelevant",
        help="Sort order understood by the provider, default: mostRelevant.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    input_data = {
        "keywords": ensure_nonempty(args.keywords, "keywords"),
        "locationId": ensure_nonempty(args.location_id, "location-id"),
        "datePosted": ensure_nonempty(args.date_posted, "date-posted"),
        "sort": ensure_nonempty(args.sort, "sort"),
    }
    ctx = RequestContext(endpoint=ENDPOINT, input_data=input_data)

    def _execute():
        data = get_json(ENDPOINT, params=input_data)
        return success_payload(ENDPOINT, input_data, data)

    return run_endpoint(_execute, ctx)


if __name__ == "__main__":
    raise SystemExit(main())
