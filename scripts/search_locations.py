#!/usr/bin/env python3
"""Resolve likely location IDs for use with job search."""

from __future__ import annotations

import argparse

from common import RequestContext, ensure_nonempty, get_json, run_endpoint, success_payload

ENDPOINT = "/search-locations"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search locations and surface likely location IDs for job search."
    )
    parser.add_argument("--keyword", required=True, help="Location keyword, for example 'berlin'.")
    return parser


def _extract_likely_location_ids(data):
    likely = []
    if isinstance(data, list):
        candidates = data
    elif isinstance(data, dict):
        candidates = []
        for key in ("data", "results", "items", "locations"):
            value = data.get(key)
            if isinstance(value, list):
                candidates = value
                break
    else:
        candidates = []

    for item in candidates:
        if isinstance(item, dict):
            location_id = item.get("locationId") or item.get("id") or item.get("urn")
            if location_id is not None:
                likely.append(location_id)
    return likely


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    input_data = {"keyword": ensure_nonempty(args.keyword, "keyword")}
    ctx = RequestContext(endpoint=ENDPOINT, input_data=input_data)

    def _execute():
        data = get_json(ENDPOINT, params=input_data)
        payload = success_payload(ENDPOINT, input_data, data)
        payload["likelyLocationIds"] = _extract_likely_location_ids(data)
        return payload

    return run_endpoint(_execute, ctx)


if __name__ == "__main__":
    raise SystemExit(main())
