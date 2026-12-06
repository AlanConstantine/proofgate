# Contributing

proofgate 欢迎外部贡献——外部 PR 本身是产品北极星指标之一（G4）。

## 流程

1. **Issue 先行**：新功能/规则改动先开 issue 讨论；修 bug 可直接 PR
2. **PR 要过自己**：本仓库用 proofgate 自身闸门 dogfood（W3 起强制，warn → fail 渐进）
3. 规则实现必须在 `evalset/` 加 case（真完成 + 假完成成对出现），精确率是主指标，宁可少报不可乱报

## 目录约定（W1–2 起生效）

```
cmd/proofgate      # CLI 入口
internal/claims    # 主张抽取
internal/checks    # T1/T2/T3 规则引擎
internal/report    # JSON / PR 评论渲染
evalset/           # 评测 case（最小 git 仓库快照 + 期望输出）
action/            # GitHub Action
```

## 路线图与边界

见 [PLAN.md](PLAN.md)（目标/节点/分工）与 [docs/MVP-SPEC.md](docs/MVP-SPEC.md)。
v1 明确不做：注入检测、多用户、面板、SaaS、非 GitHub 平台、LLM 依赖。
