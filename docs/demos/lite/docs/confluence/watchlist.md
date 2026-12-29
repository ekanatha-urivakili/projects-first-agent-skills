# Trading 212 watchlist: how it works

> Example page, not published. **Edit the file in Git, not this page.**
>
> | | |
> |---|---|
> | Space and parent | `TOOLS` / Personal tools |
> | Jira | T212-101 |
> | From Git | `requirements/06-prd.md`, `design/02-architecture.md` at commit `<commit when published>` |
> | Date | 2026-12-29 |
> | Owner | Account owner |

## What it does
Shows each holding's share of the portfolio and its loss against cost. It can't trade: the client allows two read requests and refuses the rest.

## How it fits together
![Architecture](../diagrams/architecture.drawio.png)

## If something looks wrong
| You see | It means | Do this |
|---|---|---|
| "Stale" next to the time | Trading 212 limited or refused the last request | Wait for the time shown, then refresh |
| 503 | No connection, and no earlier snapshot | Check the connection and the API key |
| 401 | The app was restarted, so the token changed | Open the address printed at start |
