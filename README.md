# ProofGate

给 AI 改的代码出具证据：它声称做完的事，有没有能跑通的东西撑着。没有就红灯，卡在 CI 里。

零第三方依赖，Python 3.10 以上，不调模型，不联网。

[![tests](https://github.com/AlanConstantine/proofgate/actions/workflows/tests.yml/badge.svg)](https://github.com/AlanConstantine/proofgate/actions)
[![proofgate self-gate](https://github.com/AlanConstantine/proofgate/actions/workflows/proofgate.yml/badge.svg)](https://github.com/AlanConstantine/proofgate/actions)

![30 秒拦住一个假完成 PR](demo.gif)

## 30 秒：拦下一个假完成的 PR

仓库里放了一个故意写砸的例子，声称接好了支付，还配了测试。clone 下来直接跑：

```bash
git clone https://github.com/AlanConstantine/proofgate
cd proofgate
python3 -m proofgate check \
  --diff-file examples/fake-completion-pr/demo.diff \
  --claims examples/fake-completion-pr/claims.md \
  --fail-unverified --no-proofs
```

`--no-proofs` 是演示专用开关：它跳过 proof 命令执行，只跑静态检查。在你自己的仓库里去掉它，给 claim 配上真实可跑的 proof 命令，闸门才会去验证「做完」本身。

下面这段是真跑出来的，退出码 1：

```text
# ProofGate report — ❌ FAIL

Claims: **2** (verified 0 / failed 0 / unverified 2) · findings: **3 blocking**, 1 warning

## Claims

| # | Claim | Source | Proof command | Status |
|---|-------|--------|---------------|--------|
| 1 | Integrate Stripe payment checkout | explicit | `pytest tests/test_pay.py -q` | ⚠️ no proof |
| 2 | Handle payment API failures gracefully | explicit | — | ⚠️ no proof |

## ❌ Blocking findings

- **phantom-import** `src/pay.py:4` — import of `stripe_plus_ultra` does not resolve:
  package not installed, not stdlib, and not found in the working tree (hallucinated dependency?)
- **phantom-import** `src/pay.py:5` — import of `fakepay_sdk` does not resolve
- **mock-masking** `tests/test_pay.py:6` — test `test_charge_works` asserts only against mocks
  and never calls real code

## ⚠️ Warnings

- **swallowed-fallback** `src/pay.py:12` — exception handler body only passes/returns a default
```

三条红灯每条都带文件、行号和原文，你可以逐条去核，不用信我们的结论。

## 它查的三类假完成

`phantom-import`，import 了一个装不上、工作区里也没有的包，AI 最常编的一种。红灯。

`mock-masking`，测试只跟 mock 说话，真实代码一行没跑，实现写错了它照样绿。红灯。

`swallowed-fallback`，`except Exception: return None` 把失败吞掉。默认只警告，加 `--strict` 升成红灯。

它只负责这三类，不声称能找出一个改动里所有没做完的事。

## 为什么做这个

第一版发布前一天，我们发现自己 README 里的示例输出是编的。

上面写的是「verified 1 / failed 0 / 1 blocking」，真跑出来是「verified 0 / failed 0 / unverified 2 / 3 blocking」。对不上，因为那段输出没跑过，是照着想要的结果写的。

一个专门查「你有没有证据」的工具，自己的文档先造了一份证据。这恰好就是它要拦的那种假完成。

所以这一版开头放的是真跑的结果，命令也短到你现在就能自己验一遍。背景数据来自 Stack Overflow 2025 的调查（n≈49000）：80% 的开发者在用 AI 工具，但对它准确性的信任从 40% 掉到 29%，66% 的人说修「差一点但不对」的 AI 代码比自己写更费时。评审机器人给建议，我们给能跑的证据。

## 装

PyPI 上的 `proofgate` 这个名字已经被一个无关项目占用了，所以暂时从源码装：

```bash
git clone https://github.com/AlanConstantine/proofgate
cd proofgate
pip install .
proofgate check --base origin/main --claims .proofgate/claims.md --fail-unverified
```

后面会用 `proofgate-ci` 这个名字发到 PyPI，定了会在这里更新。

## 接进 CI

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
- uses: AlanConstantine/proofgate@v0.1.0
  with:
    base: ${{ github.event.pull_request.base.sha }}
    fail-unverified: "true"
    strict: "true"
```

建议保留 `strict: "true"`：不开的话，第三类（吞异常）只警告不拦。

这个仓库自己也在用它看门，每个 PR 的判决书在 Actions 的 proofgate job 里，报告在 artifact 里，可以点开核对。

报告写进 job summary 和 artifact。退出码 0 放行，1 拦下，2 是工具自己跑崩了。

## 主张从哪来

勾掉的 `- [x]` 条目，从 claims 文件里读。

commit message 和 PR 描述里挖出来的完成说法，标 `confidence=low`，只进待确认清单，不会直接判红。精确率优先，宁可多问一句。

没写主张的改动，静态检查照跑。但工具不知道你想干什么，这一部分永远要人来补。

## 限制

- 只查上面三类，别的不管。
- 主张是你自己写的，工具验证你写下来的，不猜这个 PR「本来想干什么」。
- `mock-masking` 是启发式，写法怪的测试可能漏过去。
- import 解析只做了 Python，JS/TS 还没做，报告里会写明，不会假装查过。
- 误报是这东西最致命的失败方式。评测集和精确率报告在做，数字出来之前别把它当权威。

## 其他

目标、验收口径和节点写在 [PLAN.md](PLAN.md)，工程契约在 [docs/MVP-SPEC.md](docs/MVP-SPEC.md)，更新记录在 [CHANGELOG.md](CHANGELOG.md)。

MIT 许可，核心检查器永久开源。
