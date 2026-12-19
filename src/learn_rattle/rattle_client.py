"""Call the compiled Rattle settlement binary from Python.

There is no Python FFI or embedding for Rattle: it targets x86-64 Linux
executables with no glibc, and calls to foreign code take their contract
as an axiom with no theorem covering the result (upstream README, open
questions). So the integration route is a subprocess with a tiny text
protocol:

    stdin:  "<face_cents> <coupon_bps> <days_accrued> <clean_price_cents>\n"
    stdout: "<annual_coupon_cents> <accrued_cents> <dirty_price_cents>\n"

If the binary is missing, callers fall back to the Python reference
implementation in core.py and say so.
"""
import os
import subprocess

from .core import settlement as python_settlement

DEFAULT_BINARY = os.environ.get("RATTLE_SETTLEMENT_BIN", "build/bond-settlement")


class RattleUnavailable(RuntimeError):
    pass


def rattle_settlement(face_cents, coupon_bps, days_accrued, clean_price_cents,
                      binary=DEFAULT_BINARY, timeout=10):
    if not os.path.isfile(binary) or not os.access(binary, os.X_OK):
        raise RattleUnavailable(f"Rattle binary not found/executable: {binary}")
    request = f"{face_cents} {coupon_bps} {days_accrued} {clean_price_cents}\n"
    proc = subprocess.run([binary], input=request, capture_output=True,
                          text=True, timeout=timeout, check=False)
    if proc.returncode != 0:
        raise RattleUnavailable(
            f"Rattle binary exited {proc.returncode}: {proc.stderr.strip()}")
    parts = proc.stdout.split()
    if len(parts) != 3:
        raise RattleUnavailable(f"unexpected Rattle output: {proc.stdout!r}")
    annual, accrued, dirty = (int(p) for p in parts)
    return {"annual_coupon_cents": annual, "accrued_cents": accrued,
            "clean_price_cents": clean_price_cents, "dirty_price_cents": dirty}


def settlement(face_cents, coupon_bps, days_accrued, clean_price_cents,
               binary=DEFAULT_BINARY):
    """Rattle binary if present, else Python reference. Returns (result, engine)."""
    try:
        return (rattle_settlement(face_cents, coupon_bps, days_accrued,
                                  clean_price_cents, binary=binary), "rattle")
    except RattleUnavailable:
        return (python_settlement(face_cents, coupon_bps, days_accrued,
                                  clean_price_cents), "python-fallback")
