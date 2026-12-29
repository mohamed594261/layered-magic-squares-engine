import math
import numpy as np

from src.kernels import (
    combine_layers_ranks,
    kernel_4,
    kernel_6,
    kernel_10,
    kernel_gf_prime_power,
    kernel_prime,
)


def is_prime(n: int) -> bool:
    """فحص أولية العدد الصحيح."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    limit = math.isqrt(n)
    for d in range(5, limit + 1, 6):
        if n % d == 0 or n % (d + 2) == 0:
            return False
    return True


def classify_order(n: int) -> str:
    """تصنيف رتبة المربع وفق الأقسام الأربعة المعتمدة."""
    if n % 4 == 0:
        return "زوجي-زوجي (4k)"
    if n % 2 == 0:
        return "زوجي-فردي (4k+2)"
    if n % 4 == 1:
        return "فردي-زوجي (4k+1)"
    return "فردي-فردي (4k+3)"


def kronecker_combine(
    L1: np.ndarray, R1: np.ndarray, L2: np.ndarray, R2: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """الضرب الكتلي المتعامد لدمج نواتين (L1, R1) و (L2, R2)."""
    a = L1.shape[0]
    b = L2.shape[0]
    L = np.kron(L1, np.ones((b, b), dtype=int)) * b + np.tile(L2, (a, a))
    R = np.kron(R1 - 1, np.ones((b, b), dtype=int)) * b + np.tile(R2, (a, a))
    return L, R


def _factor_plan(n: int) -> list[int] | None:
    """إرجاع خطة تفكيك كتلي للنوى المدعومة إن أمكن."""
    plans: dict[int, list[int]] = {
        16: [4, 4],
        20: [4, 5],
        40: [8, 5],
        60: [4, 5, 3],
        80: [4, 4, 5],
        100: [4, 5, 5],
        200: [8, 5, 5],
        400: [20, 20],
        500: [100, 5],
        800: [40, 20],
        1000: [8, 5, 5, 5],
        3000: [100, 6, 5],
        5000: [8, 5, 5, 5, 5],
        30: [10, 3],
        50: [10, 5],
        70: [10, 7],
        90: [30, 3],
        300: [100, 3],
        600: [100, 6],
        700: [100, 7],
        900: [30, 30],
    }
    return plans.get(n)


def kernel_6() -> tuple[np.ndarray, np.ndarray]:
    """???? 6x6 ????? ????? ?????? (???? ?????? ?????? = 111 ?? ???? ??????)."""
    grid = np.array([
        [14, 22, 33, 29,  7,  6],
        [11, 34,  1, 15, 20, 30],
        [27,  4, 23,  8, 18, 31],
        [24,  9, 28,  2, 35, 13],
        [ 3, 17, 10, 36, 26, 19],
        [32, 25, 16, 21,  5, 12],
    ], dtype=int)
    n = 6
    return (grid - 1) // n, (grid - 1) % n + 1


def build_layers_ranks(n: int) -> tuple[np.ndarray, np.ndarray]:
    """توليد زوج المربعات المتعامدة (L, R) للرتبة n."""
    if n == 4:
        return kernel_4()
    if n == 6:
        return kernel_6()
    if n == 8:
        return kernel_gf_prime_power(2, 3)
    if n == 9:
        return kernel_gf_prime_power(3, 2)
    if n == 10:
        return kernel_10()
    if is_prime(n) and n >= 3:
        return kernel_prime(n)

    plan = _factor_plan(n)
    if plan:
        L, R = build_layers_ranks(plan[0])
        for factor in plan[1:]:
            Lf, Rf = build_layers_ranks(factor)
            L, R = kronecker_combine(L, R, Lf, Rf)
        return L, R

    raise ValueError(
        f"الرتبة {n} غير مدعومة بعد في خطة التفكيك الحالية. "
        "المدعوم: 4، 5، 6، 7، 8، 9، 10، 11، 13، 16، 20، 30، 40، 50، 60، 70، 80، 90، 100، 200، 400، 500، 800، 1000."
    )


def kernel_9():
    """???? ???? 9?9 ??????? ??? GF(3^2) ?????? ?????? ?????? ???????? (1, 3, 1, 4)."""
    add_t, mul_t = _gf_mul_table(3, 2, [2, 2])
    n = 9
    order = [1, 3, 4, 5, 0, 7, 8, 6, 2]
    alpha, beta, gamma, delta = 1, 3, 1, 4

    L = np.zeros((n, n), dtype=int)
    R = np.zeros((n, n), dtype=int)
    for i in range(n):
        xi = order[i]
        for j in range(n):
            xj = order[j]
            L[i, j] = add_t[mul_t[alpha][xi]][mul_t[beta][xj]]
            R[i, j] = add_t[mul_t[gamma][xi]][mul_t[delta][xj]] + 1
    return L, R


def build_square(n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, str]:
    """بناء المصفوفة السحرية الكاملة مع إرجاع L و R والتصنيف."""
    category = classify_order(n)
    L, R = build_layers_ranks(n)
    matrix = combine_layers_ranks(L, R)
    return matrix, L, R, category

