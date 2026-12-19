# 部署、更新与维护

## GitHub

仓库根目录应包含 README.md、NOTICE.md、plugin.json、skills/、tests/、docs/ 与 .github/workflows/。本项目不使用开放源码许可证；发布前确认 NOTICE 的版权选择。不要上传任何私有数据、Token、真实案例报告或账号表；公开发布只包含工作流与模拟测试。

在 GitHub 创建空仓库（选择 Public、不要自动添加许可证或 README），在本目录执行：

    git init -b main
    git add README.md NOTICE.md plugin.json .gitignore skills tests docs .github
    git diff --cached --stat
    git commit -m "Release Creator Business Intelligence v1.2.0"
    git remote add origin <YOUR_REPOSITORY_HTTPS_URL>
    git push -u origin main

首次推送需配置自己的 GitHub 登录；不把凭证写入文件。若仓库已有内容，先克隆并检查，不强制推送。如果需要固定发布版本，可在远端确认后打标签并创建 Release：

    git tag -a v1.2.0 -m "Creator Business Intelligence 1.2.0"
    git push origin v1.2.0

GitHub Actions workflow 在 push 与 pull_request 时执行本地模拟测试（实际远程运行结果需看 GitHub）。

## 使用者安装与更新

跟随 README 的独立技能安装方式；更新时备份旧目录，从明确版本下载并比对变更，保留用户私人数据但不要拷进技能目录。复用技能无需 API key。联网研究、文件操作、飞书认证和数据访问依赖当前宿主提供的授权能力；遇到限制时改用截图或导出，不绕过访问限制。

## 插件发布准备

根目录 plugin.json 使用 portable Agent Plugins manifest；skills/ 中仅包含一个独立技能。压缩为单一根目录的 ZIP，避免把单独私有报告、.git 或缓存塞入插件。可作为宿主本地安装和开发者提交的候选素材。GitHub 仓库公开不代表官方插件市场已上架；若未来申请官方发布，需开发者身份、发行信息与实际安装测试，并遵循当时的提交审核流程。没有配置任何 MCP 服务器，不能当作授权连接器或爬虫。

官方参考：
- https://developers.openai.com/codex/skills
- https://developers.openai.com/plugins/build/plugins
- https://developers.openai.com/plugins/deploy/submission
- https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github
