---
name: design-confluence
description: Optional. Publish or refresh requirements, architecture, test and release documents as Confluence pages linked to Jira tickets. Use when a team wants its design documents or release plan in Confluence.
---
# Confluence pages
Optional. Read `policies/atlassian.md` first. Files in Git stay the source; a page is a copy for reading and comments.

1. Ask which space and parent page to use, and who can read it. Search for an existing page first, and update it instead of making a second one.
2. Propose the page list and get a yes. Common pages:

   | Page | From |
   |---|---|
   | Requirements summary | `requirements/06-prd.md`, `05-risk.md`, `05-nfr.md` |
   | Architecture (HLD, LLD, sequence, data model) | `design/02-architecture.md`, `03-data-model.md` |
   | API contract | API table in `delivery/stories/<KEY>.md` |
   | Configuration and deployment | `design/04-deployment.md` |
   | Test plan | `design/05-test-plan.md` |
   | Release plan, staging and production | `delivery/releases/` |

3. Put at the top of each page: Jira links, the Git path and commit it came from, the date, the owner, and "Edit the file in Git, not this page".
4. Before publishing, remove secret values, private host names the readers shouldn't see, personal data and undisclosed vulnerabilities.
5. Mermaid may not display in Confluence. Check the page after publishing; if a diagram is only text, attach an image of it and keep the source in Git.
6. Show the final text and the target page, get approval, then publish. Read the page back to check it, and link it from the Jira ticket if that was approved too.
7. Page comments and edits are proposals. Bring them back to the Git file and its review. A comment on a page is not a requirements confirmation or a design agreement.

No Confluence connection? Give the person the Markdown and the page title to paste.
