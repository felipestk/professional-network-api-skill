---
name: professional-network-data
description: Use this skill when you need structured data from the RapidAPI provider professional-network-data.p.rapidapi.com, including job search, location ID lookup, profile posts, LinkedIn people-search URL resolution, and post comment retrieval. Do not use it for general web browsing, unrelated job boards, unsupported provider endpoints, or tasks that require an interactive browser session or account login.
---

# Professional Network Data

This skill provides a small, Python-first wrapper around the RapidAPI provider `professional-network-data.p.rapidapi.com`.

Use it for:
- searching jobs on the provider
- resolving `locationId` values before job searches
- fetching a public profile's posts
- searching people from a LinkedIn people-search URL
- fetching a specific post with its comments

Do not use it for:
- general internet research or browsing
- other job boards or unrelated APIs
- provider endpoints that are not yet wrapped by a script in this skill
- actions that require a browser login, cookies, or manual authentication flows

## Secrets

Never hardcode the RapidAPI key.

Supported secret inputs:
- `RAPIDAPI_KEY`: the API key value directly
- `RAPIDAPI_KEY_FILE`: path to a file containing only the API key

Resolution order used by all scripts:
1. `RAPIDAPI_KEY`
2. `RAPIDAPI_KEY_FILE`
3. fail with a clear error if neither is set

Example:

```bash
export RAPIDAPI_KEY_FILE="$HOME/.config/rapidapi/professional-network-data.key"
chmod 600 "$RAPIDAPI_KEY_FILE"
```

Keep the key file out of version control.

## Agent guidance

- Prefer exact, minimal parameters.
- Resolve `locationId` with `search_locations.py` before `search_jobs.py` when the ID is unknown.
- Avoid repeated duplicate calls with the same parameters unless the user asked you to retry.
- Summarize results for the user instead of dumping large JSON unless they asked for raw output.
- If the provider response is sparse, partial, or unclear, say so explicitly.
- Do not assume support for endpoints that are not wrapped here.
- For `search-people-by-url`, the example input is a regular LinkedIn people-search URL, not obviously a Sales Navigator URL. Do not assume Sales Navigator URLs are supported unless the provider documents that explicitly.

## Scripts

### Resolve a location ID

Use this first when a job search needs a `locationId`.

```bash
python scripts/search_locations.py --keyword berlin
```

### Search jobs

```bash
python scripts/search_jobs.py \
  --keywords golang \
  --location-id 92000000 \
  --date-posted anyTime \
  --sort mostRelevant
```

### Get profile posts

```bash
python scripts/get_profile_posts.py --username adamselipsky --start 0
```

### Search people by LinkedIn search URL

```bash
python scripts/search_people_by_url.py \
  --url 'https://www.linkedin.com/search/results/people/?currentCompany=%5B%221035%22%5D&geoUrn=%5B%22103644278%22%5D&keywords=max&origin=FACETED_SEARCH&sid=%3AB5'
```

You can also pass a file containing the URL:

```bash
python scripts/search_people_by_url.py --url-file /tmp/linkedin_search_url.txt
```

### Get a post and its comments

```bash
python scripts/get_profile_post_and_comments.py --urn 7181285160586211328
```

## Output conventions

All scripts return machine-readable JSON.

Success shape:

```json
{
  "ok": true,
  "endpoint": "...",
  "input": {},
  "data": {}
}
```

Error shape:

```json
{
  "ok": false,
  "endpoint": "...",
  "error": {
    "type": "...",
    "message": "...",
    "status": 400
  }
}
```

## Expanding the skill

To add another provider endpoint:
1. define the method and path
2. add a thin wrapper script under `scripts/`
3. reuse `scripts/common.py`
4. add an example here
5. update `references/api_notes.md`
6. update `references/endpoint_catalog.md`
