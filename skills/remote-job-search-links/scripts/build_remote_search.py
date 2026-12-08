"""Build remote job board bookmarks from a local JSON search brief."""

import argparse
import json
from pathlib import Path
from urllib.parse import quote, urlencode

COUNTRIES = {
    "canada": ("Canada", "l-canada", "remote-canada-jobs"),
    "united kingdom": ("United Kingdom", "l-uk", "remote-uk-jobs"),
    "united states": ("United States", "l-usa", "remote-usa-jobs"),
}
ALIASES = {
    "ca": "canada",
    "gb": "united kingdom",
    "uk": "united kingdom",
    "us": "united states",
    "usa": "united states",
    "u.s.": "united states",
    "u.s.a.": "united states",
}
FIELDS = {"roles", "work_regions", "required", "excluded", "working_hours"}


def text_list(brief, name, required=False):
    items = brief.get(name, [])
    if not isinstance(items, list) or (required and not items):
        qualifier = "a nonempty" if required else "an"
        raise ValueError(f"{name} must be {qualifier} array of strings")
    seen = set()
    clean = []
    for item in items:
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{name} must contain nonempty strings")
        if any(ord(character) < 32 or ord(character) == 127 for character in item):
            raise ValueError(f"{name} must contain single-line text without control characters")
        item = item.strip()
        if name != "working_hours" and '"' in item:
            raise ValueError(f'{name} must contain plain text without double quotes')
        if item.casefold() not in seen:
            clean.append(item)
            seen.add(item.casefold())
    return clean


def markdown(text):
    return "".join("\\" + character if character in r"\`*_|<>[]" else character for character in text)


def region_links(regions, query):
    seen = set()
    for region in regions:
        key = ALIASES.get(region.casefold(), region.casefold())
        if key in seen:
            continue
        seen.add(key)
        country = COUNTRIES.get(key)
        place = country[0] if country else region
        params = urlencode({"keywords": query, "location": place, "f_WT": "2"}, quote_via=quote)
        linkedin = f"[Open](https://www.linkedin.com/jobs/search/?{params})"
        if country:
            remotive = f"[Browse](https://remotive.com/remote-jobs/{country[1]})"
            nomads = f"[Browse](https://www.workingnomads.com/{country[2]})"
        else:
            remotive = nomads = "No verified country link"
        yield f"| {markdown(place)} | {linkedin} | {remotive} | {nomads} |"


def build(brief):
    if not isinstance(brief, dict):
        raise ValueError("brief must be a JSON object")
    if brief.keys() - FIELDS:
        raise ValueError("unexpected brief field: " + ", ".join(sorted(brief.keys() - FIELDS)))
    roles = text_list(brief, "roles", required=True)
    regions = text_list(brief, "work_regions", required=True)
    required = text_list(brief, "required")
    excluded = text_list(brief, "excluded")
    hours = text_list(brief, "working_hours")
    if {item.casefold() for item in roles + required} & {item.casefold() for item in excluded}:
        raise ValueError("a role or required term cannot also be excluded")
    role_query = " OR ".join(f'"{item}"' for item in roles)
    parts = [f"({role_query})" if len(roles) > 1 else role_query]
    parts.extend(f'AND "{item}"' for item in required)
    parts.extend(f'NOT "{item}"' for item in excluded)
    query = " ".join(parts)
    lines = [
        "# Remote job search links",
        "",
        f"Roles: {markdown(', '.join(roles))}",
        f"Must include: {markdown(', '.join(required)) if required else 'None specified'}",
        f"Exclude: {markdown(', '.join(excluded)) if excluded else 'None specified'}",
        f"Working hours to check: {markdown('; '.join(hours)) if hours else 'None specified'}",
        "",
        "| Work location | LinkedIn · Remote | Remotive · location browse | Working Nomads · location browse |",
        "| --- | --- | --- | --- |",
        *region_links(regions, query),
        "",
        "Confirm LinkedIn kept the Remote filter after opening the link. On the browse pages, apply the role and keyword criteria yourself.",
        "Check each posting's hiring location, work authorization and working-hours requirements before applying.",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path, help="Local UTF-8 JSON search brief")
    args = parser.parse_args()
    try:
        report = build(json.loads(args.brief.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as error:
        parser.exit(2, f"Error: {error}\n")
    print(report)


if __name__ == "__main__":
    main()
