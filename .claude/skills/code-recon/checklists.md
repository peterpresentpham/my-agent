# Recon checklists by task type

Use on top of the flow tracing in `SKILL.md`: all applicable items at level `large`, only the items the task clearly needs at `medium`. Skip items that do not apply without logging them.

<!-- Self-improvement: lines added from learnings end with (learning: <id>). -->

## feature
- [ ] Does the place where users will reach the feature (screen, route, API, CLI command) already exist
- [ ] The most similar existing feature in the repo, to follow its pattern
- [ ] Do existing models/schemas have the needed fields, or is a migration needed
- [ ] Permissions and authorization: where are they checked (middleware, guard, policy)
- [ ] Input validation: client, server, or both
- [ ] i18n/display strings: where they live
- [ ] Feature flags: does the repo have an on/off mechanism
- [ ] Analytics/logging: do similar features emit events

## bug
- [ ] Reproduction: the path from the user action to the failing place
- [ ] The code that produces the wrong value, and the code that *displays* or *uses* it
- [ ] History: the latest commits touching this area (`git log -p -5 -- <file>`)
- [ ] Do existing tests cover the failing case; why did tests not catch it
- [ ] Other places with the same bug pattern (grep the same idiom)
- [ ] Error handling, null values, boundary values, timezones, rounding, race conditions

## refactor
- [ ] Every use of the symbols to change: grep names, imports, re-exports, dynamic string names
- [ ] Public APIs or contracts with the outside (REST, event schemas, package exports)
- [ ] Test coverage of the area to refactor
- [ ] Generated code or config that references the names to change

## status
- [ ] Overall architecture of the area: modules, boundaries, main data flows
- [ ] Amount and quality of tests
- [ ] Visible technical debt: TODO/FIXME, duplication, very long functions, outdated dependencies
- [ ] Risk hotspots: no tests + frequent changes (`git log --format= --name-only | sort | uniq -c | sort -rn | head`)
