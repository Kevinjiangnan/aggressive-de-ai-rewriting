# Changelog / 更新日志

## v1.0.0 (2026-12-18)

**中文**

首个公开发布版本，面向中文严谨书面语（学术论文、文献综述、调研报告、课程心得、实习总结等）的独立去AI味与降AIGC特征改写技能包。

- **独立解耦**：移除对外部去AI味技能的依赖，仅凭单个 `SKILL.md` 即可独立运行。
- **双音节韵律与力度锚点**：明确中文正式书面语的自然双音节化原则及两条红线（不生造搭配、不篡改术语/缩写），新增“轻度定向调整”与“深度句法重组”两级触发锚点。
- **文档安全操作规范**：补充 `.docx` 替换前的 XML 巡检要求（`w:drawing`、`w:pict`、`v:imagedata`、`m:oMath`/`m:oMathPara`、页眉页脚与图/表题保护）及 run 级格式保真纪律。
- **交付模式与 Word 闸门**：默认仅在对话中输出纯净改写正文（先纯文本多轮迭代，仅在用户确认终稿要求交付或明令操作 Word 后才生成/回写 `.docx`）；新增可选显式触发的**审校模式**（`审校模式` / `附带对比`），按需附加简洁硬信息核对摘要。
- **配套资产**：附带中英双语说明（`README.md`、`README_EN.md`）、`examples/before_after.md` 机制对照示例及零依赖 `scripts/verify_fidelity.py` 保真校验与 `.docx` 巡检脚本。

**English**

Initial public release of the standalone Chinese formal-prose de-AI rewriting skill package.

- **Standalone Design**: Removed external skill coupling; `SKILL.md` operates independently with no other skills required.
- **Disyllabic Rhythm & Intensity Anchors**: Codified natural disyllabic cadence rules (no coined compounds, no edits to domain terms/abbreviations) and explicit triggers for light targeted adjustment vs. deep syntactic restructuring.
- **DOCX Safety Discipline**: Added XML inspection checks (`w:drawing`, `w:pict`, `v:imagedata`, `m:oMath`/`m:oMathPara`, headers/footers, captions) and run-level style preservation before replacing `.docx` paragraph text.
- **Delivery Modes & Word Gate**: Pure plain text in chat remains the default across revision rounds (Word `.docx` creation/write-back only occurs after explicit final confirmation or command); added opt-in Review Mode (`审校模式` / `附带对比`) for a concise hard-fact diff summary.
- **Companion Assets**: Bilingual docs (`README.md`, `README_EN.md`), `examples/before_after.md` mechanism pairs, and zero-dependency `scripts/verify_fidelity.py` checker/inspector.
