# Build log

## 2026-12-19
- Read anthropics/rattle README, rattle/README.md and skills/rattle
  at commit 3237c1496bb7566637d2bacf51c67d8c984d4e56.
- Python reference implementation + CLI + subprocess client: 7 tests pass.
- Rattle core written as an unverified sketch (contracts in lib.rt,
  spec in specs/Lib.antt, default tactic in proofs/Lib.antt).
- Bootstrap NOT attempted: build machine has 7 GiB RAM / 4 cores;
  upstream requires 32 GiB and 4-6 hours on 12 cores.
  scripts/build-rattle.sh preflight refuses, with the reason.
- No sumoward/learn-rattle repo existed; built locally ready to push.
