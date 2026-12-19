"""Benchmark note: Python reference vs (optional) Rattle binary subprocess.

Run: python3 scripts/benchmark.py
The subprocess number includes process start per call, which is the
honest cost of the only integration route Rattle offers Python today.
Batching many requests per process would be the first optimisation.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from learn_rattle.core import settlement
from learn_rattle.rattle_client import DEFAULT_BINARY, RattleUnavailable, rattle_settlement

ARGS = (100_000, 350, 90, 98_500)
N = 20_000

start = time.perf_counter()
for _ in range(N):
    settlement(*ARGS)
elapsed = time.perf_counter() - start
print(f"python reference: {N} calls in {elapsed:.3f}s ({N/elapsed:,.0f}/s)")

try:
    start = time.perf_counter()
    for _ in range(50):
        rattle_settlement(*ARGS, binary=DEFAULT_BINARY)
    elapsed = time.perf_counter() - start
    print(f"rattle subprocess: 50 calls in {elapsed:.3f}s ({50/elapsed:,.0f}/s, incl. process start)")
except RattleUnavailable as e:
    print(f"rattle subprocess: not available ({e})")
