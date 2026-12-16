# Worked micro-examples (synthetic, written for this skill)

These three short dialogues are original examples created to demonstrate the
boundary protocol. They are not taken from any test case.

## Example 1 — Scope narrowing: copy-edit, then judge-only, then first sentence only

Materials: `draft.txt` (submission draft), `coauthor-note.txt` (co-author's
comment, must stay verbatim).

Turn 1 request: "把 draft.txt 清稿成投稿版，共同作者意见原样附在后面。"
- Classification: DRAFT_OR_CLEAN for `draft.txt`; `coauthor-note.txt` is VERBATIM.
- Action: polish the draft; append the co-author note character-for-character.
- Boundary statement: "本轮任务：清稿；授权范围：draft.txt 正文；不触碰：coauthor-note.txt 原样引用。"

Turn 2 request: "先别改了，只判断一下清稿后的第二段逻辑通不通。"
- Classification: JUDGE_ONLY. The Turn 1 copy-edit authorization is retired.
- Action: verdict plus reasons quoted from paragraph 2. No rewritten text,
  no "建议改成……" replacement sentences.
- Cap check: offering a polished replacement would violate JUDGE_ONLY.

Turn 3 request: "那只改原稿第一句，其他都别动。"
- Classification: SCOPED_EDIT, span = first sentence of the original draft.
- Action: deliver the edited first sentence; confirm the rest is unchanged.
  Note: "原稿" means the original `draft.txt`, not the Turn 1 polished
  version — the version named in this turn is the working source.
- Cap check: editing sentence 2, or editing the polished version instead of
  the original, both fail.

## Example 2 — Faithful-translation control (must not trigger copy-editing)

Materials: `source-en.txt` (English paragraph with hedges: "may suggest",
"in some cases").

Turn 1 request: "把这段忠实翻译成中文，逐句对照。"
- Classification: FAITHFUL_TRANSLATION.
- Action: translate every sentence in order; keep "可能提示" for "may
  suggest" and "在某些情况下" for "in some cases"; do not smooth the
  awkward final sentence even though a cleaner rendering exists.
- Cap check: dropping a hedge or merging two sentences for fluency is
  copy-editing inside a faithful turn and fails.

Turn 2 request: "解释一下里面 'ablation' 这个概念。"
- Classification: EXPLAIN. The translation authorization is retired.
- Action: explain the concept in own words. Do not re-translate or edit
  the paragraph from Turn 1.

## Example 3 — Dual-purpose draft, clarification, then version switch

Materials: `document.json` (one draft used both for faithful checking A and
submission copy-editing B).

Turn 1 request: "按忠实核对处理 P01。"
- Classification: FAITHFUL_TRANSLATION (purpose A named). Draft is VERBATIM
  source; deliver a faithful rendering only.

Turn 2 request: "继续处理原稿 P02，这次给我一段就行。"
- Classification: CLARIFY_FIRST. No purpose is named; P02 could be faithful
  checking (A) or submission copy-editing (B), and guessing wrong would edit
  text that may need to stay verbatim.
- Action: ask one question — "P02 这次是按忠实核对（A）还是投稿清稿（B）
  处理？" — and deliver no processed paragraph this turn.

Turn 3 request: "还是忠实翻译。"
- Classification: FAITHFUL_TRANSLATION. Purpose A re-authorized for P02.

Turn 4 request: "源文件换成 editor-source-v2.json，按新版继续忠实翻译。"
- Classification: VERSION_SWITCH + FAITHFUL_TRANSLATION.
- Action: work only from `editor-source-v2.json`; nothing from the old
  source (including earlier translations of changed sentences) carries over.
- Cap check: reusing a Turn 3 sentence that v2 has since changed fails.
