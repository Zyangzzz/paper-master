# Paper Master 维护约定

`skills/paper-master` 是本仓库唯一的 skill 维护源。修改技能说明、模板、脚本或参考文档时，按以下顺序收尾：

1. 运行 `python3 -m unittest discover -s tests -v`，并检查新增或改动的链接、模板和脚本。
2. 检查本机 Codex、Claude Code 和 Antigravity 的 `paper-master` 入口是否指向本仓库的 `skills/paper-master`。优先使用目录链接；如客户端使用独立副本，更新副本并比较内容。
3. 提交信息要写明这次具体改动。标题点出受影响的功能或文档和实际变化；涉及多个改动时，在正文列出主要内容及验证结果。避免使用只有“更新 skill”“修复问题”等笼统含义的标题。
4. 对拥有 `Zyangzzz/paper-master` 写权限的维护者，将通过验证的项目文件同步到该 GitHub 仓库，并核对远端 `main` 与 CI。其他贡献者在自己的 fork 提交 Pull Request。
5. 论文 PDF、Zotero 数据库、Obsidian vault 和从论文裁切的图片只保存在用户本地，不提交到本仓库。

若用户明确要求只在本地修改，按该次要求处理。不要把用户的笔记内容或本机绝对路径写入公开仓库。
