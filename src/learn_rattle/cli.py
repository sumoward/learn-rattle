"""CLI: python -m learn_rattle.cli --face 100000 --coupon-bps 350 --days 90 --clean 98500"""
import argparse
import json

from .rattle_client import DEFAULT_BINARY, settlement


def main(argv=None):
    p = argparse.ArgumentParser(description="Bond settlement calculator (cents)")
    p.add_argument("--face", type=int, required=True, help="face value, cents")
    p.add_argument("--coupon-bps", type=int, required=True, help="annual coupon, basis points")
    p.add_argument("--days", type=int, required=True, help="days accrued, 0..365")
    p.add_argument("--clean", type=int, required=True, help="clean price, cents")
    p.add_argument("--binary", default=DEFAULT_BINARY, help="Rattle binary path")
    args = p.parse_args(argv)
    result, engine = settlement(args.face, args.coupon_bps, args.days,
                                args.clean, binary=args.binary)
    print(json.dumps({**result, "engine": engine}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
