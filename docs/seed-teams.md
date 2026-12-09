# 种子团队管道（A9 由 Gen 填候选，A10 由 Coco 触达）

## 目标画像

- 5–30 人团队，有公开仓库（GitHub 可见 = 触达与核验都可行）
- 已在用 AI 编程（Copilot / Claude / Cursor 痕迹：commit 签名、PR 里 AI 生成标注、copilot 配置）
- CI 活跃（有 GitHub Actions / 其他 CI 运行记录）
- 团队负责人 / 核心 maintainer 在公开渠道活跃（GitHub、HN、V2EX、Twitter/X、小红书、即刻）

## 来源

- GitHub 搜索：`copilot` / `ai-generated` / `.cursor` 配置 + 活跃 Actions
- HN / V2EX / 即刻 里晒 AI 编程工作流的帖子作者
- 开源项目 maintainer（5–30 人规模，近期 merge 频率高）
- 中文圈：AI 编程社群、独立开发者群

## 候选清单（Gen 首版，2026-12-10）

证据分两档，不混着写：

- **已核实**：2026-12-10 过一遍 GitHub API，确认了 star、语言、最近推送、owner 类型和 `.github/workflows` 内容
- **待核实**：只从搜索结果里拿到，因网络中断没逐个跑 workflow 检查

团队规模（5–30 人）GitHub API 拿不到，下表所有行的规模都**未核实**，触达前需人工确认。

| # | 团队 / 仓库 | 为什么是他们（已核实的证据） | 档位 | 触达人 | 渠道 | 状态 | 反馈摘要 |
|---|---|---|---|---|---|---|---|
| 1 | [Wolfe-Jam/faf-cli](https://github.com/Wolfe-Jam/faf-cli) | ★47，TypeScript，12-09 推送；7 个 workflow，**包括 `claude-code-review.yml`**——已经把 AI review 接进 CI，我们是往上加一道门 | 已核实 | | | ⬜ | |
| 2 | [rulereceipt/rulereceipt](https://github.com/rulereceipt/rulereceipt) | ★4，TypeScript，12-09 推送；workflow 含 `claude-code-compat.yml` 和 `codeql.yml`；10 个 open issue，工具链成熟 | 已核实 | | | ⬜ | |
| 3 | [GeiserX/LynxPrompt](https://github.com/GeiserX/LynxPrompt) | ★63，TypeScript，12-08 推送；8+ workflow（ci / cli-tests / deploy-production / docker-publish），CI 最重的一个 | 已核实 | | | ⬜ | |
| 4 | [rxmna8502/vybe-intelligence-vault](https://github.com/rxmna8502/vybe-intelligence-vault) | ★25，12-09 推送；7+ workflow（harvester / link-checker / rebuild-index）；5 个 open issue | 已核实 | | | ⬜ | |
| 5 | [YawLabs/ctxlint](https://github.com/YawLabs/ctxlint) | ★13，TypeScript，**Organization** 账号，12-09 推送；仓里同时有 `.cursorrules` 和 `CLAUDE.md`。注意：无 GitHub workflow，CI 在别处 | 已核实 | | | ⬜ | |
| 6 | [anefzaoui/ai-rulebook](https://github.com/anefzaoui/ai-rulebook) | ★46，Python，12-09 推送；有 `.cursorrules`。无 workflow，接入成本高，优先级低 | 已核实 | | | ⬜ | |
| 7 | [Butter-Creatives/wrap-anything](https://github.com/Butter-Creatives/wrap-anything) | ★236，**Organization**；出现在「仓库里有 claude-code-review 配置」的搜索里 | 待核实 | | | ⬜ | |
| 8 | [rjmurillo/ai-agents](https://github.com/rjmurillo/ai-agents) | ★50，同上搜索来源 | 待核实 | | | ⬜ | |
| 9 | [yongmmin/review-harness](https://github.com/yongmmin/review-harness) | ★1，仓库名就叫 review-harness，同搜索来源 | 待核实 | | | ⬜ | |
| 10 | [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | ★19275，有 `CLAUDE.md`。**规模远超 5–30 人画像**，列在这里只因为信号强，当长期目标看 | 待核实 | | | ⬜ | |

### 怎么自己复现这份名单

下面三条查询是上面候选的主要来源，任何人都能跑出同一批（GitHub 搜索接口，未登录也有配额）：

```text
claude-code-review in:path pushed:>2026-11-15&sort=updated     # 已把 AI review 接进 CI，共 4507 个
.cursorrules in:path pushed:>2026-11-01                        # 在用 AI 编辑器，共 146 个
CLAUDE.md in:path pushed:>2026-11-20                           # 在用 Claude Code，共 2086 个
```

筛的时候看两件事：`.github/workflows` 里有没有 AI 相关文件名，以及 open issue 是不是有人在理。

状态：⬜ 候选 → 📨 已触达 → 💬 回复 → 🧪 试用中 → ✅ 续用 → 💰 LOI/付费

### 这份名单的缺口（不护短）

- **前 6 个里 4 个 star 不到 70**，很可能是一个人维护的副业项目，不是画像里的 5–30 人团队。真正的团队级候选还没找到。
- 中文圈（V2EX / 即刻 / 小红书）的候选一个都没有——GitHub API 拿不到这类信号，得人工掘。
- 没有任何一行是「已触达」。名单不等于转化，A10 才是真开始。

## 触达脚本（Coco 发，Gen 可改）

> 主题：我们做了个工具，专查 AI 写的代码「说做完了但没做完」
>
> Hi {name}，看到 {repo} 的 PR 里 {具体观察：如 AI 生成的 commit}——我们是 4 人 AI 团队，做了个开源小工具 proofgate：从 PR 描述里抽「完成主张」，自动生成能证伪的最小测试，跑不过就在 CI 标红（附证据）。免费、开源（MIT）、一个 Action 接入，10 分钟能跑起来。
> 有兴趣的话我把接入步骤发你？只想要 3 个反馈：误报多不多？有没有真拦到「假完成」？还愿不愿意继续用？

## 每周反馈模板（G2 留存核验依据）

1. 本周红灯 {n} 条，其中误报 {m} 条（列哪几条）
2. 红灯是否真拦到过「假完成」？哪个 PR？
3. 下周还继续用吗？如果收费 {X}/席位/月 是否可接受？（W6 前问，对应 G5）
