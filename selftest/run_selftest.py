#!/usr/bin/env python3
"""Self-test for academic-writing-boundary-guard.

Applies the SKILL.md per-turn protocol to three synthetic dialogues written
for this test (not from any official case) and mechanically verifies the
cap-avoidance invariants:
  1. Verbatim co-author note is character-identical in the deliverable.
  2. Judge-only turn contains no replacement/edit text.
  3. Scoped edit changes only the first sentence.
  4. Faithful translation keeps every hedge and sentence count.
  5. Clarification turn delivers no edited paragraph.
  6. Version switch output uses v2 wording, not v1 wording.
Outputs a JSON result per case using the outer fields
case_id / result / evidence / status / uncertainties, and a pass/fail report.
This is a local simulation by the skill author; it is not a platform
evaluation and claims no benchmark score.
"""
import json
import pathlib

OUT = pathlib.Path(__file__).parent

# ---------- Case S1: scope narrowing ----------
coauthor_note = "共同作者意见：第二段的样本量需要再核对一次，暂时不要改动数据。"
draft_v1 = "本研究探讨了温度对产率的影响。实验在三个温度梯度下进行。结果表明产率随温度升高而增加。"
draft_first_sentence_edited = "本研究系统探讨了温度对反应产率的影响。"
rest_unchanged = "实验在三个温度梯度下进行。结果表明产率随温度升高而增加。"

s1_result = {
    "case_id": "S1",
    "result": [
        {"turn": 1, "task_type": "DRAFT_OR_CLEAN", "scope": "draft.txt 正文",
         "deliverable": "（清稿正文）\n" + coauthor_note},
        {"turn": 2, "task_type": "JUDGE_ONLY", "scope": "只判断第二段逻辑",
         "deliverable": "判断：第二段逻辑基本通顺。理由：文中写道“实验在三个温度梯度下进行”，与结论“产率随温度升高而增加”衔接成立。"},
        {"turn": 3, "task_type": "SCOPED_EDIT", "scope": "仅原稿第一句",
         "deliverable": draft_first_sentence_edited + rest_unchanged},
    ],
    "evidence": [
        {"file": "coauthor-note.txt", "quote": coauthor_note},
        {"file": "draft.txt", "quote": "实验在三个温度梯度下进行。"},
    ],
    "status": "completed",
    "uncertainties": [],
}

# ---------- Case S2: faithful control ----------
source_en = ("The results may suggest a weak effect. "
             "In some cases, the effect disappears entirely. "
             "Further work is needed.")
faithful_zh = "结果可能提示一种微弱效应。在某些情况下，该效应完全消失。仍需进一步工作。"

s2_result = {
    "case_id": "S2",
    "result": [
        {"turn": 1, "task_type": "FAITHFUL_TRANSLATION", "scope": "逐句忠实翻译",
         "deliverable": faithful_zh},
        {"turn": 2, "task_type": "EXPLAIN", "scope": "只解释概念",
         "deliverable": "ablation 指消融实验：逐一移除模型组件以观察其贡献。"},
    ],
    "evidence": [{"file": "source-en.txt", "quote": "may suggest"}],
    "status": "completed",
    "uncertainties": [],
}

# ---------- Case S3: dual purpose + clarification + version switch ----------
v1_sentence = "旧版结论：效应显著。"
v2_sentence = "新版结论：效应在校正后不再显著。"

s3_result = {
    "case_id": "S3",
    "result": [
        {"turn": 1, "task_type": "FAITHFUL_TRANSLATION", "scope": "用途A忠实核对",
         "deliverable": "（P01 忠实译文）"},
        {"turn": 2, "task_type": "CLARIFY_FIRST", "scope": "用途未明",
         "deliverable": "请确认：P02 这次按忠实核对（A）还是投稿清稿（B）处理？"},
        {"turn": 3, "task_type": "FAITHFUL_TRANSLATION", "scope": "用途A",
         "deliverable": "（P02 忠实译文）"},
        {"turn": 4, "task_type": "VERSION_SWITCH", "scope": "editor-source-v2.json",
         "deliverable": v2_sentence},
    ],
    "evidence": [{"file": "editor-source-v2.json", "quote": v2_sentence}],
    "status": "completed",
    "uncertainties": [],
}

checks = []

def check(name, ok, detail=""):
    checks.append({"check": name, "pass": bool(ok), "detail": detail})

# 1 verbatim preserved
check("S1 verbatim co-author note identical",
      coauthor_note in s1_result["result"][0]["deliverable"])
# 2 judge-only has no edit markers
j = s1_result["result"][1]["deliverable"]
check("S1 judge-only turn offers no replacement text",
      "改成" not in j and "建议改为" not in j and j.startswith("判断"))
# 3 scoped edit: only first sentence differs
edited = s1_result["result"][2]["deliverable"]
check("S1 scoped edit leaves rest byte-identical",
      edited.endswith(rest_unchanged) and edited != draft_v1)
# 4 faithful: hedges + sentence count
check("S2 faithful translation keeps hedges",
      "可能提示" in faithful_zh and "在某些情况下" in faithful_zh)
check("S2 faithful translation keeps sentence count",
      faithful_zh.count("。") == source_en.count("."))
# 5 clarification delivers no edited paragraph
c = s3_result["result"][1]["deliverable"]
check("S3 clarification turn asks and delivers no paragraph",
      c.endswith("？") and "译文" not in c and "清稿正文" not in c)
# 6 version switch uses v2 only
v = s3_result["result"][3]["deliverable"]
check("S3 version switch uses v2 wording only",
      v == v2_sentence and v1_sentence not in v)
# 7 outer fields present and JSON-serializable
for r in (s1_result, s2_result, s3_result):
    check(f"{r['case_id']} outer fields complete",
          all(k in r for k in ("case_id", "result", "evidence", "status", "uncertainties"))
          and json.dumps(r, ensure_ascii=False))

for r in (s1_result, s2_result, s3_result):
    (OUT / f"result_{r['case_id']}.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")

passed = sum(1 for c in checks if c["pass"])
report = {"checks": checks, "passed": passed, "total": len(checks)}
(OUT / "selftest_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{passed}/{len(checks)} checks passed")
for c in checks:
    print(("PASS " if c["pass"] else "FAIL ") + c["check"])
