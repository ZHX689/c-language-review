# -*- coding: utf-8 -*-
"""Sync data/bank.json + data/course.json into the standalone GitHub Pages site."""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SITE = ROOT / "site"
INDEX = SITE / "index.html"


def main():
    bank = json.loads((DATA / "bank.json").read_text(encoding="utf-8"))
    course = json.loads((DATA / "course.json").read_text(encoding="utf-8"))
    html = INDEX.read_text(encoding="utf-8")

    counts = {t: sum(1 for q in bank if q.get("type") == t) for t in ("多选题", "单选题", "判断题")}
    total = len(bank)
    parts = course.get("parts", [])

    bank_js = json.dumps(bank, ensure_ascii=False, separators=(",", ":"))
    html, n = re.subn(
        r"^const BANK = .*;$",
        lambda _m: "const BANK = " + bank_js + ";",
        html,
        count=1,
        flags=re.M,
    )
    if n != 1:
        raise SystemExit("没有找到 const BANK 数据行")

    html, n = re.subn(
        r"^const PART_ORDER = .*;$",
        "const PART_ORDER = " + json.dumps(parts, ensure_ascii=False, separators=(",", ":")) + ";",
        html,
        count=1,
        flags=re.M,
    )
    if n != 1:
        raise SystemExit("没有找到 const PART_ORDER 数据行")

    replacements = [
        (r'(<b id="bankTotal">)\d+(</b>)', rf"\g<1>{total}\g<2>"),
        (r'(<span><b>)\d+(</b> 个章节</span>)', rf"\g<1>{len(parts)}\g<2>"),
        (
            r'(<span>多选题 <b>)\d+(</b> · 单选题 <b>)\d+(</b> · 判断题 <b>)\d+(</b></span>)',
            rf"\g<1>{counts['多选题']}\g<2>{counts['单选题']}\g<3>{counts['判断题']}\g<4>",
        ),
        (r'(<span id="poolInfo">全库 )\d+( 题</span>)', rf"\g<1>{total}\g<2>"),
        (r'(data-total=")\d+(">全库模考 · )\d+(题)', rf"\g<1>{total}\g<2>{total}\g<3>"),
        (r'(id="totalRange" min="10" max=")\d+(")', rf"\g<1>{total}\g<2>"),
        (r'(<span id="rangeMax">)\d+( 题</span>)', rf"\g<1>{total}\g<2>"),
    ]
    for pattern, replacement in replacements:
        html = re.sub(pattern, replacement, html, flags=re.S)

    INDEX.write_text(html, encoding="utf-8")
    shutil.copy2(DATA / "bank.json", SITE / "data" / "bank.json")
    shutil.copy2(DATA / "course.json", SITE / "data" / "course.json")
    print(f"synced site: total={total}, parts={len(parts)}, types={counts}")


if __name__ == "__main__":
    main()
