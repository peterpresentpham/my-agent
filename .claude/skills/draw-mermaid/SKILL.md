---
name: draw-mermaid
description: Draw or clean up Mermaid diagrams so they read well wherever only the code is available (GitHub, Markdown files) - few crossing links, linked shapes close together, short labels. Comes with a script that renders a flowchart with both Mermaid layouts, counts crossings, reorders the statements and saves pictures to look at. Use when the user asks to draw, fix or tidy a Mermaid diagram, or says "vẽ mermaid", "vẽ sơ đồ", "sơ đồ rối quá", "sắp gọn sơ đồ", "/draw-mermaid <file.md>".
---

# draw-mermaid

The code is all the reader has: plain Mermaid, no plugins, no pictures, no layout hidden in comments. Layouts follow the **order of the statements**, so order is the tool for a clean picture.

Talk to the user in Vietnamese. Write the labels of new diagrams in Vietnamese too, keeping technical terms and names in English; when tidying, keep the labels as they are.

## Steps

1. **Pick the type.** Who relates to what: `flowchart`. Steps over time between parties: `sequenceDiagram`. Tables: `erDiagram`. States of one thing: `stateDiagram-v2`.
2. **Write it** by the rules below. When tidying an existing diagram, change only the order: keep every shape, label, link and style.
3. **Run the script** (flowcharts are reordered; other types are only checked and drawn):

   ```bash
   node <this skill dir>/scripts/tidy_mermaid.mjs <file.md>          # report and pictures only
   node <this skill dir>/scripts/tidy_mermaid.mjs <file.md> --write  # also update the file
   ```

4. **Look at the pictures** it lists, both `dagre` and `elk`. A count of 0 does not prove the diagram reads well: check labels sitting on links, very long links, and that the main flow is obvious.
5. **Still tangled?** See "When order is not enough". Those change the diagram, so for a diagram the user wrote, propose them instead of applying them.
6. **Report** crossings before and after, what is left, and that GitHub itself was not tested.

## Flowchart rules

- `TD` for hierarchies, `LR` for pipelines with short labels.
- Declare shapes first, then links. List shapes of one level in the order they should stand, left to right, and links in that same order.
- Put things that share a link next to each other: with groups {1,2}, {2,3}, {3,4}, list users 1, 2, 3, 4.
- Point links the way the story goes: cause to effect, policy to the identity it is attached to.
- Labels: a name, plus one short detail line. Quote them always. Link labels: one to three words.
- Formatting inside a label, as a Markdown string:
  ``p1["`**Policy1**<br/><span style='font-size:12px'>(*identity-based*)</span>`"]``
- `subgraph` is for real containment (account, VPC). A shape belongs to one subgraph only.
- Overlapping groups: make the group a shape and link it to its members, never overlapping subgraphs:

  ```
  g1(["Group1"])
  g1 -.-|"member"| u1
  classDef group fill:transparent,stroke-dasharray:6 4
  class g1 group
  ```

- One meaning per line style: solid for actions, dotted for membership or attachment.
- Give colour a meaning or leave it out; the page may be light or dark.

## Sequence diagram rules

- Declare every participant at the top, in the order they first act, so arrows mostly go to a neighbour.
- `autonumber`; `->>` for calls, `-->>` for replies.
- `alt`/`opt`/`loop` at most two deep. Over about 7 participants or 20 steps, split it.

## When order is not enough

- Split by question: one diagram for who has which policy, another for who can use what.
- Drop links that the rest of the diagram already implies.
- A shape that everything links to: show it once per area, with the same label.
- Try the other direction.

`layout: elk` in the front matter gives cleaner pictures but needs Mermaid 12 (or the ELK plugin). Add it only when the user knows their viewer supports it.

## Script

Options: `--write`, `--block N` (only the N-th diagram), `--seconds S` (search time per diagram, default 30), `--out DIR` (pictures, default a new temporary folder), `--modules DIR` (a `node_modules` holding `mermaid` and `playwright-core`; also `MERMAID_MODULES`). It uses the installed Chrome.

- `crossings`: pairs of links that cross. `over`: links running over a shape they do not belong to.
- `dagre` is the layout of older Mermaid versions, `elk` the default of Mermaid 12. The viewer's version is usually unknown, so both count, even when the diagram sets `layout` itself.
- It only moves whole lines within their own subgraph, and refuses an order in which Mermaid reads other shapes, labels, links, styles or subgraph members. With numbered `linkStyle` lines it leaves the links alone, since those numbers follow link order. Chains (`a --> b --> c`) and `&` links also stay where they are.
- `%%` comments split a diagram into sections: the line right below a comment stays there, and the others only move within their section. Many comments leave little to reorder.

Exit code: `0` done, `1` a diagram does not draw (the error is printed), `2` wrong usage or missing modules.
