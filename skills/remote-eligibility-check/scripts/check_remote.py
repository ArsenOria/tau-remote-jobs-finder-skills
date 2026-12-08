"""Classify location and schedule evidence in a supplied remote job posting."""

import argparse
import json
from pathlib import Path
import re

COUNTRY_NAMES = {
    "canada": "Canada",
    "united states": "United States",
    "us": "United States",
    "u.s.": "United States",
    "usa": "United States",
    "united kingdom": "United Kingdom",
    "uk": "United Kingdom",
    "u.k.": "United Kingdom",
}
SUBDIVISIONS = {
    "united states": """
        Alabama | Alaska | Arizona | Arkansas | California | Colorado | Connecticut |
        Delaware | District of Columbia | Florida | Georgia | Hawaii | Idaho | Illinois |
        Indiana | Iowa | Kansas | Kentucky | Louisiana | Maine | Maryland | Massachusetts |
        Michigan | Minnesota | Mississippi | Missouri | Montana | Nebraska | Nevada |
        New Hampshire | New Jersey | New Mexico | New York | North Carolina | North Dakota |
        Ohio | Oklahoma | Oregon | Pennsylvania | Rhode Island | South Carolina | South Dakota |
        Tennessee | Texas | Utah | Vermont | Virginia | Washington | West Virginia |
        Wisconsin | Wyoming
    """,
    "canada": """
        Alberta | British Columbia | Manitoba | New Brunswick | Newfoundland and Labrador |
        Northwest Territories | Nova Scotia | Nunavut | Ontario | Prince Edward Island |
        Quebec | Saskatchewan | Yukon
    """,
}
PARENTS = {
    part.strip().casefold(): COUNTRY_NAMES[country]
    for country, subdivisions in SUBDIVISIONS.items()
    for part in subdivisions.split("|")
    if part.strip()
}
COUNTRY_CATALOG = set(COUNTRY_NAMES.values()) | {
    "Argentina", "Australia", "Austria", "Belgium", "Brazil", "Chile", "Colombia",
    "Czech Republic", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece",
    "India", "Indonesia", "Ireland", "Israel", "Italy", "Japan", "Kenya", "Mexico",
    "Netherlands", "New Zealand", "Nigeria", "Norway", "Pakistan", "Peru", "Philippines",
    "Poland", "Portugal", "Romania", "Saudi Arabia", "Singapore", "South Africa",
    "South Korea", "Spain", "Sweden", "Switzerland", "Taiwan", "United Arab Emirates",
    "Vietnam",
}
OFFICE = re.compile(
    r"^(?:workplace:\s*)?(?:hybrid|on[- ]?site|in[- ]office)(?:[.!]|\s+(?:only|in|at|role|schedule|position)\b|$)|"
    r"\b(?:hybrid (?:role|schedule|position|work arrangement)(?: is| required|[.!]|$)|"
    r"(?:office|on[- ]?site|in[- ]office) (?:attendance|days?) (?:is )?(?:required|mandatory)|"
    r"(?:must|required to) (?:work|report|be|come) (?:in (?:the|our) office|on[- ]?site)|"
    r"(?:one|two|three|four|five|[1-5]) days? (?:a|per) week in (?:the|our) office)\b",
    re.I,
)
NEGATED_OFFICE = re.compile(
    r"\b(?:no |not (?:a )?)(?:hybrid|on[- ]?site|in[- ]office)(?: (?:work|role|schedule|position))?"
    r"(?: (?:is )?required)?", re.I,
)
WORLDWIDE = re.compile(
    r"\b(?:worldwide remote|remote(?: work)? worldwide|work from anywhere|remote anywhere|globally remote)\b",
    re.I,
)
REMOTE = re.compile(r"\b(?:remote|work remotely|work from home|work from anywhere)\b", re.I)
TIMEZONE = re.compile(
    r"\b(?:time\s?zones?|working hours|business hours|core hours|overlap (?:for )?(?:at least )?(?:\d+|one|two|three|four|five) hours?|"
    r"UTC\s*[+-]|(?:Eastern|Pacific|Central|Mountain) Time|(?:EST|EDT|PST|PDT|CET|CEST|GMT|IST|ET|PT) hours)\b",
    re.I,
)
AUTHORIZATION = re.compile(r"\b(?:authori[sz](?:ed|ation) to work|right to work|visa|sponsor(?:ship)?)\b", re.I)
QUALIFIER = re.compile(r"\b(?:except|exclud(?:e[sd]?|ing)|unless|cannot|outside of|subject to)\b", re.I)
PLACE_PREFIX = re.compile(
    r"\b(?:(?:work from anywhere|work remotely|remote anywhere)\s+(?:in|within|from)\b|"
    r"remote\s*(?:[:,–—-]|(?P<parenthetical>\()|(?:from|in|within)\b)|"
    r"(?:must|should) be (?:currently )?(?:based|located|resident|living) in\b|"
    r"(?:candidates|applicants) (?:based|located|living) in\b|"
    r"(?:hiring|work) (?:locations?|regions?)\s*:)\s*(?P<place>.+)", re.I,
)
ONLY = re.compile(r"^(?:remote\s+)?(.+?)\s+only[.!]?$", re.I)
REGIONAL_LABELS = {
    "africa", "americas", "apac", "asia", "eea", "emea", "eu", "europe", "european union",
    "latin america", "middle east", "north america", "oceania", "south america",
}
RESIDENCY_REQUIRED = re.compile(
    r"\b(?:must|need to|have to)\s+(?:reside\b|be\s+(?:[\w.-]+\s+){0,4}residents?\b)", re.I
)
NEGATED_REMOTE = re.compile(r"\b(?:not (?:fully )?remote|remote work (?:is )?unavailable|no remote work)\b", re.I)
NEGATED_WORLDWIDE = re.compile(r"\b(?:no|not|never)\b.*\b(?:worldwide|anywhere|globally)\b", re.I)
UNCERTAIN = re.compile(r"\b(?:selected|approved|eligible|specific|certain|depending|tbd)\b", re.I)
WORLDWIDE_QUALIFIER = re.compile(r"\b(?:but|provided|as long as|residency|residents?)\b", re.I)



def markdown(text):
    return "".join("\\" + character if character in r"\`*_|<>[]" else character for character in text)


def canonical_name(text):
    return COUNTRY_NAMES.get(text.casefold(), text)


def read_candidate(path):
    candidate = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(candidate, dict) or set(candidate) - {"country", "region", "working_hours"}:
        raise ValueError("candidate JSON must contain country and may contain region and working_hours")
    for field in ("country", "region", "working_hours"):
        if field not in candidate and field != "country":
            continue
        entry = candidate.get(field)
        if not isinstance(entry, str) or not entry.strip() or any(ord(char) < 32 or ord(char) == 127 for char in entry):
            raise ValueError(f"{field} must be a nonempty single-line string")
        candidate[field] = entry.strip()
    candidate["country"] = canonical_name(candidate["country"])
    parent = PARENTS.get(candidate.get("region", "").casefold())
    if parent and parent.casefold() != candidate["country"].casefold():
        raise ValueError(f"region and country are inconsistent: {candidate['region']} is recognized under {parent}")
    return candidate


def geographic_terms(line, candidate):
    """Return a recognized place list, an empty list for ambiguity, or None without a place cue."""
    prefix = PLACE_PREFIX.search(line)
    tail = prefix["place"].strip() if prefix else line.strip()
    if prefix and prefix["parenthetical"]:
        tail = tail.rstrip(".!").removesuffix(")").rstrip()
    only = ONLY.fullmatch(tail)
    if not prefix and not only:
        return None
    tail = only.group(1) if only else tail
    if TIMEZONE.search(tail):
        tail = re.split(r"\s+(?:and|with)\s+(?:must\s+)?(?:overlap|time\s?zone|core hours|working hours)", tail, maxsplit=1, flags=re.I)[0]
        if TIMEZONE.search(tail):
            return None
    if WORLDWIDE.search(tail) and not re.search(r"[,/]|\b(?:and|or)\b", tail, re.I):
        return None
    valid_countries = {country.casefold() for country in COUNTRY_CATALOG}
    valid_countries.add(candidate["country"].casefold())
    valid_regions = set(PARENTS)
    valid_regions.add(candidate.get("region", "").casefold())
    tail = re.sub(r"^the\s+", "", tail.strip(". ,"), flags=re.I)
    pieces = re.split(r"\s*(,\s*(?:and|or)\b|,|/|\band\b|\bor\b)\s*", tail, flags=re.I)
    names = [canonical_name(re.sub(r"^the\s+", "", term, flags=re.I)).casefold() for term in pieces[::2]]
    if not prefix and not line.casefold().startswith("remote ") and not any(
        name in valid_countries or name in valid_regions or name in REGIONAL_LABELS for name in names
    ):
        return None
    if QUALIFIER.search(tail) or UNCERTAIN.search(tail):
        return []
    places = []
    for index, name in enumerate(names):
        if name not in valid_countries and name not in valid_regions:
            return []
        if index and pieces[index * 2 - 1] == "," and PARENTS.get(names[index - 1], "").casefold() == name:
            continue
        places.append(name)
    return places


def classify(posting, candidate):
    if not posting.strip():
        raise ValueError("posting must contain text")
    schedule = []
    evidence = []
    restrictions = []
    office = worldwide = ambiguous = remote = authorization = False
    for original in posting.splitlines():
        original = original.strip()
        if not original:
            continue
        # Keep the original line for verbatim evidence even when its clauses differ.
        for clause in re.split(r";\s*|(?<=[.!?])\s+(?=[A-Z])", original.lstrip("#*- ").strip()):
            time_match = bool(TIMEZONE.search(clause))
            geo = geographic_terms(clause, candidate)
            clause_remote = bool(REMOTE.search(clause))
            office_text = NEGATED_OFFICE.sub("", clause)
            clause_office = bool(OFFICE.search(office_text) or NEGATED_REMOTE.search(clause))
            clause_worldwide = bool(
                WORLDWIDE.search(clause) and geo is None and not NEGATED_WORLDWIDE.search(clause)
            )
            residency_unspecified = geo is None and bool(RESIDENCY_REQUIRED.search(clause))
            clause_ambiguous = (
                geo == [] or residency_unspecified or bool(NEGATED_WORLDWIDE.search(clause)) or
                bool((clause_remote or geo) and QUALIFIER.search(clause)) or
                bool(clause_worldwide and WORLDWIDE_QUALIFIER.search(clause))
            )
            if time_match and original not in schedule:
                schedule.append(original)
            clause_authorization = bool(AUTHORIZATION.search(clause))
            if (clause_remote or clause_office or time_match or geo is not None or residency_unspecified or clause_authorization) and original not in evidence:
                evidence.append(original)
            if geo:
                restrictions.append(geo)
            remote |= clause_remote
            office |= clause_office
            worldwide |= clause_worldwide
            ambiguous |= clause_ambiguous
            authorization |= clause_authorization

    if office:
        label = "Hybrid or on-site evidence"
        location = "The text indicates an in-person arrangement or requirement."
    elif ambiguous or (worldwide and restrictions):
        label = "Unclear"
        location = "Confirm the hiring geography directly because the text is qualified, conflicting, or unsupported by the place parser."
    elif restrictions and remote:
        label = "Country or region restricted"
        country = candidate["country"].casefold()
        region = candidate.get("region", "").casefold()
        outcomes = []
        for permitted in restrictions:
            if country in permitted or region in permitted:
                outcomes.append(True)
            elif not region and any(PARENTS.get(item, "").casefold() == country for item in permitted):
                outcomes.append(None)
            else:
                outcomes.append(False)
        if all(outcome is True for outcome in outcomes):
            location = "Matches the extracted location rule based on the stated work location."
        elif all(outcome is False for outcome in outcomes):
            location = "Outside the extracted location rule based on the stated work location."
        else:
            location = "Confirm the required region or resolve differing location clauses."
    elif worldwide:
        label = "Worldwide remote"
        location = "No hiring geography limit found in the recognized worldwide wording."
    elif schedule and remote:
        label = "Timezone overlap or working-hours constraint"
        location = "The location rule is unspecified. Confirm that the employer hires from this location."
    else:
        label = "Unclear"
        location = "The supplied text does not establish an explicit remote hiring location rule."
    return label, location, schedule, authorization, evidence


def report(posting, candidate):
    label, location, schedule, authorization, evidence = classify(posting, candidate)
    place = ", ".join(candidate[field] for field in ("region", "country") if field in candidate)
    lines = [
        "# Remote eligibility check",
        "",
        f"- Classification: {label}",
        f"- Stated work location: {markdown(place)}",
        f"- Location comparison: {location}",
    ]
    if schedule:
        lines.append("- Working hours: Requirement found. Compare the exact hours and dates with the employer.")
    else:
        lines.append("- Working hours: No explicit requirement recognized.")
    if authorization:
        lines.append("- Work authorization: Review the quoted requirement.")
    if "working_hours" in candidate:
        lines.append(f"- Candidate working hours: {markdown(candidate['working_hours'])}")
    lines.extend(["", "## Posting evidence", ""])
    if evidence:
        lines.extend(f"> {markdown(line)}" for line in evidence)
    else:
        lines.append("No relevant wording recognized.")
    lines.extend(["", "Confirm hiring policy, schedule and work authorization with the employer before relying on this result."])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("posting", type=Path, help="Local UTF-8 text or Markdown posting")
    parser.add_argument("candidate", type=Path, help="Local UTF-8 JSON with country and optional region/working_hours")
    args = parser.parse_args()
    try:
        candidate = read_candidate(args.candidate)
        result = report(args.posting.read_text(encoding="utf-8-sig"), candidate)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Error: {error}\n")
    print(result)


if __name__ == "__main__":
    main()
