# Pattern-Keys of flow-analyst

Pass one of these as `--key` to `learnings.py add`. If none fits, create one in the same `area.symptom` form.

| Key | When |
|---|---|
| `hop.wrong-attributes` | Timeout, retry, auth, ordering, pool or sync/async of a hop missing or wrong |
| `hop.wrong-mechanism` | Mechanism type, trigger or direction of a hop wrong |
| `trace.missed-path` | Missed a hop, or another path or entry that does the same thing |
| `trace.missed-reader-writer` | Missed a reader, writer, producer, consumer or side effect of the stored data |
| `trace.missed-failure` | Failure or recovery behaviour missing or wrong |
| `concept.missed` | A concept with a signal in the code was not named |
| `concept.wrong-name` | Concept or pattern given the wrong name |
| `risk.missed` | A real risk or consequence was not reported |
| `risk.already-prevented` | Reported a risk the code already prevents |
| `risk.wrong-condition` | Condition, likelihood, consequence or protection of a risk stated wrongly |
| `claim.wrong` | Another statement about behaviour that the code contradicts |
| `claim.unsupported` | General or design-intent claim without the search or evidence behind it |
| `docs.wrong-verdict` | Doc claim missed, or `Khớp`/`Lệch` judged wrongly |
| `external.missed` | External dependency missed or its official/unofficial status wrong |
| `reuse.stale-trace` | Reused a claim from an old trace that no longer holds |
| `scope.misread-request` | Traced another flow, or at another depth, than the user wanted |
| `write.unclear` | The user had to ask what a passage or diagram means |
