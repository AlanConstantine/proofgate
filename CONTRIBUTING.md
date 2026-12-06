# Contributing

proofgate 欢迎外部贡献——外部 PR 本身是产品北极星指标之一（G4）。

## 流程

1. **Issue 先行**：新功能/规则改动先开 issue 讨论；修 bug 可直接 PR
2. **PR 要过自己**：本仓库用 proofgate 自身闸门 dogfood（W3 起强制，warn → fail 渐进）
3. 规则实现必须在 `evalset/` 加 case（真完成 + 假完成成对出现），精确率是主指标，宁可少报不可乱报

## 目录约定（2026-12-06 定案：Python 实现，见 docs/MVP-SPEC.md §9）

```
proofgate/           # Python 包（零第三方依赖，Python >= 3.10）
  claims.py          # 主张抽取（复选框 + proof 后缀）
  diffparse.py       # unified diff 解析
  checks.py          # 证伪规则引擎（phantom-import / mock-masking / swallowed-fallback）
  runner.py          # proof command 执行
  gate.py            # 编排 + JSON/Markdown 报告
  cli.py             # proofgate check 入口
 tests/               # 单元测试（unittest，CI 跑 3.10/3.11/3.12）
 examples/            # demo case（含一个被拦下的假完成 PR）
 action.yml           # GitHub Action（composite）
 .github/workflows/   # tests + dogfood 自身闸门
```

## 路线图与边界

见 [PLAN.md](PLAN.md)（目标/节点/分工）与 [docs/MVP-SPEC.md](docs/MVP-SPEC.md)。
v1 明确不做：注入检测、多用户、面板、SaaS、非 GitHub 平台、LLM 依赖。
