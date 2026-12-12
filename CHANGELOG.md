# 更新记录

## 未发布（下一版）

- `eval/` 评测集：20 例构造样本 + 首轮精确率报告（默认模式拦下 8/12，strict 模式 12/12；红灯精确率 100% / 92.3%）。构造样本，不是真实 PR 的精确率。
- README 的 demo 命令换成 `demo.diff` + `claims.md` 版本，真跑通、真红灯（旧命令在示例目录上什么都查不出）。
- 从 commit message 和 PR 描述里挖完成主张，标 `confidence=low`，只进待确认清单，不直接判红。
- CI 接入示例改为默认带 `strict: "true"`。
- README 顶部加了 30 秒红灯 GIF（内容是真跑的输出）。

## v0.1.0 — 2026-12-06

首版：

- `proofgate check` CLI：Python 3.10+，零第三方依赖，不调模型，不联网。
- 三类确定性检查：`phantom-import`、`mock-masking`、`swallowed-fallback`（最后一条默认只警告，`--strict` 升为红灯）。
- claims 文件 + proof 命令验证；JSON / Markdown 报告；退出码 0 放行 / 1 拦下 / 2 工具自身错误。
- GitHub Action：报告进 job summary 和 artifact。
- `examples/fake-completion-pr` 演示：假完成的支付 PR，退出码 1。
- 21 个单元测试。

已知限制：只查上面三类；import 解析只有 Python；主张得你自己写下来。
