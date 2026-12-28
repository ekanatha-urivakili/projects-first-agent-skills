# Requirements first kit

For any product: settle what to build, what the law and the companies you depend on allow, and who confirmed it, **before** any architecture.
By @ekanatha.ai, under the [MIT licence](LICENSE). Read [DISCLAIMER.md](DISCLAIMER.md) first.

## Start in five steps
1. Download the ZIP (green Code button on GitHub), unzip it and copy everything, including the hidden folders, into an empty Git repository.
   On a Mac press Cmd+Shift+. in Finder to see them. In a repository that already has files such as AGENTS.md or .claude/settings.json, merge by hand.
2. Open the folder in your AI tool.
3. Say: **Use the req-start skill and start.**
4. Answer its questions. It should stop and ask instead of guessing.
5. When the review passes, confirm in your own terminal: `python3 scripts/confirm_requirements.py`

## Which tool reads what
| Tool | Instructions | Skills | Call a skill |
|---|---|---|---|
| Claude Code | `CLAUDE.md`, which loads `AGENTS.md` | `.claude/skills` | `/req-pr-review` |
| Codex | `AGENTS.md` | `.agents/skills` | `$req-pr-review` |
| Cursor | `AGENTS.md`, `.cursor/rules` | `.agents/skills` | `/` then the name |
| GitHub Copilot | `.github/copilot-instructions.md`, `AGENTS.md` | `.agents/skills` | ask by name, or `.github/prompts` |

Folder rules checked 28 December 2026 in the docs of [Claude Code](https://code.claude.com/docs/en/skills), [Codex](https://learn.chatgpt.com/docs/build-skills?surface=cli),
[Cursor](https://cursor.com/docs/skills) (that page now forwards to docs.grok.com) and [Copilot](https://docs.github.com/en/copilot/reference/customization-cheat-sheet).
Cursor and Copilot can also read `.claude/skills`, so a skill may be listed twice. Both copies are the same.

## The 16 skills
| Skill | Use it to |
|---|---|
| req-start | start, and find the next step |
| req-clarify | ask instead of guessing |
| req-discovery | define problem, users, scope |
| req-market-research | compare what exists |
| req-business | set goals, costs, risks |
| req-compliance | check country rules |
| req-standards | map to ISO 9001, 27001, 27701, 42001 and others |
| req-integrations | check a company's API policy and limits |
| req-logic-and-ai | define rules and AI output, and how they are judged |
| req-risk | limit the worst outcomes |
| req-quality | set speed, uptime, accessibility, cost |
| req-product | write user stories with tests |
| req-review | find gaps, pass or fail |
| req-confirm | read back and get a person's confirmation |
| req-pr-review | review a pull request |
| req-domain-pack | add the rules of a new field |

## Your field
The skills are general. What is special about a field lives in [domains/](domains/README.md): trading is a worked example, and payments, health, children and decisions about people are short starters.
Anything else: ask your AI tool to use `req-domain-pack`.

## The gate
`python3 scripts/check_requirements.py --gate` passes only when every file exists, no blocking question is open, the review says PASS and a person's confirmation matches the files as they are now.
The included GitHub workflow runs it on pull requests that add anything outside the kit's own folders. Make that check required in your branch rules, or it only warns.
The confirmation is a record, not a signature: someone determined could still fake it.

A new kit fails the gate. That is the point.

## Found a mistake?
Open an issue with the "Policy correction" form, with the official link.
