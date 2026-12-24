import numpy as np


def kernel_4() -> tuple[np.ndarray, np.ndarray]:
    """النواة المرجعية 4x4 (تُرجع مصفوفة الطبقات L والرتب R)."""
    grid = np.array([
        [1, 14, 11, 8],
        [12, 7, 2, 13],
        [6, 9, 16, 3],
        [15, 4, 5, 10],
    ], dtype=int)
    L = (grid - 1) // 4
    R = (grid - 1) % 4 + 1
    return L, R


def kernel_prime(p: int) -> tuple[np.ndarray, np.ndarray]:
    """مولّد النوى للأعداد الأولية الفردية (5, 7, 11, 13, ...)."""
    if p < 3:
        raise ValueError("يجب أن يكون العدد الأولي p >= 3.")
    if p == 3:
        grid = np.array([
            [8, 1, 6],
            [3, 5, 7],
            [4, 9, 2],
        ], dtype=int)
        return (grid - 1) // 3, (grid - 1) % 3 + 1
    i, j = np.meshgrid(np.arange(p), np.arange(p), indexing="ij")
    L = (i + 2 * j) % p
    R = ((i + 3 * j) % p) + 1
    return L, R


def kernel_6() -> tuple[np.ndarray, np.ndarray]:
    """نواة 6x6 المتوازنة (تراعي استثناء أويلر وتضبط الصفوف والأعمدة والأقطار)."""
    grid = np.array([
        [14, 22, 33, 29, 7, 6],
        [11, 34, 1, 15, 20, 30],
        [27, 4, 23, 8, 18, 31],
        [24, 9, 28, 2, 35, 13],
        [3, 17, 10, 36, 26, 19],
        [32, 25, 16, 21, 5, 12],
    ], dtype=int)
    L = (grid - 1) // 6
    R = (grid - 1) % 6 + 1
    return L, R


def _gf_mul_table(p: int, m: int, poly_coeffs: list[int]) -> tuple[list[list[int]], list[list[int]]]:
    """بناء جداول الجمع والضرب لحقل غالوا GF(p^m) بكثيرة حدود غير قابلة للاختزال."""
    size = p**m

    def to_digits(x: int) -> list[int]:
        digits = []
        for _ in range(m):
            digits.append(x % p)
            x //= p
        return digits

    def from_digits(digits: list[int]) -> int:
        val = 0
        for d in reversed(digits):
            val = val * p + (d % p)
        return val

    add_table = [[0] * size for _ in range(size)]
    mul_table = [[0] * size for _ in range(size)]

    for a in range(size):
        da = to_digits(a)
        for b in range(size):
            db = to_digits(b)
            add_table[a][b] = from_digits([(da[k] + db[k]) % p for k in range(m)])

            # ضرب كثيرتي حدود ثم اختزال modulo poly_coeffs (x^m = -sum c_k x^k)
            prod = [0] * (2 * m - 1)
            for i in range(m):
                for j in range(m):
                    prod[i + j] = (prod[i + j] + da[i] * db[j]) % p
            for deg in range(2 * m - 2, m - 1, -1):
                coef = prod[deg]
                if coef:
                    for k in range(m):
                        prod[deg - m + k] = (prod[deg - m + k] - coef * poly_coeffs[k]) % p
            mul_table[a][b] = from_digits(prod[:m])

    return add_table, mul_table


def kernel_gf_prime_power(p: int, m: int) -> tuple[np.ndarray, np.ndarray]:
    """توليد نواة متعامدة عبر حقل غالوا GF(p^m) للرتب مثل 8 (2^3) و 9 (3^2)."""
    polys = {
        (2, 3): [1, 1, 0],  # x^3 + x + 1 over GF(2)
        (3, 2): [2, 2],     # x^2 + 2x + 2 (x^2 = x + 1) over GF(3)
    }
    if (p, m) not in polys:
        raise ValueError(f"كثيرة الحدود لـ GF({p}^{m}) غير مضافة بعد.")

    size = p**m
    add_t, mul_t = _gf_mul_table(p, m, polys[(p, m)])

    # اختيار عنصرين غير صفريين مختلفين في الحقل لتوليد مربعين لاتينيين متعامدين
    a_coef = 2 if size > 2 else 1
    b_coef = min(3, size - 1)

    L = np.zeros((size, size), dtype=int)
    R = np.zeros((size, size), dtype=int)
    for i in range(size):
        for j in range(size):
            L[i, j] = add_t[i][mul_t[a_coef][j]]
            R[i, j] = add_t[i][mul_t[b_coef][j]] + 1
    return L, R


def kernel_10() -> tuple[np.ndarray, np.ndarray]:
    """نواة 10x10 متوازنة بالتحسين على الصفوف والأعمدة والأقطار (مع الحفاظ على تفرد الأرقام)."""
    rng = np.random.default_rng(42)
    n = 10
    target = n * (n**2 + 1) // 2

    # تهيئة بتوزيع متعامد تقريبي ثم تبديل أزواج من الخلايا لتحقيق المجاميع
    grid = np.arange(1, n**2 + 1, dtype=int).reshape(n, n).copy()
    # تدوير الصفوف والأعمدة لكسر ارتباط الطبقات بالصفوف
    for r in range(n):
        grid[r] = np.roll(grid[r], (r * 3) % n)
    for c in range(n):
        grid[:, c] = np.roll(grid[:, c], (c * 7) % n)

    def score(g: np.ndarray) -> int:
        r_err = int(np.abs(g.sum(axis=1) - target).sum())
        c_err = int(np.abs(g.sum(axis=0) - target).sum())
        d1_err = abs(int(np.trace(g)) - target)
        d2_err = abs(int(np.trace(np.fliplr(g))) - target)
        return r_err + c_err + 2 * (d1_err + d2_err)

    best = grid.copy()
    best_s = score(best)
    cur = grid.copy()
    cur_s = best_s

    for step in range(80000):
        r1, c1 = int(rng.integers(0, n)), int(rng.integers(0, n))
        r2, c2 = int(rng.integers(0, n)), int(rng.integers(0, n))
        if (r1, c1) == (r2, c2):
            continue
        cur[r1, c1], cur[r2, c2] = cur[r2, c2], cur[r1, c1]
        s = score(cur)
        temp = max(0.2, 60.0 * (1.0 - step / 80000.0))
        if s <= cur_s or rng.random() < np.exp(-(s - cur_s) / temp):
            cur_s = s
            if s < best_s:
                best = cur.copy()
                best_s = s
                if best_s == 0:
                    break
        else:
            cur[r1, c1], cur[r2, c2] = cur[r2, c2], cur[r1, c1]

    L = (best - 1) // n
    R = (best - 1) % n + 1
    return L, R


def combine_layers_ranks(L: np.ndarray, R: np.ndarray) -> np.ndarray:
    """دمج مصفوفة الطبقات L ومصفوفة الرتب R لإنتاج المصفوفة السحرية."""
    n = L.shape[0]
    return n * L + R


