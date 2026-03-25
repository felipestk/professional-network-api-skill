# API notes

## Base provider

- Base URL: `https://professional-network-data.p.rapidapi.com`
- Host header: `x-rapidapi-host: professional-network-data.p.rapidapi.com`
- Auth header: `x-rapidapi-key: <secret>`
- Content type: `application/json`

## Secret handling

All scripts use this resolution order:
1. `RAPIDAPI_KEY`
2. `RAPIDAPI_KEY_FILE`
3. fail with a clear error

Recommended practice:
- store the key outside the repository
- keep key files permission-restricted
- avoid printing environment variables in shell history or logs
- add secret file paths to `.gitignore` when appropriate

Example `.gitignore` additions:

```gitignore
.env
*.key
secrets/
```

## Endpoints implemented in this skill

### GET `/search-locations`

Purpose:
- resolve likely location identifiers before calling job search

Arguments:
- required: `keyword`
- optional: none in this wrapper

Script:
- `scripts/search_locations.py`

### GET `/search-jobs`

Purpose:
- search provider jobs

Arguments:
- required: `keywords`, `locationId`
- optional in this wrapper: `datePosted`, `sort`

Script:
- `scripts/search_jobs.py`

### GET `/get-profile-posts`

Purpose:
- fetch profile posts for a username

Arguments:
- required: `username`
- optional: `start` with default `0`

Notes:
- `start` behaves like a pagination offset
- this wrapper validates that `start >= 0`

Script:
- `scripts/get_profile_posts.py`

### POST `/search-people-by-url`

Purpose:
- search people by submitting a LinkedIn people-search URL

Arguments:
- required JSON body field: `url`

Notes:
- this wrapper accepts `--url` or `--url-file`
- it validates that the input looks like a LinkedIn people-search URL
- it does not claim Sales Navigator URL support

Script:
- `scripts/search_people_by_url.py`

### GET `/get-profile-post-and-comments`

Purpose:
- fetch a post and its comments by URN

Arguments:
- required: `urn`

Script:
- `scripts/get_profile_post_and_comments.py`

## Output shape

Success:

```json
{
  "ok": true,
  "endpoint": "/search-jobs",
  "input": {
    "keywords": "golang",
    "locationId": "92000000"
  },
  "data": {}
}
```

Error:

```json
{
  "ok": false,
  "endpoint": "/search-jobs",
  "error": {
    "type": "api_error",
    "message": "Upstream API returned HTTP 429",
    "status": 429
  }
}
```

## Extending the skill

To add more provider endpoints later:
- keep request logic in `scripts/common.py`
- add a thin wrapper script per endpoint
- validate only what you actually know from provider docs or examples
- update `SKILL.md` examples
- update `references/endpoint_catalog.md`
- test both success and failure cases
