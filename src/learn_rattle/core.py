"""Bond settlement arithmetic in integer cents.

This is the Python reference implementation. The Rattle core in
``rattle/bond_settlement/src/lib.rt`` states the same rules as
``requires``/``ensures`` contracts so they can be proved, not just tested.
Integer cents are used throughout: no floats in the settlement path.
"""

MAX_FACE_CENTS = 10**12          # EUR 10bn face value ceiling
MAX_COUPON_BPS = 2_000           # 20% annual coupon ceiling
MAX_DAYS_ACCRUED = 365           # actual/365, one coupon year at most
MAX_CLEAN_CENTS = 2 * 10**12


def _check(name: str, value: int, low: int, high: int) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an int, got {type(value).__name__}")
    if not low <= value <= high:
        raise ValueError(f"{name}={value} outside [{low}, {high}]")


def annual_coupon_cents(face_cents: int, coupon_bps: int) -> int:
    """Annual coupon in cents, floored. Contract: 0 <= result <= face/5."""
    _check("face_cents", face_cents, 0, MAX_FACE_CENTS)
    _check("coupon_bps", coupon_bps, 0, MAX_COUPON_BPS)
    return face_cents * coupon_bps // 10_000


def accrued_cents(face_cents: int, coupon_bps: int, days_accrued: int) -> int:
    """Accrued interest, actual/365, floored to whole cents.

    Contract: 0 <= result <= annual coupon, and result is non-decreasing
    in days_accrued.
    """
    _check("days_accrued", days_accrued, 0, MAX_DAYS_ACCRUED)
    return annual_coupon_cents(face_cents, coupon_bps) * days_accrued // 365


def settlement(face_cents: int, coupon_bps: int, days_accrued: int,
               clean_price_cents: int) -> dict:
    """Dirty (settlement) amount = clean price + accrued interest.

    Contract: dirty >= clean, dirty >= accrued, nothing negative,
    no overflow at the stated input bounds.
    """
    _check("clean_price_cents", clean_price_cents, 0, MAX_CLEAN_CENTS)
    accrued = accrued_cents(face_cents, coupon_bps, days_accrued)
    return {
        "annual_coupon_cents": annual_coupon_cents(face_cents, coupon_bps),
        "accrued_cents": accrued,
        "clean_price_cents": clean_price_cents,
        "dirty_price_cents": clean_price_cents + accrued,
    }


def price_from_yield(face: float, coupon_rate: float, years: int,
                     ytm: float) -> float:
    """Float clean price from yield-to-maturity (annual coupons).

    Deliberately kept in Python, not in the Rattle core: Rattle's default
    tactic does not know ``Float`` (per the upstream rattle skill), so the
    provable core is the integer settlement arithmetic above.
    """
    if face < 0 or years < 0 or ytm <= -1:
        raise ValueError("face/years must be >= 0 and ytm > -1")
    coupon = face * coupon_rate
    return (sum(coupon / (1 + ytm) ** t for t in range(1, years + 1))
            + face / (1 + ytm) ** years)
