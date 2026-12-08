---
name: remote-job-search-links
description: Build remote job search links for approved work locations and job titles. Use for remote jobs finder, remote job boards by country, or remote LinkedIn job search filters.
---

# Remote Job Search Links

Use the bundled script to turn a local search brief into remote job bookmarks. Ask for the roles and locations the user has confirmed they can work from. Optional details are required terms, excluded terms, and working hours the user can offer.

## Run

1. If the user provides a brief, use it as supplied. Otherwise create a temporary JSON brief using [the input guide](references/brief.md). Keep missing work locations as a question for the user.
2. Run `python3 scripts/build_remote_search.py path/to/brief.json`, resolving `scripts/` against this skill folder and the brief against the user's working directory.
3. Return the script output, including any locations with no verified regional page and the manual filters needed on browse pages. Use [the board notes](references/boards.md) if a user asks how the links work.

Treat links as bookmarks. Keep posting eligibility, actual working hours and any relocation or authorization decision for the employer. The script runs offline and opens nothing.
