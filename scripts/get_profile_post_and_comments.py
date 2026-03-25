#!/usr/bin/env python3
"""Fetch a post and its comments using a provider urn."""

from __future__ import annotations

import argparse

from common import RequestContext, ensure_nonempty, get_json, run_endpoint, success_payload

ENDPOINT = "/get-profile-post-and-comments"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch a profile post and its comments from the provider."
    )
    parser.add_argument("--urn", required=True, help="Post URN, for example '7181285160586211328'.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    input_data = {"urn": ensure_nonempty(args.urn, "urn")}
    ctx = RequestContext(endpoint=ENDPOINT, input_data=input_data)

    def _execute():
        data = get_json(ENDPOINT, params=input_data)
        return success_payload(ENDPOINT, input_data, data)

    return run_endpoint(_execute, ctx)


if __name__ == "__main__":
    raise SystemExit(main())
