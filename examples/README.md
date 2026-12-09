# Example: a fake-completion PR that ProofGate blocks

This directory shows what ProofGate catches.

The quickest way, from the repo root (`demo.diff` is committed, so nothing has to be
generated first):

```bash
python3 -m proofgate check \
  --diff-file examples/fake-completion-pr/demo.diff \
  --claims examples/fake-completion-pr/claims.md \
  --fail-unverified --no-proofs
# -> exit code 1: gate FAILS with evidence
```

To see where `demo.diff` comes from, rebuild it by hand:

```bash
cd examples/fake-completion-pr
git init -q . && git add -A
git -c user.email=demo@example.com -c user.name=demo commit -qm "Add payment integration"
git diff $(git hash-object -t tree /dev/null) HEAD > demo.diff   # full-add diff
python3 -m proofgate check --diff-file demo.diff --claims claims.md --fail-unverified
# -> exit code 1: gate FAILS with evidence
```

What the "developer" claimed in `claims.md`: payment integration is done,
with a test proving it. What the code actually does:

1. `src/pay.py` imports `stripe_plus_ultra` — a package that **does not exist**
   (classic hallucinated dependency) → `phantom-import`, blocking.
2. `tests/test_pay.py` "tests" the integration but only asserts that a
   `MagicMock` was called; it never runs real code → `mock-masking`, blocking.
3. `src/pay.py` wraps the call in `except Exception: return None`, hiding any
   runtime failure → `swallowed-fallback`, warning.

Expected output ends with:

```
# ProofGate report — ❌ FAIL
...
## ❌ Blocking findings
- **phantom-import** `src/pay.py:3` — import of `stripe_plus_ultra` does not resolve ...
- **mock-masking** `tests/test_pay.py:3` — test `test_charge_works` asserts only against mocks ...
```