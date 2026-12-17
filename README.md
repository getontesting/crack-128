# Crack 128 Big Numbers

A fast integer factorizer in Python 3.13, entered in the
[make.fun](https://make.fun) bounty
[u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb).

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/getontesting/crack-128/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/getontesting/crack-128/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

## How it works

Every integer X (2 ≤ X ≤ 2^62-1) is split into prime factors:

1. Trial division by every prime below 1000, repeated while it divides.
2. A primality test that is exact below 2^64: deterministic Miller-Rabin with
   base sets proven for each range (2 and odd bases up to 23 below 3.8e18, the
   seven-base set {2, 325, 9375, 28178, 450775, 9780504, 1795265022} above).
3. A perfect-square check (`isqrt`), which catches prime powers in one shot.
4. Pollard-Brent rho with batched gcd for whatever is left, recursing on both
   halves until everything is prime.

Input is `/input/<id>.in` (first token is the count), output `/output/<id>.out`
with one line per number, factors in non-decreasing order. The entry reads
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` first and falls back to the mounts.
