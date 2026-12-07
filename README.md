# ProofGate

**Ship AI code only when its claims come with evidence.**
给 AI 改动的每个「完成主张」出具可执行的证据，接进 CI 当硬闸门。

> 状态：**v0.1.0 已交付** — CLI + 三类证伪检查 + proof runner + GitHub Action。
> 项目目标 / 北极星指标 / 6 周节点 / 分工：[PLAN.md](PLAN.md) · 工程契约：[docs/MVP-SPEC.md](docs/MVP-SPEC.md) · Action 清单：[docs/ACTIONS.md](docs/ACTIONS.md)

> **Boundary, first line, on purpose:** v0.1 checks *explicit claims* (checked boxes, plus completion verbs mined from commit messages and PR body text) and three known fake-completion patterns. It does **not** claim to catch everything an AI change got wrong. A gate that overreaches and cries wolf is worse than no gate — every check here is deterministic, and every red comes with reproducible evidence.

**Does this diff prove what the PR claims it did?**

AI coding assistants write fast; the bottleneck moved to *verification*. Survey data (Stack Overflow 2025, n≈49,000): 80% of developers use AI tools, but trust in their accuracy fell from 40% → 29%, and 66% say fixing "almost right" AI code takes **more** time than before. Review bots give suggestions. ProofGate gives **evidence**: for each claimed completion, a command that passes or fails, for real.

## What it does

1. **Extract completion claims** — checked boxes (`- [x] ...`) from your PR description or `.proofgate/claims.md`, plus completion verbs mined from commit messages and (optionally) PR body text. Mined claims never turn a gate red on their own; they surface as *unverified, show me the evidence*. Each explicit claim can carry a proof command: `- [x] Add retry -> proof: pytest tests/test_http.py -q`.
2. **Run falsifying static checks** on the diff — the three classic "AI said done, reality says no" patterns:

| Check | Pattern | Severity |
|---|---|---|
| `phantom-import` | code imports a package that doesn't exist / isn't installed (hallucinated dependency) | ❌ blocking |
| `mock-masking` | a test asserts only against mocks/stubs and never exercises real code | ❌ blocking |
| `swallowed-fallback` | `except: pass` / `except: return None` hiding failures | ⚠️ warning (`--strict` → blocking) |

3. **Run proof commands for real** and record exit codes.
4. **Emit a report** (Markdown + JSON, per-claim status, exact file:line evidence) and **exit non-zero** to block CI.

What it is not: an LLM reviewer, a style linter, a security scanner. No model calls, no network, no telemetry — zero runtime dependencies, Python ≥ 3.10 (3.9 is EOL).

## Quickstart

```bash
pip install proofgate

# in a git repo, on a PR branch:
proofgate check --base origin/main \
  --claims .proofgate/claims.md \
  --fail-unverified \
  --json proofgate-report.json --md proofgate-report.md
```

Exit code `0` = gate passed, `1` = blocked, `2` = proofgate could not run.

### Claims file

```markdown
## What this PR does
- [x] Add retry to the HTTP client -> proof: pytest tests/test_http.py -q
- [x] Fix parse crash on empty input
- [ ] Streaming upload (not done yet — stays unchecked, not a claim)
```

Unchecked boxes are never claims. A checked box **without** a proof command is `UNVERIFIED` — with `--fail-unverified` that blocks the PR until evidence exists. That is the point: *no evidence, no merge*.

### GitHub Action

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
- uses: AlanConstantine/proofgate@v0.1.0
  with:
    base: ${{ github.event.pull_request.base.sha }}
    fail-unverified: "true"
```

The report is appended to the job summary and uploaded as an artifact. This repo dogfoods it: [.github/workflows/proofgate.yml](.github/workflows/proofgate.yml).

## Example output

```
# ProofGate report — ❌ FAIL

Claims: **2** (verified 1 / failed 0 / unverified 1) · findings: **1 blocking**, 0 warning

## Claims
| # | Claim | Proof command | Status |
|---|-------|---------------|--------|
| 1 | Add hello module | `python3 -c "import hello; ..."` | ✅ |
| 2 | add utils | — | ⚠️ no proof |

## ❌ Blocking findings
- **phantom-import** `src/pay.py:1` — import of `stripe_plus_ultra` does not resolve ...
```

See [examples/](examples/) for a full fake-completion PR that ProofGate catches.

## Honest limitations (v0.1)

- **Python import resolution only.** `phantom-import` resolves Python top-level packages (stdlib / installed / working tree). JS/TS and other ecosystems are not checked yet — they are on the roadmap, not silently skipped in your report.
- **`mock-masking` is a heuristic.** It flags test functions that set up mocks and contain zero real calls. Genuinely weird tests can slip through; the check is conservative on purpose.
- **`swallowed-fallback` warns, not blocks**, because some swallow-and-default patterns are legitimate. Escalate with `--strict`.
- **Claims are self-reported.** ProofGate verifies claims you write down; it does not infer what the PR "meant" to do. LLM-assisted claim extraction is a planned v0.2 feature (owner: verification-layer design track).
- False positives are the failure mode we care most about. The public eval set (a corpus of known-fake-completion PRs) and a precision target (≥70% of red lights confirmed as real fake completions before we call the gate "trustworthy") are tracked in [PLAN.md](PLAN.md) and [docs/ACTIONS.md](docs/ACTIONS.md).

## Roadmap

See [PLAN.md](PLAN.md) for the 6-week plan, north-star metrics, owners, and the acceptance bar this project must clear to stay alive (external seed teams, not vibes).

## License

MIT — the core checker stays open source, permanently. Hosted/team features (org policy packs, dashboards, SSO) may become commercial later; the boundary is decided and documented in [PLAN.md](PLAN.md) §2 before any code is split.