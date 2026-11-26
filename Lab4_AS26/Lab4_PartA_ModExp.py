# =============================================================================
# CSF302 Lab 4 - Part A: Efficient Modular Exponentiation
# Student number used in code: 353
#
# Claude was used to help with the lab.
# =============================================================================
"""
A1  naive a^b mod m by repeated multiplication
A2  binary (square-and-multiply) exponentiation
A3  compare naive vs binary outputs on many (a, b, m)
A4  bitwise version (b & 1, b >>= 1)
A5  input validation
A6  timing for b = 10, 100, ..., 10^6
"""

import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(353)
REPEATS_353 = 3


# ---------------------------------------------------------------------------
# A5  input validation (shared by every version)
# ---------------------------------------------------------------------------
def validate_353(a_353, b_353, m_353):
    if m_353 < 1:
        raise ValueError("modulus m must be >= 1")
    if b_353 < 0:
        raise ValueError("exponent b must be non-negative")
    return a_353 % m_353            # negative base -> reduced into [0, m)


# ---------------------------------------------------------------------------
# A1  naive: b multiplications
# ---------------------------------------------------------------------------
def mod_exp_naive_353(a_353, b_353, m_353):
    a_353 = validate_353(a_353, b_353, m_353)
    result_353 = 1 % m_353          # b = 0 -> 1 mod m (0 when m = 1)
    for _ in range(b_353):
        result_353 = (result_353 * a_353) % m_353
    return result_353


# ---------------------------------------------------------------------------
# A2  binary exponentiation (arithmetic version: b % 2, b // 2)
# ---------------------------------------------------------------------------
def mod_exp_binary_353(a_353, b_353, m_353):
    a_353 = validate_353(a_353, b_353, m_353)
    result_353 = 1 % m_353
    while b_353 > 0:
        if b_353 % 2 == 1:
            result_353 = (result_353 * a_353) % m_353
        a_353 = (a_353 * a_353) % m_353
        b_353 = b_353 // 2
    return result_353


# ---------------------------------------------------------------------------
# A4  binary exponentiation with bitwise operations
# ---------------------------------------------------------------------------
def mod_exp_bitwise_353(a_353, b_353, m_353):
    a_353 = validate_353(a_353, b_353, m_353)
    result_353 = 1 % m_353
    while b_353:
        if b_353 & 1:
            result_353 = (result_353 * a_353) % m_353
        a_353 = (a_353 * a_353) % m_353
        b_353 >>= 1
    return result_353


# ---------------------------------------------------------------------------
# A3  correctness comparison
# ---------------------------------------------------------------------------
def compare_outputs_353():
    print("A3. Naive vs binary vs bitwise vs built-in pow (check only)")
    print(f"{'a':>12} {'b':>6} {'m':>12} {'naive':>12} {'binary':>12} "
          f"{'bitwise':>12} {'pow':>12}  ok")
    cases_353 = [(2, 10, 1000), (3, 200, 13), (7, 0, 5), (-5, 3, 7),
                 (10, 25, 1), (123456789, 999, 1_000_000_007), (0, 0, 9),
                 (0, 5, 9)]
    for _ in range(8):
        cases_353.append((random.randint(-10**6, 10**9),
                          random.randint(0, 3000),
                          random.randint(1, 10**9)))
    all_ok_353 = True
    for a_353, b_353, m_353 in cases_353:
        n_353 = mod_exp_naive_353(a_353, b_353, m_353)
        bi_353 = mod_exp_binary_353(a_353, b_353, m_353)
        bw_353 = mod_exp_bitwise_353(a_353, b_353, m_353)
        p_353 = pow(a_353, b_353, m_353)
        ok_353 = n_353 == bi_353 == bw_353 == p_353
        all_ok_353 &= ok_353
        print(f"{a_353:>12} {b_353:>6} {m_353:>12} {n_353:>12} {bi_353:>12} "
              f"{bw_353:>12} {p_353:>12}  {'yes' if ok_353 else 'NO'}")
    # 2000 more random cases, not printed
    for _ in range(2000):
        a_353 = random.randint(-10**9, 10**9)
        b_353 = random.randint(0, 500)
        m_353 = random.randint(1, 10**9)
        r_353 = mod_exp_naive_353(a_353, b_353, m_353)
        all_ok_353 &= (r_353 == mod_exp_binary_353(a_353, b_353, m_353)
                       == mod_exp_bitwise_353(a_353, b_353, m_353)
                       == pow(a_353, b_353, m_353))
    print(f"All printed cases + 2000 extra random cases agree: {all_ok_353}\n")


def validation_demo_353():
    print("A5. Input validation")
    print(f"  b = 0            : 5^0 mod 7 = {mod_exp_bitwise_353(5, 0, 7)}, "
          f"5^0 mod 1 = {mod_exp_bitwise_353(5, 0, 1)}")
    print(f"  negative base    : (-3)^3 mod 7 = {mod_exp_bitwise_353(-3, 3, 7)} "
          f"(reduced -3 -> 4, 4^3 = 64 = 1 mod 7)")
    for a_353, b_353, m_353, what_353 in [(2, -1, 5, "negative exponent"),
                                          (2, 3, 0, "modulus m = 0"),
                                          (2, 3, -4, "modulus m = -4")]:
        try:
            mod_exp_bitwise_353(a_353, b_353, m_353)
            print(f"  {what_353:<17}: no error (WRONG)")
        except ValueError as e_353:
            print(f"  {what_353:<17}: ValueError -> {e_353}")
    print()


# ---------------------------------------------------------------------------
# A6  timing
# ---------------------------------------------------------------------------
def time_it_353(fn_353, a_353, b_353, m_353):
    times_353 = []
    for _ in range(REPEATS_353):
        t0_353 = time.perf_counter()
        fn_353(a_353, b_353, m_353)
        times_353.append(time.perf_counter() - t0_353)
    times_353.sort()
    return times_353[len(times_353) // 2]          # median


def timing_353():
    print(f"A6. Timing (median of {REPEATS_353} runs, a and m fixed)")
    a_353 = random.randint(2, 10**9)
    m_353 = 1_000_000_007
    bs_353 = [10**k_353 for k_353 in range(1, 7)]
    naive_t_353, bin_t_353, bit_t_353 = [], [], []
    print(f"{'b':>9} {'naive (s)':>12} {'binary (s)':>12} {'bitwise (s)':>12} "
          f"{'naive mults':>12} {'binary mults':>13} {'speed-up':>10}")
    for b_353 in bs_353:
        tn_353 = time_it_353(mod_exp_naive_353, a_353, b_353, m_353)
        tb_353 = time_it_353(mod_exp_binary_353, a_353, b_353, m_353)
        tw_353 = time_it_353(mod_exp_bitwise_353, a_353, b_353, m_353)
        naive_t_353.append(tn_353)
        bin_t_353.append(tb_353)
        bit_t_353.append(tw_353)
        bits_353 = b_353.bit_length()
        mults_353 = bits_353 + bin(b_353).count("1")    # squarings + multiplies
        print(f"{b_353:>9} {tn_353:>12.6f} {tb_353:>12.6f} {tw_353:>12.6f} "
              f"{b_353:>12} {mults_353:>13} {tn_353 / tw_353:>9.0f}x")

    plt.figure(figsize=(7, 5))
    plt.loglog(bs_353, naive_t_353, "o-", label="naive  O(b)")
    plt.loglog(bs_353, bin_t_353, "s-", label="binary O(log b)")
    plt.loglog(bs_353, bit_t_353, "^-", label="bitwise O(log b)")
    plt.xlabel("exponent b")
    plt.ylabel("time (s)")
    plt.title("Lab 4A: modular exponentiation (353)")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("modexp_timing_353.png", dpi=120)
    print("Saved plot: modexp_timing_353.png\n")


def main_353():
    compare_outputs_353()
    validation_demo_353()
    timing_353()


if __name__ == "__main__":
    main_353()

# =============================================================================
# ANALYSIS
# =============================================================================
# Timings measured on my laptop (Intel Core i7-12700H, Python 3.10, Linux),
# median of 3 runs.
# Measured (a fixed, m = 1e9+7):
#        b    naive (s)   bitwise (s)  naive mults  binary mults   speed-up
#       10     0.000001     0.000001           10             6         1x
#      100     0.000004     0.000001          100            10         4x
#     1000     0.000040     0.000001         1000            16        32x
#    10000     0.000393     0.000002        10000            19       226x
#   100000     0.003888     0.000002       100000            23      2161x
#  1000000     0.039635     0.000003      1000000            27     15703x
#
# Naive: the loop body runs exactly b times, so T(b) = Theta(b). Every factor
# of 10 in b multiplies the time by ~10 (0.39 ms -> 3.9 ms -> 39.6 ms), and the
# naive line on the log-log plot has slope 1, as expected.
#
# Binary / bitwise: the loop runs floor(log2 b)+1 times, doing one squaring
# and at most one extra multiply per bit, so T(b) = Theta(log b) modular
# multiplications (27 for b = 10^6). The time grows from 1 to 3 microseconds
# over six orders of magnitude of b; the curve is almost flat because the
# fixed function-call overhead is the same size as the ~20 loop iterations.
#
# The bitwise version (b & 1, b >>= 1) does the same number of iterations as
# the % / // version, so the asymptotic cost is identical; in CPython the
# difference is within timer noise at these sizes.
#
# Conclusion: the measurements match the theory. The speed-up naive/binary is
# b / log2(b), which is why it grows from ~1x at b = 10 to ~15 700x at b = 10^6.
# Validation: b = 0 returns 1 mod m (so 0 when m = 1), a negative base is
# reduced into [0, m) first, and b < 0 or m < 1 raise ValueError.
# =============================================================================
