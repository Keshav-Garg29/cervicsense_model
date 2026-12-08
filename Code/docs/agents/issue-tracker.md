# GitHub Issues

Cervisense specs and tickets live in `Keshav-Garg29/cervicsense_model`. Verify the target with `gh repo view --json nameWithOwner` and pass `--repo Keshav-Garg29/cervicsense_model` when targeting the project explicitly.

## Work with tickets

- Publish a spec or ticket with `gh issue create --title "<title>" --body-file "<file>"`. Use the approved triage label from [triage-labels.md](triage-labels.md).
- Fetch a ticket and its discussion with `gh issue view <number> --json number,title,body,labels,comments`.
- List tickets with `gh issue list --state open` and filter with `--label` when needed.
- Link child issues with `gh issue create --parent <parent> ...` or `gh issue edit <parent> --add-sub-issue <child>`.
- Set native blocking edges with `gh issue create --blocked-by <blocker> ...` or `gh issue edit <child> --add-blocked-by <blocker>`. If native edges are unavailable, put the references in the ticket's **Blocked by** section. A ticket is unblocked when every blocker has closed.
- Update labels with `gh issue edit <number> --add-label "<label>"` or `--remove-label "<label>"`. Use `gh issue comment <number> --body-file "<file>"` to record evidence or the reason for closure. Use `gh issue close <number>` when authorized.

## Pull requests

**PRs as a request surface: no.**

## Wayfinding

Keep the map in a GitHub issue labelled `wayfinder:map`. Link decision tickets as sub-issues and use the matching `wayfinder:<type>` label. Work unassigned tickets whose blockers are closed. Record each resolved decision on its ticket and link it from the map.
