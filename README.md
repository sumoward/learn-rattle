# learn-rattle

Learning [Rattle](https://github.com/anthropics/rattle), Anthropic's
Rust-like, dependently-typed language for proving programs correct all
the way down to the x86-64 executable bytes — by building something
where a proof is worth having: a **bond settlement calculator**.

> **Status, honestly:** the Python side is built and tested. The Rattle
> core is written from the upstream README and Agent Skills but is
> **unverified** — it has not been compiled or proved, because
> bootstrapping the Rattle compiler needs 32 GiB of RAM and 4–6 hours
> on 12 cores, and the machine this was written on has neither.
> `scripts/build-rattle.sh` preflights those requirements and refuses
> to start a doomed bootstrap.

## What Rattle is

- Open-sourced by Anthropic on 17 December 2026, Apache 2.0,
  **research preview: not maintained, not security audited, not for
  production** (upstream README, pinned here at commit
  `3237c1496bb7566637d2bacf51c67d8c984d4e56`).
- Rust-like syntax; functions carry `requires`/`ensures` contracts
  written in AnTT, Anthropic's dependent type theory / proof assistant.
  Contracts become proof obligations over the compiler's MIR, and a
  verified backend carries them down to the executable. The front end
  (source → MIR) is trusted, not proved.
- x86-64 Linux only, no glibc, AVX2 required. Bazel monorepo assumed;
  no package registry. Ships two Agent Skills (`skills/rattle`,
  `skills/antt`) — read them before writing Rattle; it is not Rust,
  Lean or Agda.
- Demos upstream: a verified compiler, a verified zlib, a verified
  ray tracer, most of Mathlib checked in AnTT, Linux booting on a
  formal x86 model.

## The use case, and why

Bond settlement is small, integer, and unforgiving: accrued interest
must never be negative, never exceed the annual coupon, never decrease
as days pass, and the dirty (settlement) price must never be less than
the clean price. Those are exactly the statements a `requires`/`ensures`
contract can state and a proof can settle — and exactly the kind of
quiet arithmetic bug that costs real money when it is wrong.

All money is integer cents. Float yield pricing stays in Python,
because Rattle's default tactic does not know `Float` (upstream skill).

## Architecture

```
Python (this repo, tested)                Rattle (sketch, unverified)
--------------------------                ---------------------------
learn_rattle.core                         rattle/bond_settlement/
  settlement() reference impl               src/lib.rt    contracts + code
  price_from_yield() float pricing          specs/Lib.antt  spec + monotonicity
learn_rattle.rattle_client                  proofs/Lib.antt default tactic
  subprocess + text protocol  --------->    BUILD.bazel
  falls back to core.py, says so
learn_rattle.cli
```

**Python integration:** there is no Python FFI or embedding. Rattle
produces x86-64 Linux executables with no glibc, and foreign calls take
their contract as an axiom with no theorem covering the result — so
the honest route is a subprocess speaking a tiny text protocol
(`face bps days clean` in, `annual accrued dirty` out). If the binary
is absent, the client falls back to the Python reference and reports
`engine: python-fallback` rather than pretending.

## Run the Python side

```sh
python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m learn_rattle.cli --face 100000 --coupon-bps 350 --days 90 --clean 98500
python3 scripts/benchmark.py
```

Sample output (EUR 1,000 face, 3.50% coupon, 90 days accrued, clean 985.00):

```json
{
  "annual_coupon_cents": 3500,
  "accrued_cents": 863,
  "clean_price_cents": 98500,
  "dirty_price_cents": 99363,
  "engine": "python-fallback"
}
```

## Build Rattle (on a suitable machine)

Needs x86-64 Linux with AVX2, 32 GiB RAM for the bootstrap (16 GiB
thereafter), ~10 GB disk, gcc, rustup, Bazelisk as `bazel`.

```sh
scripts/build-rattle.sh                  # preflight only
scripts/build-rattle.sh --yes-bootstrap  # clone pinned upstream, 4-6h bootstrap
```

Then, upstream smoke test: `echo hello | bazel run //tests/programs/cat`.
Wire `rattle/bond_settlement` in as an outside Bazel module (see
upstream `rattle/tests/outside`) and run the proof loop:
`bazel run //bond_settlement:bond_settlement.dev`, copying open-goal
names from the output, adding lemmas, never weakening a contract.
`bazel build` exiting 0 is the only verdict; `--unproved` builds carry
no guarantees at all.

## Lessons learned

- The barrier to Rattle is not the language, it is the bootstrap:
  32 GiB and half a working day before your first proof. Budget for
  that before promising anyone a verified anything.
- Contracts force the design conversation early. Writing
  `ensures { result ≤ annual_coupon }` made the input bounds
  (face ≤ 10^12 cents, coupon ≤ 2000 bps, days ≤ 365) explicit
  design decisions instead of runtime surprises — and those bounds
  are what keep every intermediate inside `u64`.
- Keep floats out of the provable core. Integer cents in Rattle,
  float yield maths in Python, is a clean split that matches what
  the tactic can actually discharge.
- "Verified" has a trusted base: front end, AnTT checker, x86/Linux
  model, and the `rattle` executable itself are trusted or tested,
  not proved. Read the upstream threat model before believing a
  headline.
- Python integration is subprocess-or-nothing today. That is fine
  for a settlement check, wrong for a hot loop; batch requests if
  it ever matters.

## Sources

- https://github.com/anthropics/rattle (README, `rattle/README.md`,
  `skills/rattle/SKILL.md`, `rattle/tests/programs/cat`,
  `rattle/tests/first_programs/bank`) at commit
  `3237c1496bb7566637d2bacf51c67d8c984d4e56`, read 19 December 2026.
- https://growthengineer.ai/news/anthropic-open-sources-rattle-a-language-that-proves-code-correct-down-to-x86
- https://aifrontierpost.com/articles/anthropic-rattle-rust-like-verified-language-dec18/

Wiki seeds are in `docs/wiki/`; a GitHub Pages page is in
`docs/index.html`. Licence: MIT (this repo); Rattle itself is Apache 2.0.
