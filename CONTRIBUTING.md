# Contributing

The most useful contribution is a report from a team that tried the method, including one that stopped. The limits in it (90 days, 10 approvals, two keepers) are guesses, and only reports can replace them. Use the [field report form](https://github.com/kanywst/bainbridge/issues/new?template=field-report.yml).

## Before you post

Case files and runbooks can hold host names, customer data and credentials. Remove them, or describe the case in your own words.

## Changing the method

- Open an issue first when you want to change a rule or a limit. Say what happened in your operations that the current text handles badly.
- A claim about another method or a historical event needs a link to a primary source.
- English is the source. Change the `.ja.md` file in the same pull request. If you do not write Japanese, say so and it will be added.
- When a rule changes, `METHOD.md`, `skills/bainbridge/SKILL.md`, `bainbridge.py` and its tests change together.
- List the change in [CHANGELOG.md](CHANGELOG.md).

## Checks

```sh
python3 -m unittest discover -s tests
python3 bainbridge.py check examples/actions.toml --date 2026-12-26
npx markdownlint-cli2 "**/*.md"
```

The figures come from `python3 docs/figures.py`. Change the script, not the SVG files.

`bainbridge.py` uses only the Python standard library, so that a team can copy one file. Keep it that way.
