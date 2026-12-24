import numpy as np


def audit_square(matrix: np.ndarray, category: str = "") -> tuple[dict[str, object], np.ndarray]:
    """تدقيق المصفوفة السحرية من حيث الثابت السحري، التفرد، وتمثيل الطبقات."""
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError("يجب أن تكون المصفوفة مربعة (n × n).")

    n = matrix.shape[0]
    magic_constant = n * (n**2 + 1) // 2
    layers = (matrix - 1) // n + 1

    expected_count = n**2
    unique_values = np.unique(matrix)
    unique_ok = (
        len(unique_values) == expected_count
        and int(matrix.min()) == 1
        and int(matrix.max()) == expected_count
    )

    row_sums = matrix.sum(axis=1)
    col_sums = matrix.sum(axis=0)
    diag1_sum = int(np.trace(matrix))
    diag2_sum = int(np.trace(np.fliplr(matrix)))

    rows_sum_ok = bool(np.all(row_sums == magic_constant))
    cols_sum_ok = bool(np.all(col_sums == magic_constant))
    diag1_sum_ok = diag1_sum == magic_constant
    diag2_sum_ok = diag2_sum == magic_constant

    rows_layer_ok = all(len(set(layers[r, :])) == n for r in range(n))
    cols_layer_ok = all(len(set(layers[:, c])) == n for c in range(n))
    diag1_layer_ok = len(set(np.diag(layers))) == n
    diag2_layer_ok = len(set(np.diag(np.fliplr(layers)))) == n

    all_passed = all([
        unique_ok,
        rows_sum_ok,
        cols_sum_ok,
        diag1_sum_ok,
        diag2_sum_ok,
        rows_layer_ok,
        cols_layer_ok,
        diag1_layer_ok,
        diag2_layer_ok,
    ])

    report: dict[str, object] = {
        "الرتبة": f"{n} × {n}",
        "القسم الهندسي": category or "غير محدد",
        "الثابت السحري (M)": magic_constant,
        "تفرد الأرقام (1..n²)": "متحقق ✓" if unique_ok else "غير متحقق ✗",
        "مجموع الصفوف": "متحقق ✓" if rows_sum_ok else "غير متحقق ✗",
        "مجموع الأعمدة": "متحقق ✓" if cols_sum_ok else "غير متحقق ✗",
        "مجموع القطر الرئيسي": f"{diag1_sum} ({'متحقق ✓' if diag1_sum_ok else 'غير متحقق ✗'})",
        "مجموع القطر الثانوي": f"{diag2_sum} ({'متحقق ✓' if diag2_sum_ok else 'غير متحقق ✗'})",
        "طبقات الصفوف": "متحقق ✓" if rows_layer_ok else "غير متحقق ✗",
        "طبقات الأعمدة": "متحقق ✓" if cols_layer_ok else "غير متحقق ✗",
        "طبقات القطر الرئيسي": "متحقق ✓" if diag1_layer_ok else "غير متحقق ✗",
        "طبقات القطر الثانوي": "متحقق ✓" if diag2_layer_ok else "غير متحقق ✗",
        "النتيجة الإجمالية": "ناجح بالكامل ✓" if all_passed else "يحتاج مراجعة ✗",
    }
    return report, layers
