# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues in `yellow-raven/anylifeinthosetrees`. Use the `gh api` REST calls below for all operations, not `gh issue` / `gh pr` / `gh repo view`: those use GitHub's GraphQL API, which Claude Code cloud sessions refuse. The REST calls work everywhere `gh` is logged in.

Every example uses `R=repos/yellow-raven/anylifeinthosetrees`. Set it once per shell, or write the path out in full.

## Conventions

- **Create an issue**: `gh api $R/issues -f title="..." -f body="..." --jq .number`. Add labels with one `-f 'labels[]=<label>'` per label. For a multi-line body, use `-f body="$(cat <<'EOF' ... EOF)"`, or write it to a file and pass `-F body=@file.md`.
- **Read an issue**: `gh api $R/issues/<n> --jq '{number, title, state, body, labels: [.labels[].name]}'`, then the comments: `gh api "$R/issues/<n>/comments?per_page=100" --jq '.[].body'`.
- **List issues**: `gh api "$R/issues?state=open&per_page=100&page=1" --jq '[.[] | select(.pull_request == null) | {number, title, labels: [.labels[].name]}]'`. Filter with `&labels=a,b` (all must match) and `&state=open|closed|all`. This endpoint also returns PRs, which the `select` drops. Page with `&page=N` until a page comes back empty, because `--paginate` can stop after the first page.
- **Database id**: sub-issue and dependency calls take an issue's numeric database id, not its `#number` or `node_id`. Get it with `gh api $R/issues/<n> --jq .id`.
- **Make an issue a sub-issue of a parent**: `gh api -X POST $R/issues/<parent>/sub_issues -F sub_issue_id=<child-db-id>`. List them with `gh api $R/issues/<parent>/sub_issues`. If sub-issues aren't available, put `Part of #<parent>` at the top of the child body.
- **Blocking**: use GitHub's native issue dependencies, which show in the GitHub UI. Add a blocker with `gh api -X POST $R/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`, and list blockers with `gh api $R/issues/<child>/dependencies/blocked_by --jq '.[] | {number, state}'`. If dependencies aren't available, put a `Blocked by: #<n>, #<n>` line at the top of the child body instead. A ticket is unblocked when every blocker is closed.
- **Count open blockers**: `gh api $R/issues/<n> --jq .issue_dependencies_summary.blocked_by`. It counts open blockers only, so 0 means the ticket can start.
- **Comment on an issue**: `gh api $R/issues/<n>/comments -f body="..."`.
- **Apply / remove labels**: to add, `gh api $R/issues/<n>/labels -f 'labels[]=<label>'`. To remove, `gh api -X DELETE $R/issues/<n>/labels/<label>`. URL-encode a label that contains spaces or `:` (for example `wayfinder%3Amap`). The repo already has the triage labels. To create a missing one, run `gh api $R/labels -f name=<label> -f color=ededed`.
- **Close**: post the explanation as a comment first, then `gh api -X PATCH $R/issues/<n> -f state=closed -f state_reason=completed`. Use `state_reason=not_planned` for `wontfix`.
- **Assign**: `gh api $R/issues/<n>/assignees -f 'assignees[]=<login>'`. `@me` doesn't work here. Get your own login with `gh api user --jq .login`.

File issues only into `yellow-raven/anylifeinthosetrees`. Never file into `mattpocock/skills`, the repo these skills come from.

## Pull requests as a triage surface

**PRs as a request surface: no.** _(Set to `yes` if this repo treats external PRs as feature requests; `/triage` reads this flag.)_

When set to `yes`, PRs go through the same labels and states as issues:

- **Read a PR**: run `gh api $R/pulls/<n> --jq '{number, title, body, user: .user.login}'`. Get its conversation with `gh api "$R/issues/<n>/comments?per_page=100"`, and its diff with `gh api $R/pulls/<n> -H 'Accept: application/vnd.github.diff'`.
- **List external PRs for triage**: `gh api "$R/pulls?state=open&per_page=100" --jq '.[] | select(.author_association | IN("OWNER","MEMBER","COLLABORATOR") | not) | {number, title, author: .user.login, author_association, labels: [.labels[].name]}'`.
- **Comment / label / close**: comments and labels use the same `issues/<n>/...` calls as issues. Close with `gh api -X PATCH $R/pulls/<n> -f state=closed`.

Issues and PRs share one number space, so a bare `#42` may be either. Resolve it with `gh api $R/issues/42 --jq '.pull_request != null'`.

## When a skill says "publish to the issue tracker"

Create a GitHub issue, as in **Create an issue** above.

## When a skill says "fetch the relevant ticket"

Read it as in **Read an issue** above.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a single issue, with **child** issues as its tickets.

- **Map**: a single issue labelled `wayfinder:map`, whose body holds the Notes, Decisions so far and Fog sections. Create it with `gh api $R/issues -f title="..." -f body="..." -f 'labels[]=wayfinder:map'`.
- **Child ticket**: an issue linked to the map as a sub-issue (see **Make an issue a sub-issue of a parent**). If sub-issues aren't available, add the child to a task list in the map body and put `Part of #<map>` at the top of the child body. Label it `wayfinder:<type>`, where type is `research`, `prototype`, `grilling` or `task`. Once claimed, the ticket is assigned to the developer driving it.
- **Blocking**: see **Blocking** under Conventions.
- **Frontier query**: list the map's open sub-issues that have no assignee and no open blocker, in map order. The first one wins: `gh api "$R/issues/<map>/sub_issues?per_page=100" --jq '.[] | select(.state == "open" and (.assignees | length) == 0 and .issue_dependencies_summary.blocked_by == 0) | "#\(.number) \(.title)"'`. Without sub-issues, read the children from the map's task list instead, and drop any that has an assignee or an open issue in its `Blocked by` line.
- **Claim**: assign yourself (see **Assign**). This is the session's first write.
- **Resolve**: post the answer as a comment, close the ticket, then add a context pointer (gist + link) under the map's `## Decisions so far` heading. Edit the map body with `gh api -X PATCH $R/issues/<map> -F body=@map.md`.
