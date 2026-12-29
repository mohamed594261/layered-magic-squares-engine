import numpy as np


def magic_constant(n: int) -> int:
    """?????? ?????? ??????? ?????? ?? ?????? n."""
    if n < 3:
        raise ValueError("n must be >= 3")
    return n * (n * n + 1) // 2


def compute_target_shift(n: int, target_sum: int) -> dict:
    """???? ??????? ??????? ???????? ?????? ??? ????? ??? T."""
    base_target = magic_constant(n)
    delta = int(target_sum) - base_target
    d, r = divmod(delta, n)
    if r < 0:
        r += n
        d -= 1

    return {
        "n": int(n),
        "target_sum": int(target_sum),
        "base_magic_constant": int(base_target),
        "delta": int(delta),
        "shift_d": int(d),
        "remainder_r": int(r),
        "exact_uniform_shift": (delta % n == 0),
    }


def shift_to_target(
    matrix: np.ndarray,
    target_sum: int,
    allow_non_uniform: bool = False,
) -> tuple[np.ndarray, dict]:
    """
    ????? ?????? ????? ??? ????? ??? T ?? ??? ???????.
    - ??? ??? delta ???? ?????? ??? n: ????? d ??? ????.
    - ??? ??? delta ?? ???? ?????? ??? n: ????? ????????? ?????? ???????
      ?? ????? ?????? ???????? ??? ??? allow_non_uniform=True.
    """
    arr = np.asarray(matrix, dtype=np.int64)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
        raise ValueError("matrix must be a square 2D array")

    n = arr.shape[0]
    info = compute_target_shift(n, target_sum)
    delta = info["delta"]

    if delta == 0:
        shifted = arr.copy()
        info["balanced"] = True
        info["mode"] = "identity"
        return shifted, info

    if delta % n == 0:
        d = delta // n
        shifted = arr + d
        info["shift_d"] = int(d)
        info["remainder_r"] = 0
        info["balanced"] = True
        info["mode"] = "uniform_d"
        return shifted, info

    if not allow_non_uniform:
        raise ValueError(
            f"delta={delta} is not divisible by n={n} (r={info['remainder_r']}). "
            "Set allow_non_uniform=True only for exploratory balancing."
        )

    d = int(np.floor(delta / n))
    r = delta - d * n
    shifted = arr + d
    if r > 0:
        shifted[:, :r] += 1

    expected_row = n * (n * n + 1) // 2 + delta
    row_ok = bool(np.all(shifted.sum(axis=1) == expected_row))
    col_ok = bool(np.all(shifted.sum(axis=0) == expected_row))
    info["shift_d"] = int(d)
    info["remainder_r"] = int(r)
    info["balanced"] = bool(row_ok and col_ok)
    info["mode"] = "exploratory_col_r"
    return shifted, info
