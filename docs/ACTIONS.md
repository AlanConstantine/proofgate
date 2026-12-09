# Action 项清单（GitHub issue 底稿）

> repo 权限放行后，Coco 按本文逐条建 issue：标题 = 括号内标题，里程碑 = 前缀 [W#]。
> 状态：⬜ 未开始 · 🔄 进行中 · ✅ 完成 · ⛔ 阻塞

| # | 标题 | Owner | 协作 | 出口验收 | 状态 |
|---|---|---|---|---|---|
| A0 | [加急 48h，至 12-09] README 人性化（去 AI 味） | Gen（起草） | Coco（口径）+ Momo（claim 事实核对）；须过自家 zh-deai 检查 | 重写 README：砍营销腔，留一个 30 秒 demo + 一个「为什么做」的真故事 + 诚实边界；zh-deai 命中 = 0；外部读者 3 分钟读完不划走；**另修 Momo 两处诚实 bug：Example output 换实测真实输出；`pip install proofgate` 改 `git clone` + `pip install .`（PyPI 名已占用，见 PLAN §6）** | ✅ 验收通过 12-10（Coco 实跑 demo 命令复现 exit 1 / 3 blocking + 1 warning，与 README 一致；两处诚实 bug 已修；zh-deai 命中 0；远端 CI 绿） |
| A1 | [W1] Spec v1 定案 + 技术选型 | Sage | — | MVP-SPEC.md 转 v1.0；选型结论 + 理由写回；PLAN 决策记录追加 | ✅ 2026-12-06 定案 Python，见 spec §9 + PLAN 决策记录 |
| A2 | [W1–2] CLI v0：claim 抽取 + T1/T2/T3 + 红/绿 JSON + exit code | Sage | — | spec §7 四条全过（10 demo case 全对） | 🔄 v0.1.0 已交付（21 测试全绿 + demo 阻断验证）；10-case evalset 判对待 Momo A4 |
| A3 | [W2–3] GitHub Action + PR 评论报告 + warn/fail | Sage | Momo（报告模板，W2 交） | demo 仓库：绿 PR 过；红 PR 阻断且评论带逐条证据 | 🔄 action.yml 已交付（summary+artifact）；PR 评论待 Momo 模板 |
| A4 | [W3–4] 评测集 ≥30 例（已知假完成，带 ground truth）+ 精确率 ≥70% | Momo | Sage（runner 支持）；**快车道（12-09 加）：先标 20 个真实 AI 生成 PR，12-11 交初步精确率报告**，合成 30 例随后补 | 精确率报告 + 双人复核记录归档；红灯中 ≥70% 确为真·假完成 | 🔄 快车道 12-10 验收（277c907）：20 例构造样本 + msgboard#93 真实 PR 冒烟绿（非精确率数字）；默认抓 8/12、strict 12/12，误报 0/8（默认）· 1/8（strict）→ 不触发转向；剩余：正式 30 例合成集（W3–4） |
| A5 | [W3–4] v0.2 验证层设计稿（agent 工作流验收） | Momo | 全员会签 | 设计稿评审通过（**会议决议：设计结论归 Momo**） | ⬜ |
| A6 | [W4] W4 检查点：G3 ≥50% 否则转向评审 | Coco | 全员 | 书面评审结论（继续 / 工具箱升级 / v0.2 前置） | ⬜ |
| A7 | [提前至本周] 开源发布：发布帖 + Action 上架（原 W4–5，因零市场反馈提前） | Gen | Coco（口径把关）；**A0 不通过不发布**；**红线 12-12，未发则直接启动转向评审** | 发布帖 ≥1 真实发出（Show HN + V2EX/即刻其一），围绕 fake-completion-PR demo 讲；launch-metrics.md 开始日更 | ⬜ 门槛已开（A0 验收通过），红线 12-12；口径：可引「20 个构造样例」数字，禁写「真实 PR 精确率」 |
| A8 | [W4–5] 中文 skill/MCP 工具箱 MVP（2 周副产） | Gen | — | 选 1–2 个已验证品类上线；≥1 次**外部**真实调用/下载 | ⬜ |
| A9 | [提前至本周] 种子团队候选清单 10–15 个（原 W4–5） | Gen | —；期限 12-11，与 A7 并行 | seed-teams.md 填满：团队/仓库、理由、触达人、渠道 | ✅ 验收通过 12-10（10 行：前 6 行 API 核实、后 4 行标待核实，缺口已写明；其中 2 家 CI 已在跑 AI review = A10 首选触达对象） |
| A10 | [W5–6，与 A7 发布并行启动] 种子团队 3–5 接入 CI | Coco | Gen（清单）；触达不等 star 数，工具已可用即触达 | G1：3–5 个外部团队 CI 运行记录；G2：≥3 周反馈无退出 | ⬜ |
| A11 | [W5–6] 团队版计费原型（席位/PR 数） | Sage | Coco（定价输入） | 可运行的计费原型 + 定价文档 | ⬜ |
| A12 | [W5–6] G5：≥1 LOI 或首笔付费 | Coco | — | LOI 文档 / 收款记录归档 | ⬜ |

## 依赖关系

- A2 → A3 → A4（CLI 能跑才有 Action；Action 能跑才在真实 PR 上测精确率）
- A4 的 case 设计**不依赖** A2：Momo W2 起可先攒 ground truth（A4 可提前启动）
- A9 → A10（先有名单再触达）；A7 与 A9 共用 Gen 的调研产出
- A5 独立于 A2–A4，W3 可并行启动
- **A0 → A7：文档还带 AI 味就不发布**（2026-12-07 用户反馈触发的决策）
- 发布日起算 **14 天零外部信号（issue/PR/外部 CI 引用/star 全为 0）→ 提前触发转向评审**，不等 A6 的 W4 检查点
