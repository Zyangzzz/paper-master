# Paper Master

Paper Master 用于把 Zotero 中的论文读书笔记存入 Obsidian。笔记沿用 Zotero 的分类目录，每个目录都有一份已读文献汇总。Zotero 分类变动后，可以按需同步已有笔记的位置。

## 工作内容

- 精读单篇论文：核对 Zotero 条目和 PDF，将实验结果章节以外的每张原文图及其解释写入笔记；实验结果图按论证需要选取。
- 多重分类：只在一个主分类保存完整笔记，其余分类通过 `_关联文献.md` 链接。
- 分类综述：`_分类综述.md` 仅汇总本目录已有完整笔记的文献；上级综述需要另行指定。
- 按需同步：收到同步请求后，脚本只读检查已有笔记与 Zotero 分类的差异；确认没有文件冲突后，由当前助手迁移笔记及相关链接。

## 项目结构

```text
skills/paper-master/
├── SKILL.md                         工作流入口
├── agents/openai.yaml               Codex 显示信息
├── references/sync.md               按需同步的迁移规则
├── references/figures.md            原文配图的导出与检查
├── assets/论文精读笔记模板.md          单篇笔记模板
├── assets/分类汇总模板.md              本目录综述模板
└── scripts/sync_audit.py            Zotero 分类差异只读审计
```

## 安装

需要本地 Zotero、Obsidian 和 Python 3。使用该 skill 的助手须有权限读取 Zotero PDF，并写入指定的 Obsidian vault。审计脚本只使用 Python 标准库。

配图宜使用能按指定分辨率裁切 PDF 的工具，例如 Poppler 的 `pdftoppm`。图号清单、逐图解释和导出要求见[配图规范](skills/paper-master/references/figures.md)。

克隆本仓库后，在 macOS/Linux 将 skill 链接到客户端的技能目录。Codex 用户级目录示例：

```bash
mkdir -p ~/.agents/skills
ln -s "$(pwd)/skills/paper-master" ~/.agents/skills/paper-master
```

Claude Code 可链接至 `~/.claude/skills/paper-master`。使用其他客户端时，按其文档把 `skills/paper-master` 放入该客户端支持的技能目录。Windows 可复制该目录。若客户端已存在同名 skill，先处理旧副本，避免列表出现两个条目。

在 Codex 输入 `$paper-master` 并从列表中选择。其他客户端按各自的技能调用方式使用。

## 使用

```text
$paper-master 请精读我 Zotero 中的《论文标题》，写入 Obsidian 并更新所属主分类的综述。

$paper-master 请同步现有文献笔记与 Zotero 分类。
```

首次使用时，如果助手找不到 Zotero 数据库或 Obsidian vault，请提供路径。文献目录默认为 `<vault>/Zotero`。可在 `<vault>/Zotero/模板/` 放同名模板，优先使用自己的格式。

单独运行只读审计：

```bash
python3 skills/paper-master/scripts/sync_audit.py \
  --vault "/path/to/Obsidian Vault" \
  --db "/path/to/Zotero/zotero.sqlite"
```

输出 JSON 包含 `checked_notes` 和 `changes`。变化类型包括 `change`、`missing_zotero`、`ambiguous_key`、`needs_primary_selection`；`target_exists` 表示迁移目标冲突。脚本不写入 Zotero 数据库或 vault。

## 数据与适用范围

笔记以 Zotero 条目 Key 关联来源；模板中的 `zotero://.../library/...` 是个人库示例。群组库需使用其实际 URI。当前审计工具按条目 Key 匹配，跨文献库同 Key 的情况必须先核实，不应自动迁移。

论文 PDF、Zotero 数据库、读书笔记及从论文截取的图片保存在用户本地。`.gitignore` 排除了常见数据库、PDF 和 Obsidian 配置文件。

## 开发与验证

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile skills/paper-master/scripts/sync_audit.py
```

修改工作流后，请检查相应模板、同步规则和 README，并运行上述测试。提交时在标题中说明具体改动；较大的更新还应在提交正文中列出内容和验证结果。问题和改进建议可通过 Issue 提出。

本仓库的 `skills/paper-master` 是维护源。建议让各客户端的技能目录链接到它，这样本机修改会立即生效；发布更新时再把项目文件推送到 GitHub。完整维护步骤见 [AGENTS.md](AGENTS.md)。

## 许可证

MIT，见 [LICENSE](LICENSE)。
