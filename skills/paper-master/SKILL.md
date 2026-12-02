---
name: paper-master
description: Use when asked to read a paper from local Zotero into an Obsidian literature note and category synthesis, or to synchronize existing notes after Zotero collection changes.
---

# Paper Master

根据 Zotero 中的论文，在 Obsidian 保存精读笔记，并维护所属分类的文献汇总。用户指定论文时处理该论文；用户提出同步时，才检查已有笔记与 Zotero 分类是否一致。

## 资料与模板

- 确认 Zotero 数据源和 Obsidian vault。文献目录默认为 `<vault>/Zotero`。优先使用现成的 Zotero 接口；如需查询 SQLite，只读操作。无法定位时向用户询问路径。
- 用 Zotero 条目 Key 核对论文、PDF、所属分类和已有笔记。同名论文或不同版本无法区分时，先核对来源。
- 优先使用 vault 中 `Zotero/模板/` 下的同名模板；缺少模板时，使用随附的[精读笔记模板](assets/论文精读笔记模板.md)和[分类汇总模板](assets/分类汇总模板.md)。

## 精读归档

1. 阅读 PDF 正文、图表、表注、结论及可得附录，在笔记中写明阅读范围。只有摘要或部分页面时，向用户说明材料缺口。
2. 先列出论文正文中每张图的图号、所在章节、页码及作用。**实验结果章节以外的图全部纳入笔记**，包括 Introduction 中用于说明问题或动机的测试结果图，以及背景、问题分析和方法章节的示意图；有多个子图时解释各子图如何共同支撑作者的论述。实验结果章节的图可选取关键图。按[配图与解读规范](references/figures.md)从 PDF 原页裁切，保存到笔记旁的 `_assets/<条目 Key>/`。
3. 为多重分类的论文选择一个主分类。完整笔记只存于 `<文献目录>/<主分类路径>/<论文标题>.md`；重名时在文件名后加条目 Key。其他分类通过 `_关联文献.md` 链接完整笔记。将分类名转换为安全的文件夹名，元数据中保留对应的 Zotero 分类路径和 ID。
4. 按模板写清研究背景、具体问题、动机、挑战、核心思路、方法及关键实验。涉及优化或算法时，保留解释机制所需的公式及变量定义。实验部分交代真实硬件、仿真或纯数值的类型与规模、软件、工作负载、基线和代码地址。区分作者报告的结果与读者的分析；缺失的信息标为“未报告”或“未核实”。
   写作时用具体步骤、条件和数据说明判断；删去“具有重要意义”“值得关注”等不能增加信息的套话。各节各讲一层内容，避免反复复述摘要。篇幅以讲清机制和证据为准。
5. 更新主分类**本目录**的 `_分类综述.md`，仅纳入该目录已有完整精读笔记的论文。每篇提供笔记和 Zotero 链接，并比较研究问题、方法、实验条件和结果。上级目录的综述由用户另行指定。
6. 按条目 Key 查重。更新已有笔记时保留手写内容；完成后对照图号清单检查非实验结果章节的图是否全部入笔记且逐图有解释，再核对原文链接、图片、其他分类的入口及综述引用，报告保存位置和阅读范围。

## 用户明确要求同步时

运行 `python3 scripts/sync_audit.py --vault <vault> --db <zotero.sqlite>`，读取 JSON 审计结果。脚本只读；需要迁移时按[同步流程](references/sync.md)执行。没有变化便结束。

## 数据约定

完整笔记记录 `zotero_key`、`zotero_pdf_key`、`zotero_collection`、`zotero_collection_id` 和 `zotero_collection_ids`；最后一项包含论文所属的全部分类 ID。模板中的 `library` URI 适用于个人库。群组库须使用对应 URI，并在迁移前核对条目身份，尤其是不同库存在相同 Key 时。
