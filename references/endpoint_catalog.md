# Endpoint catalog

This file tracks the currently wrapped provider endpoints and provides a template for future additions.

## Implemented now

### 1. Search locations
- Method: `GET`
- Path: `/search-locations`
- Script: `scripts/search_locations.py`
- Typical use: resolve a `locationId` before job search
- Primary CLI args: `--keyword`

### 2. Search jobs
- Method: `GET`
- Path: `/search-jobs`
- Script: `scripts/search_jobs.py`
- Typical use: find jobs using keywords plus a resolved `locationId`
- Primary CLI args: `--keywords`, `--location-id`, `--date-posted`, `--sort`

### 3. Get profile posts
- Method: `GET`
- Path: `/get-profile-posts`
- Script: `scripts/get_profile_posts.py`
- Typical use: retrieve posts for a username
- Primary CLI args: `--username`, `--start`

### 4. Search people by LinkedIn search URL
- Method: `POST`
- Path: `/search-people-by-url`
- Script: `scripts/search_people_by_url.py`
- Typical use: submit a LinkedIn people-search URL and retrieve structured results
- Primary CLI args: `--url` or `--url-file`
- Note: current validation is for regular LinkedIn people-search URLs; Sales Navigator support is not assumed

### 5. Get profile post and comments
- Method: `GET`
- Path: `/get-profile-post-and-comments`
- Script: `scripts/get_profile_post_and_comments.py`
- Typical use: retrieve a single post plus comments via URN
- Primary CLI args: `--urn`

## Mini-checklist for a new endpoint

1. Identify the exact HTTP method and path.
2. Identify known required and optional arguments.
3. Decide whether the endpoint should be `GET` or `POST` in the wrapper.
4. Add a thin wrapper under `scripts/`.
5. Reuse `scripts/common.py` for auth, JSON handling, and errors.
6. Add CLI validation with `argparse`.
7. Update `SKILL.md` usage examples.
8. Update this catalog.
9. Test one success case.
10. Test one validation failure and one upstream failure.

## Template for future additions

### <Endpoint name>
- Method: `<GET|POST|PUT|DELETE>`
- Path: `/<path>`
- Script: `scripts/<script_name>.py`
- Typical use: `<what the endpoint is for>`
- Required args: `<arg list>`
- Optional args: `<arg list>`
- Notes: `<provider quirks, pagination, caveats, auth assumptions>`
