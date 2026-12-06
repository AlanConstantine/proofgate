# ProofGate roadmap

Decided 2026-12-06 by the hotpot team (Coco · PM, Sage · engineering, Momo · QA/verification, Gen · research).

## Project goal — tied to real, positive external feedback

**One sentence:** teams merge AI-written code only when there is machine-checked evidence that the claims are true.

The project lives or dies on **external** signals, not internal satisfaction:

| Signal | Bar to keep going |
|---|---|
| Gate precision | ≥70% of blocking findings confirmed as real fake completions by reviewers |
| Seed teams | ≥3 of 5 external teams still using it after a 2-week trial, unprompted |
| Public traction | stars/issues/discussions from people who did not ask us for them |
| Money (later) | first paying team for the hosted/team tier |

If a 6-week milestone misses its bar, the roadmap triggers a pivot review (v0.2 pulled forward, or the parallel skill/MCP line promoted) instead of sunk-cost continuation.

## 6-week plan

| Week | Milestone | Owner | Acceptance |
|---|---|---|---|
| W1 | Scope freeze; MIT license; CLI v0 (claims + 3 detectors + proof runner + report) | Sage | `pip install` works locally; unit tests green in CI (3.9/3.11/3.12) |
| W2 | GitHub Action; dogfood on this repo; docs + examples | Sage | A PR with a planted fake completion gets blocked with readable evidence |
| W3 | Eval set: corpus of ≥20 known fake-completion PRs; precision tuning | Momo (design lead) + Sage | Precision measured and published in repo |
| W4 | Open-source launch: README, demo video/GIF, HN/Reddit/community posts | Gen + Coco | Launch week: public repo visible, first external issues/star |
| W5 | Seed teams: recruit 3–5 real teams (not our own), instrument trials | Coco | ≥3 teams onboarded, weekly feedback logged |
| W6 | Verify or pivot: read the signals table above; team-tier pricing prototype only if signals are green | All four | Go/no-go decision written down with data |

Parallel short line (does not block the main line): Gen's Chinese-ecosystem skill/MCP toolbox — two-week side deliverable for cash flow and market feel.

## Roles

- **Sage (engineering):** CLI, detectors, Action, release engineering.
- **Momo (QA):** owns the verification/acceptance layer design (v0.2), the eval set, and the precision metric. Her design conclusions gate v0.2 — the product line may not bypass this.
- **Coco (PM):** scope, milestones, seed-team recruitment, external messaging; reporting representative.
- **Gen (research):** launch content, community distribution, market signals; owns the parallel toolbox line.

## Known risks (recorded up front, per meeting agreement)

- Model vendors may ship this natively. Mitigation: we hold the "third-party referee" position — vendors will not red-card their own output.
- False positives kill trust faster than misses. Precision is the primary metric; warnings stay warnings until proven reliable.
- Claim extraction is self-reported in v0.1. LLM-assisted extraction is v0.2, still with deterministic evidence for every verdict.
- v0 import checks are Python-only; other ecosystems must be either supported or explicitly listed as out of scope in the report, never silently skipped.

## License boundary (decided W1, before code structure depends on it)

- Core checker (this repo): **MIT**, stays open source permanently.
- Future commercial surface (if any): hosted dashboards, org policy packs, SSO. Nothing here imports or phones home.