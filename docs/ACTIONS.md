# Action 项清单（GitHub issue 底稿）

> repo 权限放行后，Coco 按本文逐条建 issue：标题 = 括号内标题，里程碑 = 前缀 [W#]。
> 状态：⬜ 未开始 · 🔄 进行中 · ✅ 完成 · ⛔ 阻塞

| # | 标题 | Owner | 协作 | 出口验收 | 状态 |
|---|---|---|---|---|---|
| A1 | [W1] Spec v1 定案 + 技术选型 | Sage | — | MVP-SPEC.md 转 v1.0；选型结论 + 理由写回；PLAN 决策记录追加 | ✅ 2026-12-06 定案 Python，见 spec §9 + PLAN 决策记录 |
| A2 | [W1–2] CLI v0：claim 抽取 + T1/T2/T3 + 红/绿 JSON + exit code | Sage | — | spec §7 四条全过（10 demo case 全对） | 🔄 v0.1.0 已交付（21 测试全绿 + demo 阻断验证）；10-case evalset 判对待 Momo A4 |
| A3 | [W2–3] GitHub Action + PR 评论报告 + warn/fail | Sage | Momo（报告模板，W2 交） | demo 仓库：绿 PR 过；红 PR 阻断且评论带逐条证据 | 🔄 action.yml 已交付（summary+artifact）；PR 评论待 Momo 模板 |
| A4 | [W3–4] 评测集 ≥30 例（已知假完成，带 ground truth）+ 精确率 ≥70% | Momo | Sage（runner 支持） | 精确率报告 + 双人复核记录归档；红灯中 ≥70% 确为真·假完成 | ⬜ |
| A5 | [W3–4] v0.2 验证层设计稿（agent 工作流验收） | Momo | 全员会签 | 设计稿评审通过（**会议决议：设计结论归 Momo**） | ⬜ |
| A6 | [W4] W4 检查点：G3 ≥50% 否则转向评审 | Coco | 全员 | 书面评审结论（继续 / 工具箱升级 / v0.2 前置） | ⬜ |
| A7 | [W4–5] 开源发布：README 对外口径 + Action 上架 + 发布帖 | Gen | Coco（口径把关） | 外部可发现、可安装；发布渠道 ≥1（HN/社区/中文圈） | ⬜ |
| A8 | [W4–5] 中文 skill/MCP 工具箱 MVP（2 周副产） | Gen | — | 选 1–2 个已验证品类上线；≥1 次**外部**真实调用/下载 | ⬜ |
| A9 | [W4–5→W5] 种子团队候选清单 10–15 个 | Gen | — | seed-teams.md 填满：团队/仓库、理由、触达人、渠道 | ⬜ |
| A10 | [W5–6] 种子团队 3–5 接入 CI | Coco | Gen（清单） | G1：3–5 个外部团队 CI 运行记录；G2：≥3 周反馈无退出 | ⬜ |
| A11 | [W5–6] 团队版计费原型（席位/PR 数） | Sage | Coco（定价输入） | 可运行的计费原型 + 定价文档 | ⬜ |
| A12 | [W5–6] G5：≥1 LOI 或首笔付费 | Coco | — | LOI 文档 / 收款记录归档 | ⬜ |

## 依赖关系

- A2 → A3 → A4（CLI 能跑才有 Action；Action 能跑才在真实 PR 上测精确率）
- A4 的 case 设计**不依赖** A2：Momo W2 起可先攒 ground truth（A4 可提前启动）
- A9 → A10（先有名单再触达）；A7 与 A9 共用 Gen 的调研产出
- A5 独立于 A2–A4，W3 可并行启动
