# Search brief input

Supply a UTF-8 JSON object. Use plain text in each string. Supply the locations where you have confirmed you may work.

| Field | Required | Meaning |
| --- | --- | --- |
| `roles` | Yes | At least one target job title. The LinkedIn query joins alternatives with `OR`. |
| `work_regions` | Yes | At least one country or LinkedIn location, such as `Canada` or `California, United States`. |
| `required` | No | Terms included with LinkedIn `AND`. |
| `excluded` | No | Terms excluded with LinkedIn `NOT`. |
| `working_hours` | No | Free-text notes about hours or timezone overlap you can offer. They are printed beside the results for manual review. |

```json
{
  "roles": ["Data Analyst"],
  "work_regions": ["United Kingdom", "Canada"],
  "required": ["SQL"],
  "excluded": ["Senior"],
  "working_hours": ["Can overlap Eastern hours until 14:00 ET"]
}
```

Open the links yourself. Apply terms manually on the country browse pages and confirm the employer's actual hiring geography. See the [board notes](boards.md) for what each link sets.
