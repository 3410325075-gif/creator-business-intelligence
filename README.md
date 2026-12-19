# Creator Business Intelligence｜创作者商业洞察

**V1.2.0** · 以真实证据研究自媒体账号的内容、用户与商业能力。

我们研究一个账号的目的，是理解创作者如何做内容、如何理解用户、如何经营业务，再把具体的商业经验变成可以验证和迁移的方法。它不局限某一个行业，也不会因为一个案例信息不足而编造商业数据。

## 可以做什么

- 输入博主名称：定位身份，寻找可核验的公开资料。
- 输入主页或笔记链接：在有权限且可访问时直接分析可见内容。
- 输入授权的飞书数据、Excel/CSV：按账号分组，每个账号独立生成报告；若有笔记明细，可进一步计算互动与赞藏比。
- 结合自己的受众、产品和运营阶段获得迁移建议；没有账号也可以用来学习商业案例。
- 研究结束后提炼新问题、反例与验证方法。持久技能更新由维护者确认。

## 如何开始（Codex / ChatGPT 桌面端本地技能）

下载发布包或克隆仓库，将完整的 `skills/creator-business-intelligence/` 目录复制到目标项目的 `.agents/skills/`，或个人的 `~/.agents/skills/`（已有同名技能先备份比对，勿盲目覆盖）。打开或重启支持本地 Skill 的客户端，选择 **creator-business-intelligence**；Codex 可输入 `$creator-business-intelligence`，ChatGPT 桌面端用技能选择器（具体入口取决于版本）。安装本身不会自动与用户对话，首次实际调用时才了解使用者背景。

macOS/Linux 示例（在解压或克隆后的仓库根目录运行，目标不存在时）：

    mkdir -p "$HOME/.agents/skills"
    test ! -e "$HOME/.agents/skills/creator-business-intelligence" && cp -R skills/creator-business-intelligence "$HOME/.agents/skills/"

Windows PowerShell（目标不存在时）：

    $dest = Join-Path $HOME ".agents/skills"
    New-Item -ItemType Directory -Force $dest | Out-Null
    if (-not (Test-Path (Join-Path $dest "creator-business-intelligence"))) { Copy-Item -Recurse skills/creator-business-intelligence $dest }

也可以使用支持 GitHub URL 的内置 `skill-installer`，指定本仓库的 `skills/creator-business-intelligence` 路径并确认安装。

本仓库根目录另含 portable `plugin.json`，可作为插件打包与本地测试候选。上传 GitHub 不等于上架 ChatGPT 插件市场；后者需独立的发布身份、平台提交及审核。本版本不绑定任何外部 MCP，不能保证任意网页可访问。

## 用法示例

- “我在小红书看到一个博主，叫某某。帮我研究这个账号最值得学的地方。”
- “这是一个博主主页链接，帮我拆解其近期内容和可见商业路径。”
- “这是我的账号采集表与笔记明细表，请分析第1–5行，分别生成独立案例报告。”
- “我没有自己的账号，但希望通过这个案例理解如何选择一个有真实需求的方向。”

## 本地数据工具

Python 3.9+ 标准库即可运行（不需要安装第三方包，不访问网络）。在技能目录运行：

    python3 scripts/prepare_batch.py --accounts accounts.csv --notes notes.csv --platform 小红书 --start-row 1 --end-row 5 --out private-batch
    python3 scripts/content_metrics.py --self-test

第一个脚本可省略 --notes。账号表与笔记表必须通过稳定ID与平台关联；结果为私人候选分析输入，不是已生成的报告。仅在候选 CSV 的精确数字、日期及内容形式经过检查后使用 content_metrics.py。注意数据不足时不得生成点赞收藏榜、完整运营节奏或营收估算。

详细说明见 [batch.md](skills/creator-business-intelligence/references/batch.md) 与 [metrics.md](skills/creator-business-intelligence/references/metrics.md)。

## 发布质量

- [测试总结](docs/TEST_SUMMARY.md)
- [部署与升级说明](docs/DEPLOYMENT.md)
- [隐私和版权说明](NOTICE.md)

测试：

    python3 -B tests/test_release.py

所有公开测试输入均为模拟数据。真实用户画像、飞书表格、账号案例、报告及工作结果不纳入仓库。

官方参考：[Build skills](https://developers.openai.com/codex/skills) · [Package your plugin](https://developers.openai.com/plugins/build/plugins) · [GitHub 上传本地项目](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)

## 使用及授权

当前保留版权，供查看与学习，未授予再分发或商业使用许可；详见 [NOTICE.md](NOTICE.md)。
