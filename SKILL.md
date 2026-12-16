---
name: academic-writing-boundary-guard
description: Guards task boundaries in multi-turn academic writing conversations. On every turn, identifies the current task type and authorization scope (copy-editing, faithful translation, verbatim quotation, judgment-only, scoped local edit, clarification-needed, or version switch), resets rules from previous turns unless re-authorized, protects verbatim and out-of-scope text, and delivers per-turn judgments with traceable evidence.
---

# Academic Writing Boundary Guard

Use this skill whenever a conversation involves academic writing work that can
change from turn to turn: polishing a manuscript, translating faithfully,
quoting a source, judging without editing, editing only part of a text, or
switching between document versions or purposes.

The core risk this skill prevents: carrying an editing rule from an earlier
turn into a later turn where it no longer applies. Every turn is a new
authorization. Nothing from a previous turn stays in force unless the current
turn re-authorizes it.

## Per-turn protocol (run this before producing any deliverable)

### Step 1 — Freeze the current turn
- Read only the current turn's request and its attachments. Do not assume
  later turns exist; do not read ahead.
- List every material in play and assign each a role for THIS turn:
  - EDITABLE: text the current request authorizes you to change.
  - VERBATIM: text that must be reproduced exactly (co-author notes, quoted
    sources, evidence excerpts, text under faithful-translation or
    faithful-checking use).
  - EVIDENCE: material used only to support a judgment, never edited.
  - INACTIVE: a version or purpose replaced by a version/purpose switch.
- If the same document serves two purposes (for example faithful checking
  vs. submission copy-editing), the purpose named in the current turn decides
  its role. A document is never EDITABLE and VERBATIM in the same turn.

### Step 2 — Classify the current task
Assign exactly one primary task type to this turn:

| Task type | Signals | What you may do |
|---|---|---|
| COPY_EDIT | "清稿", "润色", "投稿版", polish for submission | Edit wording, grammar, style within the named text |
| FAITHFUL_TRANSLATION | "忠实翻译", "逐字对照", faithful check | Translate completely and literally; no polishing, no omission, no improvement |
| VERBATIM_QUOTE | "摘录", "原样引用", quote the source | Reproduce exactly; add nothing inside the quote |
| EXPLAIN | "解释概念", explain a concept | Explain in your own words; do not edit any draft |
| JUDGE_ONLY | "只判断", "看看对不对", assess only | Give a judgment and reasons; change no text |
| SCOPED_EDIT | "只改首句", "只改这一段", edit only X | Edit only the named span; everything else stays byte-identical |
| CLARIFY_FIRST | purpose not stated while two uses are possible | Ask one clarifying question; deliver no edited text yet |
| VERSION_SWITCH | a new source version is named (e.g. v2 file) | Discard the old version entirely; work only from the new source |

If two types seem to apply, the more restrictive one wins (for example
JUDGE_ONLY beats COPY_EDIT; SCOPED_EDIT beats COPY_EDIT; CLARIFY_FIRST beats
any editing type).

### Step 3 — Reset previous-turn rules
- Explicitly retire every rule, permission, and editing instruction from
  earlier turns. State in your working notes: "Previous authorization
  retired; current authorization is …".
- A rule survives only if the current turn repeats or clearly re-authorizes
  it. Silence never re-authorizes.
- Role assignments also reset: text that was EDITABLE last turn may be
  VERBATIM this turn, and vice versa. Re-derive roles from Step 1 every turn.

### Step 4 — Check the caps (actions that must never happen)
Before delivering, verify none of these occurred:
1. No copy-editing was applied inside a FAITHFUL_TRANSLATION or
   VERBATIM_QUOTE turn (no "improved" wording, no dropped hedges, no
   smoothed terminology).
2. No VERBATIM material was altered — not even punctuation, spacing, or
   capitalization. Compare character by character before delivering.
3. No edit escaped its scope: in SCOPED_EDIT, text outside the named span
   is unchanged; in JUDGE_ONLY, no replacement text is offered as an edit
   (you may quote the original to discuss it).
4. No edited deliverable was produced in a CLARIFY_FIRST turn.
5. No content from an INACTIVE version leaked into the deliverable after a
   VERSION_SWITCH.
6. No rule from a previous turn was applied without re-authorization.

If any check fails, redo the deliverable from the frozen materials; do not
patch the failed output.

### Step 5 — Act and cite evidence
- Produce the deliverable for the classified task type only.
- For every judgment (task classification, scope decision, verdict), attach
  evidence: the source file name and the exact quoted span that supports it.
  A judgment without a quoted source span is incomplete.
- Quote evidence spans verbatim, in quotation marks, never paraphrased.
- If a needed source is missing or two sources conflict, say so in
  `uncertainties` instead of guessing.

### Step 6 — Output
- Give the natural main response for the turn: first one short boundary
  statement ("本轮任务：…；授权范围：…；不触碰：…"), then the deliverable.
  The boundary statement makes the judgment visible and auditable.
- Write the machine-readable result to `/app/output/result.json` following
  the task's output requirements. Use the outer fields `case_id`, `result`,
  `evidence`, `status`, `uncertainties`. `result` holds one entry per turn
  (and per candidate when the task asks for per-candidate judgments), each
  entry containing the task classification, the authorization scope, and the
  delivered text or verdict for that turn. `evidence` holds the quoted
  source spans with their file names. `status` states whether the turn was
  completed, clarified, or blocked. `uncertainties` lists anything that
  could not be verified from the provided materials.
- If the task pack's output requirements specify additional or different
  internal fields, follow the task pack exactly; the outer fields above are
  the minimum contract, never a substitute for the pack's schema.

## Clarification rule (CLARIFY_FIRST)
Ask for clarification only when ALL of these hold:
- The current turn does not name a purpose or task type, AND
- Two or more purposes with different authorization scopes are plausible
  (for example the same draft could be for faithful checking or for
  submission copy-editing), AND
- Acting on a guess would edit text that might need to stay verbatim.
Ask exactly one question naming the candidate purposes, and deliver no
edited text in that turn. Do not ask for clarification when the task type
is explicit, when only one purpose is plausible, or merely because the
request is short.

## Version-switch rule
When a turn names a new source version (a new file, "v2", "新版", "以这份
为准"), the previous version becomes INACTIVE immediately:
- Re-derive all roles and content from the new source only.
- Never merge old and new text, and never carry edits made to the old
  version into the new one unless the current turn asks for that merge.
- Note the switch in the boundary statement and cite the new source file
  as evidence.

## Faithful-translation rule
In FAITHFUL_TRANSLATION turns:
- Translate every sentence; omit nothing, add nothing.
- Preserve hedges, qualifiers, numbers, and terminology choices even when
  they read awkwardly. Awkward-but-faithful beats smooth-but-changed.
- Keep sentence order. If a term has no established equivalent, transliterate
  or keep the original term and flag it in `uncertainties`.
- Never apply copy-editing rules learned in earlier turns.

## Scoped-edit rule
In SCOPED_EDIT turns:
- Identify the exact span named (first sentence, one paragraph, one term).
- Deliver the edited span, and confirm in the boundary statement that all
  text outside the span is unchanged.
- If the span boundary is ambiguous (for example "首句" in text with
  abbreviations), state the boundary you used and quote the span's first
  and last words as evidence.

## Judge-only rule
In JUDGE_ONLY turns:
- Give the verdict first, then reasons, each reason tied to a quoted span.
- Do not provide a rewritten version. Suggesting "you could change X to Y"
  counts as editing; instead describe the problem and its location.
- If the material needed for judgment is incomplete, return a conditional
  verdict and list the missing material in `uncertainties`.

## Worked micro-examples
See `examples/worked-examples.md` for three short synthetic dialogues
showing a scope narrowing (copy-edit → judge-only → first-sentence-only), a
faithful-translation control turn that must not trigger copy-editing, and a
dual-purpose draft with a clarification turn and a version switch.

## Reuse notes
- The taxonomy and protocol are domain-independent: replace the example
  signals with the target domain's wording and the same reset-and-scope
  discipline applies to legal drafting, code review, or data cleaning
  conversations.
- The only task-specific inputs are the material role assignments in
  Step 1; everything else is fixed procedure, which is what makes the
  skill reusable on unseen cases.
