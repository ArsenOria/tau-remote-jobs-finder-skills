# Agent guide

The two skills live in `skills/`. Their scripts are standard-library Python 3.9+. Each skill includes portable references inside its own folder.

`examples/` contains synthetic input and the actual expected script output. `tests/` contains unit tests, eval fixtures, Claude Code prompts and run records. Keep results and fixtures in sync when changing a script.

```sh
python3 -m unittest discover -s tests -v
python3 .github/scripts/validate_repo.py
```

Edit `.github/readme-layout.json` or `.github/community.json` and regenerate their outputs with the Tau builders. The preview scene lives in `.github/animation/scenes/`.

Keep inputs synthetic. The skills generate bookmarks and interpret supplied text locally. Never log in, scrape job boards or submit an application from this repository.
