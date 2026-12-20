# Questions per behaviour change

Go through these for each row of the before → after list. Take what applies; skip the rest silently. Each question is a place to look, not a finding.

## What already exists
- **Keys and formats.** Is an identifying key built, named or compared differently (idempotency or dedup key, business key, cache or query key, job id, event name, storage path)? Are the items written with the old form still found? Can an old request, message or retry run again under the new form and take effect twice? Does a migration cover **every** writer of the old form and every table holding it, including ones added later?
- **Rows.** Do existing rows satisfy the new rule: NULL, old enum values, missing relations, orphans? What does the new code do with one that does not?
- **In flight.** Jobs queued, scheduled or leased, messages unacknowledged, sessions and tokens issued before the deploy: can the new code handle them? Can the old code still running handle new ones?

## Who depends on it
- **Contract.** Response or event field removed, renamed, retyped, made nullable or given a new enum value: every consumer, generated client, snapshot and mobile version already installed. Is a stricter input validation rejecting what an existing caller sends?
- **Shared code.** Other callers of the changed function, component, query or config, with other arguments or roles.
- **The same rule elsewhere.** Is this logic duplicated (web and app, two services, SQL and code, report and screen)? Does changing one copy make them disagree?
- **Readers.** Reports, exports, admin screens, dashboards, alerts and analytics that filter or group on the changed value.

## Newly possible
- A path that used to fail, be refused or be skipped now continues: what does it write, send or charge, and what stops it doing so twice?
- A check moved, loosened or made async: who gets through now? Which other entry points never had the check?
- A default changed: who relied on the old default without setting it?

## Failure and concurrency
- Writes in more than one place: what if the second fails (partial failure, dual write)? Is anything sent before the commit?
- Two requests, a retry, or a job and a user at the same time: lost update, check-then-act, duplicate processing. Is the protection in the database or only in code?
- A cached, replicated or client-held copy saved back over newer data.
- New external call, loop or query: timeout, what the user sees when it is slow, N+1, missing index on a large table.

## Permissions and personal data
- Who can now read or do more: role, tenant, owner, row-level policy. Is the check on the server?
- Personal data newly returned, logged, cached, sent to a third party or put in a notification.

## Shipping it
- **Order.** Old and new code run together during a deploy; repos deploy separately. Does each order work? Does a migration break the old code or lock a large table?
- **Config.** New env var, secret, permission, cron or queue: what happens where it is not set? Is it in the deploy config?
- **Rollback.** After the new version has written data, does the previous version still work? Does turning the flag off restore the old behaviour exactly?
- **Missing half.** Is something this change needs absent from it: a client regenerated, docs or contract the repo's rules require, a translation, a backfill, the sibling repo's PR?
