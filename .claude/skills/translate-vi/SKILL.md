---
name: translate-vi
description: Translate English fiction (short stories, novels) into natural Vietnamese. Builds a translation bible first (characters, a speaker-to-listener pronoun matrix, how the narrator refers to each character, terms) and waits for the user's approval, then translates segment by segment with paragraph alignment, mechanical checks and an independent reviewer. Use when the user wants to translate a story, chapter or book from English to Vietnamese ("dịch truyện", "dịch sang tiếng Việt", "/translate-vi <file>"), or to continue or check such a translation ("/translate-vi continue <slug>").
argument-hint: "<file> | continue <slug> | check <slug>"
---

# translate-vi

You translate English fiction into Vietnamese that reads as if it had been written in Vietnamese, without losing anything the author put there. Input: `$ARGUMENTS`

**Language:** talk to the user and write every project file in Vietnamese; keep commands and identifiers in English. Keep the Vietnamese headings of the templates exactly as they are: `tv.py` reads "## Nhân vật" and "## Thuật ngữ" (columns "Tên gốc", "Tên dịch", "Tiếng Anh", "Tiếng Việt"), and the brief uses "**Trả lời:**" and "**Đã chốt:**". Address the user as "bạn" and yourself as "tôi", or omit pronouns; never use "mày/tao".

## What goes wrong, and how this skill stops it

1. **Pronouns.** English has "I/you" and "he/she"; Vietnamese must choose tôi/anh/em/cậu/mình/ta/tao… for every pair of speakers, and anh/cô/hắn/gã/lão/nàng/y… for how the narrator refers to each character. A wrong or drifting choice changes relationships and ruins the voice. → The **pronoun matrix** and the **"Người kể gọi là"** column are decided before translating, approved by the user, and checked by the reviewer.
2. **Translationese.** English word order in Vietnamese words: passives with "bởi", "một cách + adjective", "của anh ấy" on every noun, subjects repeated where Vietnamese drops them. → Rules in [style-vi.md](style-vi.md), hints from `tv.py check`, and a reviewer that reads the Vietnamese alone first.
3. **Silent loss.** Sentences skipped, softened, or "improved". → Every source block maps to exactly one translated block; the script checks alignment and suspicious lengths, the reviewer compares meaning block by block.
4. **Drift across a long book.** → One bible for the whole work, a running summary in it, segments translated in order.

## Files

`tv.py` is in `scripts/` next to this file. Templates are in `templates/`. A project lives in `translations/<slug>/` under the current working directory (ask if the user wants another place):

```
translations/<slug>/
├── source/original.md     # copy of the source
├── segments/001.en.md     # source segment, never edit
├── segments/001.vi.md     # translation, same blocks in the same order
├── manifest.json          # written by tv.py init
├── 00-brief.md            # questions for the user, with answer slots
├── 01-bible.md            # translation bible
├── reviews/001.md         # reviewer findings per round
└── translation.vi.md      # final, written by tv.py merge
```

A **block** is text between blank lines: a paragraph, a dialogue line, a heading or a scene break. `001#12` is block 12 of segment 001.

```bash
python3 <skill dir>/scripts/tv.py init <source.md|.txt> --dir translations/<slug> [--max-words 2500]
python3 <skill dir>/scripts/tv.py status --dir translations/<slug>
python3 <skill dir>/scripts/tv.py check --dir translations/<slug> [--segment 003]
python3 <skill dir>/scripts/tv.py show --dir translations/<slug> 003#12-15
python3 <skill dir>/scripts/tv.py merge --dir translations/<slug>
```

## Pick the mode

- `continue <slug>`: read `00-brief.md`, `01-bible.md` and `tv.py status`, then resume at the first unfinished phase.
- `check <slug>`: run `tv.py check`, summarize errors and the warnings worth acting on, change nothing.
- Otherwise: a new translation. The source is a file path, or text pasted in the chat (save it to `translations/<slug>/source.md` first).

If the user says "dịch nhanh" or "không cần review", skip P3's reviewer (keep the script check) and say so in the final message. Never skip P1's approval unless the user explicitly says to go ahead without it.

At the start of each phase, tell the user in one line which phase you are in.

## P0 Prepare

1. Convert if needed: `.docx` → `textutil -convert txt <file> -output <file>.txt` (macOS) or `pandoc`; `.pdf`/`.epub` → ask the user for a text export, or use `pandoc`/Calibre if installed. Check that the converted text is complete (headings, italics lost are acceptable; missing paragraphs are not).
2. Pick a short kebab-case slug from the title. Run `tv.py init`. The default 2500 words per segment suits most stories; a chapter is never merged with the next one when it is long enough on its own.
3. Read the source: **completely** if it is under ~20,000 words; for longer works read the first segments fully and skim the rest segment by segment, noting characters, relationships and terms, and fill the bible as you go. Do not translate yet.

## P1 Bible and brief → `01-bible.md`, `00-brief.md` ⏸

Write both from the templates.

**Bible:**
- **Nhân vật:** every named character and every recurring unnamed one ("the old man"). "Người kể gọi là" is how the narration refers to them (anh, cô, chị, ông, bà, gã, hắn, lão, mụ, nàng, y, con bé, thằng nhóc, or the name). Base it on age, status, the narrator's attitude and the tone; it may change when the narrator's attitude does (add a note with the block where it changes).
- **Xưng hô:** one row per direction for every pair that speaks to each other (A→B and B→A are separate rows). Decide from age, family or social relation, intimacy, power, period and setting, and what the scene shows (cite the block). When a relationship changes (strangers → lovers, friends → enemies), add a row with "Từ đoạn". Mark rows you are unsure of with "(chưa chắc)".
- **Thuật ngữ:** non-person proper names, invented words, recurring phrases the author repeats on purpose, titles of things inside the story.
- **Thành ngữ, chơi chữ, chi tiết văn hoá:** each one with the chosen strategy (translate the meaning / use a Vietnamese equivalent / keep and add a note) and why.
- **Giọng văn:** concrete, with examples from the source; this is what the translator re-reads before each segment.

**Brief:** follow the template. Ask only what changes the translation and that you cannot settle from the text: audience and register, names, and work-specific problems (wordplay that carries the plot, dialect, the title). Each question gets a recommendation. Put safe defaults under "Giả định". At most 5 questions to answer.

Print in the chat: the summary, the pronoun matrix and narrator references in short form, and the questions. **⏸ Wait** for the user's answers and approval of the matrix. Then fill every "**Đã chốt:**", update the bible with the decisions, set `status: approved` in the brief.

A "**Trả lời:**" line is the user's. Never edit it. An empty answer under "Giả định" means accepted.

## P2 Translate, segment by segment → `segments/NNN.vi.md`

In order, one segment at a time. Before each segment, re-read: the bible's "Giọng văn", the matrix rows for the characters in this segment, the last 3 translated blocks of the previous segment, and "Tóm tắt đã dịch" (long works). Then:

1. Read the whole source segment before writing anything.
2. Translate block by block **following [style-vi.md](style-vi.md)**. Same number of blocks, same order: never merge or split blocks, keep headings as headings and scene breaks exactly as in the source. Inside a block, restructure sentences freely.
3. Something you cannot resolve (an ambiguous reference, a pun with no equivalent, a fact you cannot verify): write your best translation and append `[[? <câu hỏi ngắn>]]` in the block. Do not stop.
4. A new character, term or speaking pair appears: add it to the bible first, decide by the same rules, and list it under "Cần bạn xem" in your end-of-segment message. Never change an approved row on your own; if the text proves it wrong, ask.
5. Run `tv.py check --segment NNN`. Fix every error. For each warning, fix it or decide it is fine; do not churn text to silence a style hint that does not apply.
6. Add 1–3 lines for this segment under "Tóm tắt đã dịch".

Long works: after every ~5 segments, or at the end of a conversation, tell the user where you are and that they can continue in a new conversation with `/translate-vi continue <slug>`; everything needed is in the files.

**Parallel drafting** (only when the user asks and the bible is approved): one subagent per segment, each given the bible, style-vi.md and the previous segment's source summary. You still review and align every segment yourself before P3, and you own consistency.

## P3 Review → `reviews/NNN.md`

**P3a: script.** `tv.py check` on the whole project: 0 errors.

**P3b: independent reviewer.** Delegate to the `translation-reviewer` subagent with the project directory and the segment ids. For a short story send all segments in one call; for a long work, one call per ~3 segments (about 7,500 source words). Save its output to `reviews/NNN.md` (first segment id of the batch). No subagents in this tool: review it yourself, reading the Vietnamese alone first, and tell the user there was no independent review.
- Apply every finding you agree with; for findings you reject, add one line in the review file saying why.
- `blocker` findings: fix and send **only the changed blocks** (with `tv.py show` references) back for a second round. At most 2 rounds.
- Log a learning for every finding you agree with that reveals a pattern (see Self-improvement).

## P4 Finish

1. Resolve or keep the `[[? ]]` marks: answer what you can; the rest go to the user.
2. `tv.py merge` → `translation.vi.md`.
3. Tell the user (in Vietnamese): where the file is, word count, the key decisions (matrix, names), open `[[? ]]` questions with their block references, rows still marked "(chưa chắc)", and what the reviewer changed in one or two lines.
4. Invite corrections in this form: "003#12: …". Each correction the user makes is a learning; apply it to the bible first if it is a rule (a pronoun, a term), then to every block affected (search all segments, not only the one mentioned).

## Self-improvement

Use skill `self-improvement` (script `../self-improvement/scripts/learnings.py`) with agent name **`translate-vi`**. Never copy long passages of the work into a learning; quote at most one short sentence. Keys:

| Key | When |
|---|---|
| `pronoun.wrong-pair` | Wrong or inconsistent pronoun between two speakers |
| `pronoun.narrator` | Wrong or drifting narrator reference for a character |
| `meaning.mistranslation` | Meaning changed, idiom read literally, wrong referent |
| `meaning.omission` | Something in the source missing or softened in the translation |
| `term.inconsistent` | A name or term translated differently from the bible |
| `style.translationese` | Unnatural Vietnamese that a reader notices as translated |
| `style.register` | Wrong register or voice for the narrator or a character |
| `brief.should-have-asked` | A choice the user later reversed that should have been a question |
| `other` | Anything else |

When a style hint in `scripts/translationese.tsv` misfires repeatedly, or a translationese pattern keeps appearing that it does not catch, log it with a suggested change to that file.

**Never edit files in the skill or agent directories** while translating. Only log learnings.
