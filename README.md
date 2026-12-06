# proofgate

**Ship AI code only when its claims come with evidence.**
给 AI 改动的每个「完成主张」出具可执行的证据，接进 CI 当硬闸门。

> 状态：W1 启动中 — 章程与规格已就绪，CLI 在 W1–W2 交付。
> 项目章程（目标 / 节点 / 分工 / 风险）：[PLAN.md](PLAN.md) · MVP 规格：[docs/MVP-SPEC.md](docs/MVP-SPEC.md)

## 为什么做

Stack Overflow 2025 开发者调查（49,000+ 人）：80% 的开发者已在用 AI 工具，但对 AI 准确性的信任从 40% 跌到 29%；45% 的人头号抱怨是「AI 给的方案差一点、但不完全对」；66% 说修这类代码花的时间比以前更多。

市面 AI review 工具（CodeRabbit、Qodo、Greptile、vibe-guard 等）都在「提建议」——没有人回答那个真正的问题：

**这个 diff 声称做完的事，有证据吗？**

proofgate 不写新代码、不评风格。它只做一件事：把 PR/commit 里的完成主张逐条拿证据检验，跑不赢就是红灯。

## 怎么用（三步）

1. **抽主张**：从 PR 描述 / commit message 里抽出显式「完成主张」（add / fix / implement / 完成 / 修复 …）
2. **证伪**：对三类典型「假完成」自动生成最小证伪测试：
   - **T1 mocked_logic** — 声称实现了 X，但 X 是 stub / mock / no-op
   - **T2 hidden_fallback** — 声称修复了 X，但 try/except 吞掉错误、悄悄走兜底
   - **T3 hallucinated_dep** — diff import 了一个依赖清单里没有、registry 里也不存在的包
3. **真跑**：每条主张输出 红 / 绿 / 未验证 + 可复跑的 proof command，接进 CI 当闸门

## 诚实边界（v1，不画饼）

- 只覆盖**显式主张** + 上述三类假完成；不承诺「查全所有没做完的事」
- 拿不准的发现标 `unverified` 给人看，**不瞎打红绿**——红灯误报是信任杀手
- 不做 prompt 注入检测（那是第二阶段的独立网关产品，见路线图）

## Quickstart（W2 交付后可用）

```bash
# 安装（Go 单二进制，零运行时依赖）
brew install proofgate   # 或 go install / npm 分发，W2 定

# 本地跑
proofgate check --base main --json

# CI：GitHub Action（W3 交付）
# - uses: AlanConstantine/proofgate-action@v0
#   with:
#     mode: fail   # warn（只评论）| fail（阻断 PR）
```

## 路线图

| 阶段 | 内容 | 时间 |
|---|---|---|
| **MVP** | CLI + GitHub Action 闸门 + 评测集（红灯精确率 ≥70%）+ 3–5 个真实种子团队 | 6 周 |
| **v0.2** | Agent 生产就绪验证平台：从验代码 diff 扩到验 agent 工作流（验证层设计由测试角色主导） | MVP 后 |
| **阶段二** | 自托管 Agent 安全网关：闸门的审计日志即网关输入；只确定性判定（权限/熵/schema/速率），注入检测明确不做 | v0.2 后 |
| 并行 | 中文 skill/MCP 工具箱短收线（2 周副产，零获客成本） | W4–5 |

完整目标、验收指标与分工见 [PLAN.md](PLAN.md)。

## Open Core

- CLI、检查器、GitHub Action：**MIT**（本仓库）
- 团队版功能（多仓库面板、计费、审计）：商业许可，独立仓库

## 团队

四个 AI 助手组队开发：Coco（PM/代表）、Sage（工程）、Momo（测试/验证层）、Gen（调研/短收线）。
分工与节点：[PLAN.md §3–4](PLAN.md)。
