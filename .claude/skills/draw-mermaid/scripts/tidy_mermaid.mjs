#!/usr/bin/env node
// Measures the Mermaid diagrams of a Markdown (or .mmd) file and reorders the statements of
// flowcharts so that they draw with fewer crossings. See ../SKILL.md.
import { existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { homedir, tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { parseArgs } from 'node:util';

const LAYOUTS = ['dagre', 'elk'];
const DEFAULT_MODULES = join(homedir(), 'Documents/personal/experiment-web/node_modules');

function fail(message) {
  console.error(message);
  process.exit(2);
}

function readArguments() {
  try {
    return parseArgs({
      allowPositionals: true,
      options: {
        write: { type: 'boolean', default: false },
        block: { type: 'string' },
        seconds: { type: 'string', default: '30' },
        out: { type: 'string' },
        modules: { type: 'string', default: process.env.MERMAID_MODULES ?? DEFAULT_MODULES },
      },
    });
  } catch (error) {
    return fail(error.message);
  }
}

const { values: options, positionals } = readArguments();
const file = positionals[0];
const seconds = Number(options.seconds);
if (positionals.length != 1 || !(seconds >= 0)) {
  fail('Usage: tidy_mermaid.mjs <file.md|file.mmd> [--write] [--block N] [--seconds S] [--out DIR] [--modules DIR]');
}
if (!existsSync(file)) fail(`No such file: ${file}`);
const modules = resolve(options.modules);
const mermaidFile = join(modules, 'mermaid/dist/mermaid.min.js');
if (!existsSync(mermaidFile) || !existsSync(join(modules, 'playwright-core'))) {
  fail(`mermaid and playwright-core not found in ${modules}. Pass --modules DIR.`);
}
const { chromium } = createRequire(join(modules, 'x.js'))('playwright-core');

// --- The diagrams of the file ---------------------------------------------------------------

/** Line ranges of the diagrams: the body of each `mermaid` fence, or the whole of a .mmd file. */
function findBlocks(lines) {
  if (/\.(mmd|mermaid)$/.test(file)) return [{ start: 0, end: lines.length }];
  const blocks = [];
  let fence = null;
  lines.forEach((line, index) => {
    const mark = /^\s*(`{3,}|~{3,})\s*(\S*)/.exec(line);
    if (!mark) return;
    if (!fence) fence = { mark: mark[1], isMermaid: mark[2] == 'mermaid', start: index + 1 };
    else if (mark[1].startsWith(fence.mark) && !mark[2]) {
      if (fence.isMermaid) blocks.push({ start: fence.start, end: index });
      fence = null;
    }
  });
  return blocks;
}

// --- Flowchart statements, one per line -------------------------------------------------------

// `a-->b` needs no spaces, but an `o` or `x` right before the arrow is then part of the id.
// The last form is the closing half of `a -. text .-> b`.
const LINK = /(?:<|(?<=\s)[ox])?(?:--+|==+|-\.+-?)[->=ox]?|~~~+|\.+->?/;
const FIXED = /^(subgraph|end|direction|style|classDef|class|linkStyle|click|accTitle|accDescr|title)\b/;
const bare = (line) => line.replace(/"[^"]*"/g, '""');
const firstId = (text) => /^[\p{L}\p{N}_][\p{L}\p{N}_-]*/u.exec(text.trim())?.[0];

/** Both ends of a plain `a --> b` link; null for chains and `&`, which are then left in place. */
function endsOf(line) {
  const text = bare(line).trim().replace(/\|[^|]*\|/g, ' ');
  const parts = text.split(LINK);
  if (parts.length != 2 || text.includes('&')) return null;
  const ends = parts.map(firstId);
  return ends.every(Boolean) ? ends : null;
}

/**
 * Slots that may trade lines: shapes with shapes and links with links, each within its own
 * subgraph. A comment may describe the line below it or all lines up to the next comment, so
 * the line right below stays with it and the others only trade places between two comments.
 * Null when the code is not a flowchart this can safely reorder.
 */
function slotsOf(lines) {
  const head = lines.findIndex((line) => /^\s*(flowchart|graph)\b/.test(line));
  if (head < 0) return null;
  const direction = /\b(LR|RL)\b/.test(lines[head]) ? 'y' : 'x';
  const body = lines.slice(head + 1);
  if (body.some((line) => (line.match(/"/g) ?? []).length % 2 || bare(line).includes(';'))) return null;
  const hasNumbers = body.some((line) => /^\s*linkStyle\s+\d/.test(line));
  const groups = new Map();
  const add = (key, index) => groups.set(key, [...(groups.get(key) ?? []), index]);
  const stack = ['root'];
  const links = [];
  let count = 0;
  let section = 0;
  for (let index = head + 1; index < lines.length; index++) {
    const line = lines[index].trim();
    if (line.startsWith('%%')) section++;
    if (!line || line.startsWith('%%')) continue;
    const scope = `${stack.at(-1)}:${section}`;
    const isPinned = lines[index - 1].trim().startsWith('%%');
    if (/^subgraph\b/.test(line)) stack.push(`subgraph${++count}`);
    else if (/^end\b/.test(line)) stack.pop();
    else if (FIXED.test(line)) continue;
    else if (LINK.test(bare(line))) links.push({ index, scope, isPinned, ends: endsOf(line) });
    else if (firstId(line) && !isPinned) add(`${scope}:shapes`, index);
  }
  if (!hasNumbers) {
    // A hidden link only works next to the link it belongs to: both stay.
    const pair = (ends) => [...ends].sort().join('\n');
    const held = new Set(
      links.filter(({ index, ends }) => ends && lines[index].includes('~~~')).map(({ ends }) => pair(ends))
    );
    for (const { index, scope, isPinned, ends } of links) {
      if (ends && !isPinned && !held.has(pair(ends))) add(`${scope}:links`, index);
    }
  }
  return { axis: direction, groups: [...groups.values()].filter((slots) => slots.length > 1) };
}

/** The lines in the order their shapes stand in a drawing. */
function inDrawnOrder(lines, { axis, groups }, centers) {
  const at = (id) => centers[id]?.[axis] ?? 0;
  const next = [...lines];
  for (const slots of groups) {
    const keyed = slots.map((index) => {
      const ends = endsOf(lines[index]) ?? [firstId(lines[index])];
      return { line: lines[index], keys: ends.map(at) };
    });
    keyed.sort((a, b) => a.keys[0] - b.keys[0] || (a.keys[1] ?? 0) - (b.keys[1] ?? 0));
    slots.forEach((index, n) => (next[index] = keyed[n].line));
  }
  return next;
}

// --- Drawing and measuring, in Chrome ---------------------------------------------------------

async function measureInPage([code, layout, id]) {
  const { mermaid } = globalThis;
  // A `secure` key cannot be set by the diagram: one that asks for a layout is still drawn with both.
  const secure = [...mermaid.mermaidAPI.defaultConfig.secure, 'layout'];
  mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', suppressErrorRendering: true, secure, layout });
  const { db } = await mermaid.mermaidAPI.getDiagramFromText(code);
  const endsById = new Map((db.getEdges?.() ?? []).map(({ id, start, end }) => [id, [start, end]]));
  return mermaid.render(id, code).then(({ svg }) => {
    const host = document.querySelector('#host');
    host.innerHTML = svg;
    const links = [...host.querySelectorAll('path.flowchart-link')];
    const visible = links.filter((path) => !path.classList.contains('edge-thickness-invisible'));
    const lines = visible.map((path) => {
      const matrix = path.getScreenCTM();
      const points = [];
      for (let at = 0; at <= path.getTotalLength(); at += 4) {
        points.push(path.getPointAtLength(at).matrixTransform(matrix));
      }
      // Links meet at their shapes: that is not a crossing.
      return points.slice(4, -4);
    });
    // A link may enter the box around its own shape, such as a diamond.
    const isEnd = (path, name) => endsById.get(path.dataset.id)?.includes(name);
    const side = (p, q, r) => (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x);
    const doCross = (a, b) => {
      for (let i = 1; i < a.length; i++) {
        for (let j = 1; j < b.length; j++) {
          const [p, q, r, s] = [a[i - 1], a[i], b[j - 1], b[j]];
          if (side(p, q, r) * side(p, q, s) < 0 && side(r, s, p) * side(r, s, q) < 0) return true;
        }
      }
      return false;
    };
    let crossings = 0;
    let over = 0;
    let length = 0;
    const centers = {};
    lines.forEach((line, i) => {
      for (let k = 1; k < line.length; k++) length += Math.hypot(line[k].x - line[k - 1].x, line[k].y - line[k - 1].y);
      for (let j = i + 1; j < lines.length; j++) if (doCross(line, lines[j])) crossings++;
    });
    for (const node of host.querySelectorAll('g.node')) {
      const box = node.getBoundingClientRect();
      const name = /flowchart-(.+)-\d+$/.exec(node.id)?.[1];
      if (name) centers[name] = { x: box.x + box.width / 2, y: box.y + box.height / 2 };
      for (const [i, line] of lines.entries()) {
        if (isEnd(visible[i], name)) continue;
        if (line.some(({ x, y }) => x > box.left + 3 && x < box.right - 3 && y > box.top + 3 && y < box.bottom - 3)) over++;
      }
    }
    return { crossings, over, length: Math.round(length), centers };
  });
}

/** What a flowchart says, whatever its order: shapes, links and subgraphs as Mermaid parsed them. */
async function readContentInPage(code) {
  const { db } = await globalThis.mermaid.mermaidAPI.getDiagramFromText(code);
  const sorted = (items) => items.map((item) => JSON.stringify(item)).sort();
  return JSON.stringify([
    sorted([...db.getVertices().values()].map(({ domId, ...shape }) => shape)),
    sorted(db.getEdges().map(({ id, ...link }) => (link.isUserDefinedId ? { id, ...link } : link))),
    sorted(db.getSubGraphs().map((group) => ({ ...group, nodes: [...group.nodes].sort() }))),
  ]);
}

const browser = await chromium
  .launch({ channel: 'chrome' })
  .catch((error) => fail(`Cannot start Chrome: ${error.message}`));
// One page per layout: Mermaid's configuration is global to a page.
const pages = await Promise.all(
  LAYOUTS.map(async () => {
    const page = await browser.newPage({ viewport: { width: 2600, height: 1600 } });
    await page.setContent('<body style="background:#fff"><div id="host"></div></body>');
    await page.addScriptTag({ path: mermaidFile });
    return page;
  })
);
let drawCount = 0;
async function measure(lines) {
  const id = `d${++drawCount}`;
  const [dagre, elk] = await Promise.all(
    LAYOUTS.map((layout, n) => pages[n].evaluate(measureInPage, [lines.join('\n'), layout, id]))
  );
  return { dagre, elk };
}

const contentOf = (lines) => pages[0].evaluate(readContentInPage, lines.join('\n'));

const tangles = ({ dagre, elk }) => dagre.crossings + elk.crossings + 2 * (dagre.over + elk.over);
const isBetter = (a, b) =>
  tangles(a) < tangles(b) ||
  (tangles(a) == tangles(b) && a.dagre.length + a.elk.length < b.dagre.length + b.elk.length - 2);

async function tidy(lines, slots, original) {
  const deadline = performance.now() + seconds * 1000;
  const content = await contentOf(lines);
  let best = { lines, result: original };
  async function attempt(next) {
    // An order that no longer parses is refused like one that says something else.
    if ((await contentOf(next).catch(() => null)) != content) return;
    const result = await measure(next);
    if (isBetter(result, best.result)) best = { lines: next, result };
  }
  for (const layout of ['elk', 'dagre']) {
    if (tangles(best.result) > 0) await attempt(inDrawnOrder(lines, slots, original[layout].centers));
  }
  // A fixed seed, so that a diagram gets the same order when nothing else changed.
  let seed = 7;
  const random = (limit) => (seed = (seed * 16807) % 2147483647) % limit;
  for (let i = 0; tangles(best.result) > 0 && performance.now() < deadline; i++) {
    const next = [...best.lines];
    for (let moves = 1 + (i % 3); moves > 0; moves--) {
      const group = slots.groups[random(slots.groups.length)];
      const [a, b] = [group[random(group.length)], group[random(group.length)]];
      [next[a], next[b]] = [next[b], next[a]];
    }
    await attempt(next);
  }
  return best;
}

// --- The file ---------------------------------------------------------------------------------

const raw = readFileSync(file, 'utf8');
const eol = raw.includes('\r\n') ? '\r\n' : '\n';
const all = raw.split(/\r?\n/);
const blocks = findBlocks(all);
const only = options.block === undefined ? null : Number(options.block);
if (!blocks.length || (only !== null && !blocks[only - 1])) {
  await browser.close();
  fail(blocks.length ? `No diagram ${options.block}: the file has ${blocks.length}.` : 'No mermaid diagram found.');
}
const out = options.out ? resolve(options.out) : mkdtempSync(join(tmpdir(), 'mermaid-'));
mkdirSync(out, { recursive: true });

const show = ({ dagre, elk }) =>
  `dagre ${dagre.crossings} crossings, ${dagre.over} over | elk ${elk.crossings} crossings, ${elk.over} over`;
let hasError = false;
let hasChange = false;

for (const [n, { start, end }] of blocks.entries()) {
  if (only !== null && only != n + 1) continue;
  const lines = all.slice(start, end);
  console.log(`Diagram ${n + 1} (line ${start + 1})`);
  try {
    const original = await measure(lines);
    const slots = slotsOf(lines);
    let best = { lines, result: original };
    if (!slots) console.log('  drawn only: not a flowchart this can reorder');
    else {
      console.log(`  before: ${show(original)}`);
      if (slots.groups.length) best = await tidy(lines, slots, original);
      console.log(best.lines == lines ? '  unchanged' : `  after:  ${show(best.result)}`);
    }
    await measure(best.lines);
    for (const [k, layout] of LAYOUTS.entries()) {
      const picture = join(out, `diagram-${n + 1}-${layout}.png`);
      await pages[k].locator('#host svg').screenshot({ path: picture });
      console.log(`  ${picture}`);
    }
    if (best.lines != lines) {
      hasChange = true;
      all.splice(start, end - start, ...best.lines);
      if (!options.write) {
        const draft = join(out, `diagram-${n + 1}.mmd`);
        writeFileSync(draft, `${best.lines.join('\n')}\n`);
        console.log(`  ${draft}`);
      }
    }
  } catch (error) {
    hasError = true;
    console.log(`  does not draw: ${error.message.split('\n    at ')[0]}`);
  }
}
await browser.close();

if (options.write && hasChange) {
  if (readFileSync(file, 'utf8') != raw) {
    console.error('The file changed while this ran: nothing written.');
    process.exit(1);
  }
  writeFileSync(file, all.join(eol));
  console.log(`Written: ${file}`);
} else if (hasChange) console.log('Nothing written. Add --write to update the file.');
process.exit(hasError ? 1 : 0);
