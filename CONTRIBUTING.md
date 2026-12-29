# Contributing

Use the [issue templates](https://github.com/ekanatha-urivakili/projects-first-agent-skills/issues/new/choose) for feedback, policy corrections, and domain pack proposals. Open an issue first for changes that affect the requirements workflow across tools. Report security vulnerabilities through the [security policy](SECURITY.md).

1. Fork the repository and create a branch from `main`. Read [AGENTS.md](AGENTS.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
2. For skill changes, edit the canonical copies in `.agents/skills/`, then run `python3 scripts/sync_skills.py` to regenerate the Claude Code copies. For policy changes, include the official source and date checked, or mark the claim `UNVERIFIED`.

   The standard-library checker supports a flat subset of YAML frontmatter. Use one top-level string field per line, with unquoted keys and a non-empty `name` and `description`. Start unquoted values with a letter. Use single quotes for values that contain `: `, ` #`, or a YAML keyword such as `null`, and double any embedded single quote. Double quotes also work for strings that need no escapes. Put long descriptions on one line or move extra detail to the Markdown body.

   The design templates beside the `design-*` skills are also test data for `scripts/check_design.py`. If you change a template or a line format, run the unit tests.

3. Run the same baseline checks used in continuous integration:

   ```sh
   python3 scripts/sync_skills.py --check
   python3 -m unittest discover -s scripts/tests -v
   python3 scripts/check_requirements.py
   python3 scripts/check_design.py
   python3 scripts/check_delivery.py
   python3 scripts/check_release.py
   git diff --check
   ```

4. Open a pull request against `main`. Describe the behavior or documentation that changed, how you checked it, and any related issue or requirement IDs. A maintainer reviews and merges the pull request.

Use synthetic examples. Keep credentials, personal data, and private reports out of issues, commits, and logs.
