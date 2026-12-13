# -*- coding: utf-8 -*-
"""导出本机 5 个 skill 根目录下的全部 skill 清单（按名称去重）。"""
import csv
import json
import re
from pathlib import Path

ROOT_MAP = [
    (r"C:\Users\25803\.codex\skills", ".codex"),
    (r"C:\Users\25803\.dsh\skills", ".dsh"),
    (r"C:\Users\25803\.workbuddy\skills", ".workbuddy"),
    (r"C:\Users\25803\.agents\skills", ".agents"),
    (r"C:\Users\25803\.claude\skills", ".claude"),
]
OUT_MD = Path(r"D:\finance-media-ai\docs\SKILLS_INVENTORY.md")
OUT_CSV = Path(r"D:\finance-media-ai\docs\skills_inventory.csv")


def split_frontmatter(text: str):
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    block = text[3:end]
    body = text[end + 4:]
    data = {}
    key = None
    for raw in block.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m and not line.startswith(" "):
            key = m.group(1)
            data[key] = m.group(2).strip()
        elif key and line.startswith((" ", "\t")):
            data[key] = (data.get(key, "") + " " + line.strip()).strip()
    return data, body


def clean_desc(v: str) -> str:
    v = (v or "").strip()
    v = re.sub(r"^[>|][-+]?\s*", "", v)  # YAML 折叠标记
    v = v.strip("'\"")
    v = re.sub(r"\s+", " ", v)
    v = v.lstrip("：:；;，,、 ")
    # 取第一个句号/问号/感叹号前的短句，最长 120 字
    m = re.split(r"(?<=[。.!?！？])\s*", v, maxsplit=1)
    s = m[0] if m and m[0] else v
    return s[:120].strip()


def body_fallback(body: str) -> str:
    for line in body.splitlines():
        t = line.strip()
        if not t or t.startswith("#") or t.startswith("```"):
            continue
        return clean_desc(t)
    return ""


skills = {}
for root, label in ROOT_MAP:
    rp = Path(root)
    if not rp.exists():
        continue
    for d in sorted(rp.iterdir()):
        if not d.is_dir() or d.name.startswith((".", "_")):
            continue
        entry = skills.setdefault(d.name, {"name": d.name, "roots": [], "desc": ""})
        entry["roots"].append(label)
        skill_md = d / "SKILL.md"
        if skill_md.exists() and not entry["desc"]:
            try:
                text = skill_md.read_text(encoding="utf-8", errors="replace")
            except Exception:
                text = ""
            fm, body = split_frontmatter(text)
            desc = clean_desc(fm.get("description", "")) or body_fallback(body)
            if desc:
                entry["desc"] = desc

rows = [skills[k] for k in sorted(skills.keys(), key=lambda x: x.lower())]

OUT_MD.parent.mkdir(parents=True, exist_ok=True)
with OUT_MD.open("w", encoding="utf-8") as f:
    f.write("# 本机全部已安装 Skill 清单（按名称去重）\n\n")
    f.write(f"- 扫描根目录：{len([r for r, _ in ROOT_MAP if Path(r).exists()])} 个（.codex / .dsh / .workbuddy / .agents / .claude）\n")
    f.write(f"- 唯一 skill 数：**{len(rows)}**\n")
    f.write("- 说明：同一名称可能装在多个目录，已合并；用途取自 SKILL.md 的 description 首句。\n\n")
    f.write("| # | 名称 | 所在目录 | 一句话用途 |\n|---|---|---|---|\n")
    for i, r in enumerate(rows, 1):
        roots = " / ".join(sorted(set(r["roots"])))
        desc = r["desc"].replace("|", "／")
        f.write(f"| {i} | `{r['name']}` | {roots} | {desc} |\n")

with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "roots", "description"])
    for r in rows:
        w.writerow([r["name"], " / ".join(sorted(set(r["roots"]))), r["desc"]])

missing = sum(1 for r in rows if not r["desc"])
print(json.dumps({"unique": len(rows), "missing_desc": missing,
                  "md": str(OUT_MD), "csv": str(OUT_CSV)}, ensure_ascii=False))
