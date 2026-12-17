"""Factor up to 128 integers (2 <= X <= 2^62-1) and print the primes in order."""

import math
import os
from math import gcd, isqrt


def _small_primes(limit):
    sieve = bytearray([1]) * limit
    sieve[0:2] = b"\x00\x00"
    for i in range(2, math.isqrt(limit - 1) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(range(i * i, limit, i)))
    return [i for i in range(limit) if sieve[i]]


SMALL_PRIMES = _small_primes(1000)

# Deterministic Miller-Rabin base sets, proven for each range of n.
_MR_SMALL = (2, 3, 5, 7)
_MR_MED = (2, 3, 5, 7, 11, 13, 17)
_MR_LARGE = (2, 3, 5, 7, 11, 13, 17, 19, 23)
_MR_MAX = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
_SMALL_TRIAL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)

# After dividing out every prime below 1000 the smallest possible factor left
# is 1009, so anything below 1009**2 is prime.
_NEXT_PRIME_SQ = 1009 * 1009


def is_prime(n):
    if n < 2:
        return False
    for p in _SMALL_TRIAL:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    if n < 3215031751:
        bases = _MR_SMALL
    elif n < 341550071728321:
        bases = _MR_MED
    elif n < 3825123056546413051:
        bases = _MR_LARGE
    else:
        bases = _MR_MAX
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n):
    """Pollard-Brent rho with batched gcd: a non-trivial factor of composite n.

    Starts at y = 2, c = 2, multiplies 256 differences per gcd, and only
    retries with c + 1 when the run collapses to n.
    """
    c = 2
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = r - k
                if lim > 256:
                    lim = 256
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 256
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def _split(n, out):
    stack = [n]
    while stack:
        m = stack.pop()
        if is_prime(m):
            out.append(m)
            continue
        r = isqrt(m)
        if r * r == m:            # prime power: split the square root twice
            stack.append(r)
            stack.append(r)
            continue
        d = _rho(m)
        stack.append(d)
        stack.append(m // d)


def _trial(n):
    """Divide out every prime below 1000; return (factors found, residual)."""
    out = []
    for p in SMALL_PRIMES:
        if n % p == 0:
            while n % p == 0:
                out.append(p)
                n //= p
            if n == 1:
                return out, 1
    return out, n


def _factor_residual(m):
    """Fully factor an odd composite m with no factor below 1009."""
    out = []
    _split(m, out)
    out.sort()
    return out


def _estimate_iterations(hard):
    """Rough rho work: iterations ~ n^(1/4) for a balanced semiprime."""
    total = 0
    for m in hard:
        total += isqrt(isqrt(m))
    return total


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    jobs = []          # per file: (name, [(small factors, hard index or None)])
    hard = []          # residuals that need rho
    for name in sorted(os.listdir(indir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(indir, name)) as fh:
            tokens = fh.read().split()
        entries = []
        if tokens:
            count = int(tokens[0])
            for tok in tokens[1:1 + count]:
                small, rem = _trial(int(tok))
                if rem == 1:
                    entries.append((small, None))
                elif rem < _NEXT_PRIME_SQ:   # no factor below 1009 can divide it
                    small.append(rem)
                    entries.append((small, None))
                else:
                    entries.append((small, len(hard)))
                    hard.append(rem)
        jobs.append((name, entries))
    results = None
    if hard:
        try:
            nproc = len(os.sched_getaffinity(0))   # respects container limits
        except AttributeError:
            nproc = os.cpu_count() or 1
        # ~0.5 us per rho iteration; only pay for a pool when the work pays it back
        est = _estimate_iterations(hard) * 0.5e-6
        if nproc > 1 and len(hard) >= 4 and est > 0.1:
            try:  # independent numbers factor in parallel; fall back if not allowed
                import multiprocessing as mp
                methods = mp.get_all_start_methods()
                forked = "fork" in methods
                if forked or est > 2.0:   # spawn re-imports the entry per worker
                    ctx = mp.get_context("fork" if forked else "spawn")
                    with ctx.Pool(min(nproc, 8)) as pool:
                        results = pool.map(_factor_residual, hard, chunksize=1)
            except Exception:
                results = None
        if results is None:
            results = [_factor_residual(m) for m in hard]
    for name, entries in jobs:
        lines = []
        for small, idx in entries:
            parts = small if idx is None else small + results[idx]
            lines.append(" ".join(map(str, parts)))
        with open(os.path.join(outdir, name[:-3] + ".out"), "w", newline="\n") as fh:
            if lines:
                fh.write("\n".join(lines))
                fh.write("\n")


if __name__ == "__main__":
    main()
