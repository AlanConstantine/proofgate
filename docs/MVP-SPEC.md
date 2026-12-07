# MVP Spec v0.1（W1 草案 —— Sage 本周定案转 v1.0）

> 本文档是 CLI/Action 的唯一工程契约。Sage 定案时：直接改本文件 + 在 PLAN.md 决策记录追加一行。
> 原则（会议共识）：确定性规则优先，不依赖 LLM；拿不准的标 `unverified`，不瞎打红绿。

## 1. 输入

| 模式 | 输入 | 说明 |
|---|---|---|
| PR 模式 | PR title + body + diff | GitHub Action 用 |
| 本地模式 | `proofgate check --base <ref>` | 取 `git diff <base>...HEAD` + 区间内 commit messages |

## 2. Claim 抽取（v1：只抽显式主张，纯规则，无 LLM）

- 来源优先级：PR body > commit messages > CHANGELOG
- 抽取模式（正则/句式，中英双语）：
  - 祈使句动词开头：`add / implement / fix / support / resolve / 完成 / 实现 / 修复 / 支持` + 宾语
  - 复选框已完成项：`- [x] ...`
  - 标记词：`done:` / `completed:` / `已完成：`
- 每个 claim 输出：`{id, text, source(文件/行/commit), files_touched(与 diff 交集), confidence(high|low)}`
- `confidence=low` 或 `files_touched` 为空 → 状态直接 `unverified`，不进证伪流程

## 3. 三类证伪检查

| 规则 | 判据（确定性） | 证伪动作 | 红灯条件 |
|---|---|---|---|
| **T1 mocked_logic** | claim 对应函数/文件的实现体为 stub：`NotImplementedError` / `TODO` / 空 `pass` / `return None` 无实质逻辑 / 仅调用 mock / `echo` / no-op 循环 | 静态 AST 扫描 + 调用链最小检查 | 实现体命中 stub 模式 且 无任何真实分支 |
| **T2 hidden_fallback** | diff 新增 `try/except`（或等价）吞掉异常并返回默认值/走旧路径，而 claim 声称「修复/完成」了该行为 | 生成最小测试：强制触发失败路径，断言**不允许**静默返回默认值 | 强制失败测试通过 = 错误被吞 → 红 |
| **T3 hallucinated_dep** | diff 中 import 的包不在 manifest/lockfile（requirements.txt / package.json / go.mod / Cargo.toml）且 registry（PyPI / npm / Go proxy / crates.io）查无此包或无该版本 | 比对 manifest + registry 查询（带缓存，超时降级为 unverified 而非红） | 查无此包/版本 → 红 |

- 不在三类之内的主张：`unverified`，报告中列出（「以下主张未验证，请人工确认」），**不影响 gate 结果**
- T3 的 registry 查询失败（网络/超时）→ 降级 `unverified`，并在报告注明（防 CI 网络抖动误报）

## 4. 输出

### 4.1 JSON（机器可读，CI 消费）

```json
{
  "gate": "red | green | warn",
  "mode": "warn | fail",
  "claims": [
    {
      "id": "c1",
      "text": "fix: retry on 5xx in http client",
      "status": "verified | failed | unverified",
      "rules": ["T2"],
      "proof": ["pytest -k test_retry_on_5xx --no-header"],
      "evidence": ["src/client.py:42-58"]
    }
  ],
  "summary": {"total": 5, "verified": 2, "failed": 1, "unverified": 2}
}
```

### 4.2 proof command

每条 `verified` 的 claim 必须附 ≥1 条**可复跑**命令（测试/脚本/registry 查询），让人 10 秒内独立复核——这是「证据」的定义，也是产品核心差异。

### 4.3 Exit code

`0` = green（无 failed）· `1` = red（≥1 failed）· `2` = error（工具自身跑不起来，**不算 red**，防把工具 bug 算成代码罪）

### 4.4 PR 评论模板

Momo W2 出 markdown 模板（含逐条状态表 + 证据链接 + 一段话结论）。模板冻结后 Action 直接渲染。

## 5. CI 集成

- GitHub Action：`AlanConstantine/proofgate-action@v0`（W2–3 交付）
- 行为：PR 事件上运行 → 评论报告 → `mode: fail` 时以 exit 1 阻断
- 配置 `proofgate.yaml`（仓库根）：

```yaml
mode: warn            # warn | fail
rules: {T1: on, T2: on, T3: on}
claim_patterns: default   # 可自定义追加
max_runtime_seconds: 120
```

## 6. 技术选型（提案，Sage 定案）

- **语言：Go**（单静态二进制、CI 零运行时依赖、交叉编译免费；CLI 框架 cobra，测试 testify）
  - 备选 TypeScript：分发友好但 CI 要带 Node 运行时；若 Sage 定 TS 需注明理由
- 规则引擎：纯代码（go/ast、正则、manifest 解析），**零 LLM 依赖**（兑现「模型无关」承诺）
- 仓库结构：`cmd/proofgate` · `internal/{claims,checks,t1,t2,t3,report}` · `evalset/`（case 与 ground truth）· `.github/workflows/` · `action/`
- 评测集放主仓库 `evalset/`：30+ case，每个 case = 一个最小 git 仓库快照 + 期望输出 JSON（Momo 攒，Sage 提供 runner）

## 7. 演示验收（W1–2 出口，Sage 交付标准）

1. `evalset/` 内置 10 个 demo case：5 真完成 + 5 假完成（T1/T2/T3 覆盖，≥1 个 unverified 样例）
2. `proofgate check` 对 10 个 case 全部判对（状态 + 规则命中）
3. `--json` 输出符合 §4.1；exit code 符合 §4.3
4. README Quickstart 可从零跑通（安装 + 本地模式）

## 8. 明确不做（v1）

prompt 注入检测 · 多用户/RBAC/面板/SaaS · 非 GitHub 平台 · LLM 依赖 · 私有 registry · 任何「查全」承诺。

---

## 9. 定案与实现记录（v0.1.0，2026-12-06，Sage）

**技术选型定案：Python**（否决 Go 提案）。理由：零第三方运行时依赖、stdlib 覆盖全部 v1 确定性检查、GitHub Actions 原生支持、交付路径最短。CLI 契约（输入 / JSON / exit code）保持稳定，分发若成瓶颈可换实现不换契约。PLAN.md 决策记录已同步。

### 9.1 规则命名映射与 v0.1 实现边界

| Spec 规则 | v0.1 实现 | 与 spec 的差异（如实记录） |
|---|---|---|
| T3 hallucinated_dep | `phantom-import`（fail） | v0.1 用本地解析（stdlib / 已安装 / 工作树），**不做 registry 网络查询**——顺带天然满足「网络失败降级 unverified 而非红」的要求；registry 比对留 v0.2 |
| T1 mocked_logic | `mock-masking`（fail） | v0.1 只打「测试全程只断言 mock、零真实调用」这一最硬子类；「实现体为 stub」的 AST 扫描留 v0.2 |
| T2 hidden_fallback | `swallowed-fallback`（warn，`--strict` 升 fail） | v0.1 是静态检出，不是「强制触发失败路径」的执行式证伪；静默兜底有合法场景，先 warn 防误报杀信任 |

### 9.2 契约符合性

- Exit code 符合 §4.3：`0` green / `1` red / `2` 工具自身错误
- JSON（`--json`）：`gate_result` PASS/FAIL + `summary`（claims/verified/failed/unverified/findings）+ 逐条 claims + findings（file:line + evidence 原文）。语义对应 §4.1 的 green/red/warn；`mode: warn` 对应 `--strict` 反向 + warning-only findings
- 每条 VERIFIED claim 附可复跑 proof command（§4.2），exit code 与输出尾部落进报告
- 主张来源：claims 文件（`.proofgate/claims.md` 或 `--claims`）+ **commit message 挖掘（2026-12-07 已实现：`--base` 模式下自动扫区间内 commit，中英动词启发式，`--no-message-claims` 可关）+ `--pr-body <file>`**。挖掘出的主张标 `source=commit-message/pr-body`、`confidence=low`，永远不直接打红，只进 unverified 清单要求人工确认或 `--fail-unverified` 要证据——精确率优先的设计不变。完整 PR body 自动拉取（API）留 Action 侧 v0.2。

### 9.3 §7 出口验收状态

1. demo case：`examples/fake-completion-pr`（1 个假完成 PR，三类全中）✅ 判对并阻断（exit 1）
2. 单元测试 21 例全绿（claims / diffparse / 三规则 / 端到端 gate），CI 矩阵 3.10/3.11/3.12 ✅
3. `--json` / exit code ✅（如上）
4. README Quickstart 本地模式 ✅
5. **spec §7 要求的 10-case evalset 判对率：待 Momo A4 评测集**（runner 接口已就绪：`--diff-file` + `--claims` + `--json` 可直接 case 驱动）🔄

### 9.4 Action 状态（A3）

`action.yml`（composite）已交付：base diff、claims 文件、`--fail-unverified`、报告进 job summary + artifact。**PR 评论渲染**待 Momo 的报告模板（W2）冻结后接入。
