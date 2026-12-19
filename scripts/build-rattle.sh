#!/usr/bin/env bash
# Build the Rattle compiler from source, then this crate.
# WARNING: upstream says 4-6 hours on 12 cores and 32 GiB RAM for the
# bootstrap, x86-64 Linux with AVX2 only. This script refuses to start
# on a machine that clearly cannot do it. It does not run anything
# from the upstream repo until you pass --yes-bootstrap.
set -euo pipefail

PINNED_COMMIT="3237c1496bb7566637d2bacf51c67d8c984d4e56"  # anthropics/rattle, 2026-12-17
WORK="${RATTLE_WORK:-$HOME/rattle-upstream}"

arch="$(uname -m)"
mem_gib="$(awk '/MemTotal/ {printf "%d", $2/1048576}' /proc/meminfo)"
echo "arch=$arch mem=${mem_gib}GiB cores=$(nproc)"
[ "$arch" = "x86_64" ] || { echo "Rattle is x86-64 Linux only." >&2; exit 1; }
grep -q avx2 /proc/cpuinfo || { echo "AVX2 required." >&2; exit 1; }
if [ "$mem_gib" -lt 32 ]; then
  echo "Bootstrap needs 32 GiB RAM (upstream README); this machine has ${mem_gib} GiB." >&2
  echo "Use a bigger machine, or just run the Python side: python3 -m unittest discover -s tests" >&2
  exit 1
fi
for tool in git gcc rustup; do
  command -v "$tool" >/dev/null || { echo "missing: $tool (also need Bazelisk installed as bazel)" >&2; exit 1; }
done
command -v bazel >/dev/null || { echo "missing: bazel (install Bazelisk as bazel; upstream pins Bazel 9.3.1)" >&2; exit 1; }

if [ "${1:-}" != "--yes-bootstrap" ]; then
  echo "Preflight OK. Re-run with --yes-bootstrap to clone anthropics/rattle"
  echo "at $PINNED_COMMIT into $WORK and start the 4-6 hour bootstrap."
  exit 0
fi

[ -d "$WORK/.git" ] || git clone https://github.com/anthropics/rattle.git "$WORK"
git -C "$WORK" checkout "$PINNED_COMMIT"
(cd "$WORK/antt" && rustup target add x86_64-unknown-linux-musl)
(cd "$WORK/rattle" && ./bootstrap.sh)
echo "Compiler: $WORK/rattle/build/rattle"
echo "Smoke test: (cd $WORK/rattle && echo hello | bazel run //tests/programs/cat)"
echo "Then wire this crate in as an outside Bazel module (upstream rattle/tests/outside)"
echo "and run the proof loop: bazel run //bond_settlement:bond_settlement.dev"
