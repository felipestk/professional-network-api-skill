#!/usr/bin/env python3
"""Fetch posts for a profile username."""

from __future__ import annotations

import argparse

from common import RequestContext, ValidationError, ensure_nonempty, get_json, run_endpoint, success_payload

ENDPOINT = "/get-profile-posts"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch public profile posts from the professional-network-data provider."
    )
    parser.add_argument("--username", required=True, help="Profile username, for example 'adamselipsky'.")
    parser.add_argument(
        "--start",
        type=int,
        default=0,
        help="Pagination-like start offset, default: 0.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    input_data = {
        "username": ensure_nonempty(args.username, "username"),
        "start": args.start,
    }
    ctx = RequestContext(endpoint=ENDPOINT, input_data=input_data)

    def _execute():
        if input_data["start"] < 0:
            raise ValidationError("start must be 0 or greater")
        data = get_json(ENDPOINT, params=input_data)
        return success_payload(ENDPOINT, input_data, data)

    return run_endpoint(_execute, ctx)


if __name__ == "__main__":
    raise SystemExit(main())
