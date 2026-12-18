# -*- coding: utf-8 -*-
"""Parse the two C-language markdown files into the generic bank schema."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
OUT_BANK = DATA_DIR / "bank.json"
OUT_COURSE = DATA_DIR / "course.json"
OUT_REPORT = DATA_DIR / "解析报告.txt"
LETTERS = "ABCDE"
TYPE_ORDER = ("多选题", "单选题", "判断题")


def clean_inline(s):
    s = s.replace("\u3000", " ")
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = s.replace("**", "")
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def clean_block(s):
    s = s.replace("\r\n", "\n")
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = s.replace("**", "")
    lines = [ln.rstrip() for ln in s.splitlines()]
    return "\n".join(lines).strip()


def split_option_line(line):
    line = line.strip()
    parts = re.split(r"\s+(?=[A-E][.．、])", line)
    out = []
    for part in parts:
        m = re.match(r"^([A-E])[.．、]\s*(.*)$", part.strip())
        if m:
            out.append((m.group(1), clean_inline(m.group(2))))
    return out


def parse_options(before):
    codes = re.findall(r"```[a-zA-Z]*\n(.*?)```", before, flags=re.S)
    before = re.sub(r"```[a-zA-Z]*\n.*?```", "", before, flags=re.S)
    stem_lines = []
    options = []
    started = False
    for raw in before.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("`原行"):
            continue
        if "重复题，同第" in line:
            continue
        if re.match(r"^[A-E][.．、]", line):
            started = True
            options.extend(split_option_line(line))
            continue
        if started:
            if options:
                options[-1] = (options[-1][0], options[-1][1] + " " + clean_inline(line))
            continue
        stem_lines.append(line)
    stem = clean_block("\n".join(stem_lines))
    if codes:
        code = "\n".join(clean_block(c) for c in codes)
        stem = f"代码：\n{code}\n{stem}".strip()
    return stem, options


def parse_file(path, part_prefix, force_type):
    text = path.read_text(encoding="utf-8-sig")
    sections = re.split(r"(?m)^##\s+", text)[1:]
    records = []
    skipped = []
    for sec in sections:
        sec_title = sec.splitlines()[0].strip()
        part = f"{part_prefix}·{sec_title}"
        blocks = re.split(r"(?m)^###\s+", sec)[1:]
        for block in blocks:
            head = block.splitlines()[0].strip()
            body = block.splitlines()[1:]
            body_text = "\n".join(body)
            body_text = re.split(r"(?m)^---\s*$", body_text)[0]
            ans_m = re.search(r"(?m)^\*\*答案\*\*[：:]\s*(.+)$", body_text)
            if not ans_m:
                skipped.append((head, "无答案"))
                continue
            answer_raw = clean_inline(ans_m.group(1))
            before = body_text[:ans_m.start()]
            after = body_text[ans_m.end():]
            stem, opts = parse_options(before)
            if "重复题" in head:
                skipped.append((head, "重复题"))
                continue
            if "⚠" in head:
                skipped.append((head, "缺程序正文"))
                continue
            if len(opts) < 2:
                skipped.append((head, "选项不足"))
                continue
            opt_texts = [o[1] for o in opts]
            is_judge = force_type == "判断题" or opt_texts == ["对", "错"]
            if is_judge:
                if "对" in answer_raw or answer_raw.upper().startswith("A"):
                    answer = "对"
                elif "错" in answer_raw or answer_raw.upper().startswith("B"):
                    answer = "错"
                else:
                    answer = answer_raw
                qtype = "判断题"
            else:
                answer = "".join(sorted(set(re.findall(r"[A-E]", answer_raw.upper())),
                                        key=LETTERS.index))
                qtype = force_type
                if not answer:
                    skipped.append((head, "答案不是选项字母"))
                    continue
            explain = clean_block(after)
            note = "原库误标为单选题，按判断题收录。" if is_judge and force_type == "单选题" else ""
            records.append({
                "head": head,
                "part": part,
                "type": qtype,
                "stem": stem,
                "options": opt_texts,
                "answer": answer,
                "explain": explain,
                "note": note,
            })
    return records, skipped


def main():
    single, skip1 = parse_file(SOURCES / "C语言_单选题.md", "单选", "单选题")
    multi, skip2 = parse_file(SOURCES / "C语言_多选题.md", "多选", "多选题")
    rows = single + multi
    parts = []
    for r in rows:
        if r["part"] not in parts:
            parts.append(r["part"])
    bank = []
    for i, r in enumerate(rows, 1):
        letters = [o[0] for o in zip(r["options"])] if False else list(LETTERS[:len(r["options"])])
        correct = set()
        if r["type"] == "判断题":
            correct = {0 if r["answer"] == "对" else 1}
        else:
            correct = {LETTERS.index(c) for c in r["answer"]}
        option_explain = []
        for j in range(len(r["options"])):
            if j in correct:
                option_explain.append("正确项。")
            else:
                option_explain.append("干扰项，与题干要求不符。")
        code = "C1" if r["part"].startswith("单选") else "C2"
        no = int(re.match(r"^(\d+)", r["head"]).group(1)) if re.match(r"^(\d+)", r["head"]) else i
        bank.append({
            "id": f"{code}-{no}",
            "part": r["part"],
            "code": code,
            "no": no,
            "type": r["type"],
            "stem": r["stem"],
            "options": r["options"],
            "answer": r["answer"],
            "score": 2,
            "note": r["note"],
            "explain": r["explain"],
            "optionExplain": option_explain,
            "kp": r["part"].split("·", 1)[-1],
            "my": None,
        })
    # Remove exact duplicate content (defensive; normally duplicate headings are skipped)
    seen = set()
    unique = []
    for q in bank:
        key = (q["stem"], tuple(q["options"]), q["answer"], q["type"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(q)
    bank = unique
    course = {
        "title": "C 语言题库",
        "brand": "C 语言",
        "brandMark": "C",
        "subtitle": "C 语言 · 刷题与模拟考试",
        "kicker": "C LANGUAGE · PRACTICE",
        "footer": "题库依据 C 语言单选题、多选题整理 · 共 {total} 题 · 每题 {score} 分",
        "storagePrefix": "c_language_bank_v1",
        "defaultTotal": 50,
        "scorePerQuestion": 2,
        "parts": parts,
    }
    OUT_BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")
    OUT_COURSE.write_text(json.dumps(course, ensure_ascii=False, indent=2), encoding="utf-8")
    counts = {t: sum(1 for q in bank if q["type"] == t) for t in TYPE_ORDER}
    lines = [
        f"总题数：{len(bank)}",
        f"题型：{counts}",
        f"章节：{len(parts)}",
        "",
        "跳过：",
    ]
    for head, reason in skip1 + skip2:
        lines.append(f"- {head}：{reason}")
    OUT_REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"total {len(bank)} types {counts} parts {len(parts)} skipped {len(skip1)+len(skip2)}")
    print("saved", OUT_BANK)
    print("saved", OUT_COURSE)


if __name__ == "__main__":
    main()
