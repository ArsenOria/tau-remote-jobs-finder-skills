# Test the remote job skills

```sh
python3 -m unittest discover -s tests -v
python3 .github/scripts/validate_repo.py
```

The standard-library suites exercise input validation, URL encoding, supported countries, location and schedule rules, and exact example output. The repository validator also runs each fixture under the per-skill `evals/cases/` directories and compares the output byte for byte.

Each skill folder records synthetic prompts, expected reports, trigger examples and Claude Code run results. The automated test suite runs offline. Recheck a board's public URLs if it changes its search interface.
