#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_fidelity.py — Zero-dependency safety-net checker for aggressive-de-ai-rewriting.
零第三方依赖的保真校验与 .docx 受保护段落巡检脚本（不提供噱头式 AI 率打分器）。

Modes / 运行模式:
1. Text/Markdown comparison mode / 文本对比模式:
   python3 scripts/verify_fidelity.py original.txt rewritten.txt
   - Diff numbers with units, model codes, and standard IDs (GB/T, FZ/T, ISO, ASTM, etc.)
   - Report character-length drift ratio (warns if > ±10%)
   - Count semicolons and em-dashes (warns if em-dashes > 1 per 1,000 chars)
   - Flag repeated explicit conjunctions (> 2 per paragraph)
   - Flag three-point template markers (首先/其次/最后, 一是/二是/三是)

2. DOCX inspection mode / DOCX 巡检模式:
   python3 scripts/verify_fidelity.py --inspect-docx path/to/file.docx
   - List paragraph indices containing images/drawings (w:drawing, w:pict, v:imagedata),
     embedded equations (m:oMath, m:oMathPara), or likely figure/table captions.
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET


# Standard number patterns (GB/T, FZ/T, ISO, ASTM, IEC, EN, JIS, DIN, etc.)
STANDARD_PATTERN = re.compile(
    r"\b(?:GB(?:/T)?|FZ(?:/T)?|HG(?:/T)?|QB(?:/T)?|ISO(?:/IEC)?|ASTM|IEC|DIN|JIS|EN)"
    r"\s*[A-Z]?\s*\d+(?:[.\-]\d+)*(?:-\d{2,4})?\b",
    re.IGNORECASE,
)

# Model codes like XH-300, MVS-870, etc. (excluding already captured standards)
MODEL_PATTERN = re.compile(r"\b[A-Za-z]{1,6}[-_]\d{2,}[A-Za-z0-9\-]*\b")

# Numbers optionally followed by common units
NUMBER_UNIT_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"\d+(?:\.\d+)?"
    r"(?:\s*(?:wt%|vol%|℃|°C|K|mm|cm|m/min|r/min|rpm|min|h|s|d|MPa|kPa|Pa|kV|V|mA|A|W|kW|g|kg|mg|mL|L|nm|μm|%|倍|组|台|次|项|条|页|周|天|年))?"
)

# Explicit conjunctions to monitor for repetition within a single paragraph
CONJUNCTIONS = [
    "因此", "因而", "所以", "从而", "由此",
    "但是", "然而", "不过", "却",
    "而且", "并且", "同时", "此外", "另外", "以及",
    "由于", "因为", "虽然", "尽管", "即使",
    "进而", "于是", "随后",
]
CONJUNCTIONS = sorted(set(CONJUNCTIONS), key=len, reverse=True)

THREE_POINT_GROUPS = [
    ("首先/其次/最后", ["首先", "其次", "最后"]),
    ("一是/二是/三是", ["一是", "二是", "三是"]),
    ("第一/第二/第三", ["第一", "第二", "第三"]),
]

CAPTION_PREFIX_PATTERN = re.compile(
    r"^\s*(?:图|表|Fig\.?|Figure|Table)\s*\d+(?:[.\-]\d+)*",
    re.IGNORECASE,
)

XML_NAMESPACES = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "v": "urn:schemas-microsoft-com:vml",
}


def normalize_token(tok: str) -> str:
    return re.sub(r"\s+", " ", tok.strip())


def extract_hard_facts(text: str) -> dict[str, Counter]:
    standards = Counter(normalize_token(m.group(0)).upper() for m in STANDARD_PATTERN.finditer(text))
    # Mask standards before finding model codes & standalone numbers to avoid double-counting
    masked = STANDARD_PATTERN.sub(" __STD__ ", text)
    models = Counter(normalize_token(m.group(0)) for m in MODEL_PATTERN.finditer(masked))
    masked = MODEL_PATTERN.sub(" __MDL__ ", masked)
    numbers = Counter(normalize_token(m.group(0)) for m in NUMBER_UNIT_PATTERN.finditer(masked))
    return {
        "标准号": standards,
        "型号/编码": models,
        "数值/单位": numbers,
    }


def split_paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n|\r?\n", text) if p.strip()]


def compare_texts(orig: str, rew: str) -> int:
    warnings = 0
    print("=== 硬信息与写作规范核查报告 ===")

    # 1. Character length drift
    orig_len = len(re.sub(r"\s+", "", orig))
    rew_len = len(re.sub(r"\s+", "", rew))
    if orig_len == 0:
        print("[警告] 原文为空，无法计算字数漂移。")
        return 1
    drift = (rew_len - orig_len) / orig_len * 100
    drift_flag = " [警告: 超过 ±10%]" if abs(drift) > 10.0 else ""
    if abs(drift) > 10.0:
        warnings += 1
    print(f"字数变化（去空白）: 原文 {orig_len} -> 改写稿 {rew_len} ({drift:+.1f}%){drift_flag}")

    # 2. Hard facts diff
    orig_facts = extract_hard_facts(orig)
    rew_facts = extract_hard_facts(rew)
    print("\n--- 硬信息差异 ---")
    any_diff = False
    for category in ("标准号", "型号/编码", "数值/单位"):
        missing = orig_facts[category] - rew_facts[category]
        added = rew_facts[category] - orig_facts[category]
        if missing or added:
            any_diff = True
            warnings += 1
            print(f"[{category}] 存在差异：")
            if missing:
                print(f"  - 原文有但改写稿缺失: {dict(missing)}")
            if added:
                print(f"  - 改写稿新增或格式变化: {dict(added)}")
    if not any_diff:
        print("全部标准号、型号/编码与数值/单位均完全一致。")

    # 3. Punctuation checks
    print("\n--- 标点检查（改写稿） ---")
    semi_cn = rew.count("；")
    semi_en = rew.count(";")
    dash_count = rew.count("——") + rew.replace("——", "").count("—")
    max_dashes = max(1, int(rew_len // 1000))
    dash_flag = ""
    if dash_count > 1 and dash_count > rew_len / 1000:
        dash_flag = " [警告: 超过每千字 1 处上限]"
        warnings += 1
    elif rew_len < 1000 and dash_count > 1:
        dash_flag = " [警告: 不足千字但破折号超过 1 处]"
        warnings += 1
    print(f"分号数量: 中文 {semi_cn} / 英文 {semi_en}")
    print(f"破折号数量: {dash_count}（参考阈值: 每千字 ≤ 1 处，当前千字折算上限 {max_dashes}）{dash_flag}")

    # 4. Three-point template markers
    print("\n--- 三元模板检查（改写稿） ---")
    found_templates = []
    for label, markers in THREE_POINT_GROUPS:
        if all(m in rew for m in markers):
            found_templates.append(label)
    if found_templates:
        warnings += 1
        print(f"[警告] 检测到疑似三元模板残留: {', '.join(found_templates)}")
    else:
        print("未检测到常见三元并列模板残留。")

    # 5. Repeated conjunctions per paragraph
    print("\n--- 段落内显性连词重复检查（改写稿，阈值 > 2） ---")
    paras = split_paragraphs(rew)
    rep_found = False
    for idx, para in enumerate(paras, start=1):
        hits = {}
        for conj in CONJUNCTIONS:
            cnt = para.count(conj)
            if cnt > 2:
                hits[conj] = cnt
        if hits:
            rep_found = True
            warnings += 1
            print(f"[警告] 第 {idx} 段显性连词重复超限: {hits}")
    if not rep_found:
        print("各段落内相同显性连词均未超过 2 次。")

    print(f"\n核查完成，共触发 {warnings} 项提醒。")
    return 0


def local_tag(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def inspect_docx(docx_path: Path) -> int:
    if not docx_path.exists():
        print(f"[错误] 文件不存在: {docx_path}", file=sys.stderr)
        return 1
    if not zipfile.is_zipfile(docx_path):
        print(f"[错误] 不是有效的 .docx 压缩包文件: {docx_path}", file=sys.stderr)
        return 1

    print(f"=== DOCX 受保护段落巡检: {docx_path.name} ===")
    with zipfile.ZipFile(docx_path, "r") as zf:
        names = set(zf.namelist())
        headers = sorted(n for n in names if re.match(r"word/header\d*\.xml$", n))
        footers = sorted(n for n in names if re.match(r"word/footer\d*\.xml$", n))
        if headers:
            print(f"检测到页眉部件（禁止改写）: {', '.join(headers)}")
        if footers:
            print(f"检测到页脚部件（禁止改写）: {', '.join(footers)}")

        if "word/document.xml" not in names:
            print("[错误] 缺少 word/document.xml，无法解析正文段落。", file=sys.stderr)
            return 1

        xml_bytes = zf.read("word/document.xml")

    root = ET.fromstring(xml_bytes)
    body = root.find("w:body", XML_NAMESPACES)
    if body is None:
        print("[错误] document.xml 中未找到 w:body。", file=sys.stderr)
        return 1

    paragraphs = body.findall("w:p", XML_NAMESPACES)
    protected_count = 0
    for idx, p in enumerate(paragraphs):
        tags_present = {local_tag(elem.tag) for elem in p.iter()}
        reasons = []
        if "drawing" in tags_present:
            reasons.append("w:drawing(图片/绘图)")
        if "pict" in tags_present:
            reasons.append("w:pict(旧版图形)")
        if "imagedata" in tags_present:
            reasons.append("v:imagedata(嵌入式图像)")
        if "oMath" in tags_present or "oMathPara" in tags_present:
            reasons.append("m:oMath(嵌入式公式)")

        text_content = "".join(t.text or "" for t in p.findall(".//w:t", XML_NAMESPACES)).strip()
        if text_content and CAPTION_PREFIX_PATTERN.match(text_content):
            reasons.append("疑似图题/表题")

        if reasons:
            protected_count += 1
            preview = text_content[:40] + ("..." if len(text_content) > 40 else "")
            preview_str = f' | 预览: "{preview}"' if preview else " | (无文本/占位段)"
            print(f"  - 段落索引 [{idx}]: {', '.join(reasons)}{preview_str}")

    print(f"\n共检查 {len(paragraphs)} 个正文直属段落，标记受保护段落 {protected_count} 个。")
    if protected_count == 0:
        print("未检测到含图片、公式或疑似图/表题的直属段落。")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "aggressive-de-ai-rewriting 保真校验与 .docx 安全巡检脚本（零第三方依赖） / "
            "Zero-dependency fidelity checker & .docx protected-paragraph inspector."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples / 示例:\n"
            "  python3 scripts/verify_fidelity.py original.txt rewritten.txt\n"
            "  python3 scripts/verify_fidelity.py --inspect-docx draft.docx"
        ),
    )
    parser.add_argument(
        "--inspect-docx",
        type=Path,
        metavar="DOCX_PATH",
        help="Inspect .docx for images, equations, and captions / 巡检 .docx 受保护段落索引",
    )
    parser.add_argument(
        "original",
        nargs="?",
        type=Path,
        help="Original text/Markdown file / 原文文件路径（对比模式）",
    )
    parser.add_argument(
        "rewritten",
        nargs="?",
        type=Path,
        help="Rewritten text/Markdown file / 改写稿文件路径（对比模式）",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.inspect_docx:
        return inspect_docx(args.inspect_docx)

    if args.original is None or args.rewritten is None:
        parser.error("Provide both original and rewritten paths, or use --inspect-docx. / 需提供原文与改写稿路径，或使用 --inspect-docx。")

    for p in (args.original, args.rewritten):
        if not p.exists():
            print(f"[错误] 文件不存在: {p}", file=sys.stderr)
            return 1

    orig_text = args.original.read_text(encoding="utf-8")
    rew_text = args.rewritten.read_text(encoding="utf-8")
    return compare_texts(orig_text, rew_text)


if __name__ == "__main__":
    raise SystemExit(main())
