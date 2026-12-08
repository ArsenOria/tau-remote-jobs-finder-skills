# Eligibility inputs

Pass a local UTF-8 Markdown or text file containing the posting and a local UTF-8 JSON object describing the candidate's stated work location.

```json
{
  "country": "Canada",
  "region": "Ontario",
  "working_hours": "Can overlap Eastern hours until 14:00 ET"
}
```

Provide a country. The region and working hours are optional. Supply the full state or province name where a posting restricts hiring below country level. Include an explicit time zone when describing working hours.

Keep all relevant wording in the excerpt, including location qualifiers, onboarding visits, schedule requirements and work authorization. The parser shows the original lines as evidence. See [classification rules](rules.md) for supported wording and how to interpret the result.
