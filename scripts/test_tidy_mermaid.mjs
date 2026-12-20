// Tests for .claude/skills/draw-mermaid/scripts/tidy_mermaid.mjs. Run: node --test scripts/test_tidy_mermaid.mjs
// Needs Chrome, and the same modules as the script (MERMAID_MODULES).
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';

const SCRIPT = fileURLToPath(new URL('../.claude/skills/draw-mermaid/scripts/tidy_mermaid.mjs', import.meta.url));
const dir = mkdtempSync(join(tmpdir(), 'tidy-test-'));
after(() => rmSync(dir, { recursive: true, force: true }));

const DIAGRAMS = {
  tangled: ['flowchart TD', 'a["A"]', 'b["B"]', 'c["C"]', 'x["X"]', 'y["Y"]', 'z["Z"]', 'a --> z', 'b --> y', 'c --> x', 'a --> y', 'c --> y'],
  compact: ['flowchart TD', 'a-->z', 'b-->y', 'c-->x', 'a-->y', 'c-->y'],
  numbered: ['flowchart TD', 'a-->z1', 'b-->z2', 'c-->z1', 'a-->z2', 'b-->z1', 'c-->z3', 'a-->z3', 'linkStyle 0 stroke:red'],
  fixed: ['flowchart TD', 'a --> b --> c', 'd & e --> f', 'a --> f', 'd --> c', 'e --> b', 'a ~~~ d', 'a -. text .-> e', 'd --> b'],
  subgraphs: ['flowchart TD', 'subgraph one["One"]', 'a["A"]', 'b["B"]', 'c["C"]', 'end', 'subgraph two["Two"]', 'x["X"]', 'y["Y"]', 'z["Z"]', 'end', 'a --> z', 'b --> y', 'c --> x', 'a --> y', 'b --> x'],
  frontMatter: ['---', 'title: Demo', '---', 'flowchart LR', 'box-1 --> z', 'fo --> y', 'c-->x', 'box-1 --> y', 'c --> y'],
  relabelled: ['flowchart TD', 'a["Old"]', 'a["New"]', 'a --> z', 'b --> y', 'c --> x', 'a --> y', 'b --> x', 'c --> z'],
  commented: ['flowchart TD', '%% Shapes', 'a["A"]', 'b["B"]', 'c["C"]', 'x["X"]', 'y["Y"]', 'z["Z"]', '%% Links', 'a --> z', 'b --> y', 'c --> x', 'a --> y', 'c --> y'],
};
const names = Object.keys(DIAGRAMS);

function run(name, text, ...args) {
  const file = join(dir, name);
  writeFileSync(file, text);
  const { status, stdout, stderr } = spawnSync('node', [SCRIPT, file, '--out', join(dir, 'out'), ...args], { encoding: 'utf8' });
  return { status, output: stdout + stderr, text: readFileSync(file, 'utf8') };
}

const fences = names.map((name) => ['```mermaid', ...DIAGRAMS[name], '```'].join('\n')).join('\n\ntext\n\n');
const all = run('all.md', fences, '--write', '--seconds', '2');
const tidied = Object.fromEntries(
  [...all.text.matchAll(/```mermaid\n([\s\S]*?)\n```/g)].map((match, n) => [names[n], match[1].split('\n')])
);
const linksOf = (lines) => lines.filter((line) => /-->|~~~|\.->/.test(line));

test('every diagram draws, and keeps exactly its lines', () => {
  assert.equal(all.status, 0, all.output);
  for (const name of names) assert.deepEqual([...tidied[name]].sort(), [...DIAGRAMS[name]].sort(), name);
});

test('a tangled diagram ends without crossings, with or without spaces around arrows', () => {
  const reports = all.output.split(/^Diagram /m).slice(1);
  for (const name of ['tangled', 'compact']) {
    const report = reports[names.indexOf(name)];
    assert.match(report, /before:/);
    const last = report.split('\n').filter((line) => /before:|after:/.test(line)).at(-1);
    assert.match(last, /dagre 0 crossings, 0 over \| elk 0 crossings, 0 over/, report);
  }
});

test('numbered linkStyle: links keep their order', () => {
  assert.deepEqual(linksOf(tidied.numbered), linksOf(DIAGRAMS.numbered));
});

test('chains, & and links with a hidden or split arrow stay in place', () => {
  DIAGRAMS.fixed.forEach((line, n) => {
    if (/--> b -->|&|~~~|text/.test(line)) assert.equal(tidied.fixed[n], line);
  });
});

test('shapes stay in their subgraph', () => {
  const inside = (lines) => [lines.slice(2, 5).sort(), lines.slice(7, 10).sort()];
  assert.deepEqual(inside(tidied.subgraphs), inside(DIAGRAMS.subgraphs));
});

test('front matter stays at the top', () => {
  assert.deepEqual(tidied.frontMatter.slice(0, 4), DIAGRAMS.frontMatter.slice(0, 4));
});

test('an order that changes a label is refused', () => {
  assert.ok(tidied.relabelled.indexOf('a["Old"]') < tidied.relabelled.indexOf('a["New"]'));
});

test('comments keep the line below them and the lines of their section', () => {
  const sections = (lines) => lines.join('\n').split('%% ').map((part) => part.split('\n').filter(Boolean));
  const [before, after] = [sections(DIAGRAMS.commented), sections(tidied.commented)];
  assert.notDeepEqual(after, before, 'the other lines are still reordered');
  assert.deepEqual(after.map((lines) => lines.slice(0, 2)), before.map((lines) => lines.slice(0, 2)));
  assert.deepEqual(after.map((lines) => [...lines].sort()), before.map((lines) => [...lines].sort()));
});

test('both layouts are measured, whatever layout the diagram asks for', () => {
  const links = 'a --> z\nb --> y\nc --> x\na --> y\nc --> y';
  const starts = ['flowchart TD', '---\nconfig:\n  layout: elk\n---\nflowchart TD', '%%{init: {"layout": "elk"}}%%\nflowchart TD'];
  const text = starts.map((start) => `\`\`\`mermaid\n${start}\n${links}\n\`\`\``).join('\n\n');
  const before = run('layout.md', text, '--seconds', '0').output.match(/before: .*/g);
  assert.equal(before.length, 3);
  assert.match(before[0], /dagre [1-9]\d* crossings/);
  assert.equal(new Set(before).size, 1, before.join('\n'));
});

test('ids that start with another id do not change the count of links over shapes', () => {
  const draw = (idOf) =>
    ['flowchart TD', ...[...'abc'].flatMap((p) => [...'xyz'].map((q) => `${idOf(p)}["${p}"] --> ${idOf(q)}["${q}"]`))].join('\n');
  const text = [(id) => id, (id) => (id == 'b' ? 'n' : `n_${id}`)].map((idOf) => `\`\`\`mermaid\n${draw(idOf)}\n\`\`\``).join('\n\n');
  const before = run('ids.md', text, '--seconds', '0').output.match(/before: .*/g);
  assert.match(before[0], /dagre \d+ crossings, [1-9]\d* over/);
  assert.equal(before[1], before[0]);
});

test('without --write the file is left alone', () => {
  const text = `${DIAGRAMS.tangled.join('\n')}\n`;
  const result = run('one.mmd', text, '--seconds', '1');
  assert.equal(result.status, 0, result.output);
  assert.equal(result.text, text);
});

test('a link entering the box around its own diamond is not counted as over', () => {
  const result = run('diamond.mmd', 'flowchart TD\na{"A question that is long enough?"} -->|"yes"| b\na -->|"no"| c\na --> d\nb --> e{"Another long question here?"}\nc --> e\nd --> e\n');
  assert.match(result.output, /before: dagre 0 crossings, 0 over \| elk 0 crossings, 0 over/);
});

test('other types are only drawn; a syntax error is reported', () => {
  const result = run('other.md', '```mermaid\nsequenceDiagram\nA->>B: hi\n```\n\n```mermaid\nflowchart TD\na --> [\n```\n');
  assert.equal(result.status, 1);
  assert.match(result.output, /drawn only/);
  assert.match(result.output, /does not draw/);
});
