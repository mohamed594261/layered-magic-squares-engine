import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.auditor import audit_square
from src.builder import build_square


def test_orders_smoke() -> None:
    orders = [4, 5, 8, 20, 400]
    for n in orders:
        matrix, L, R, category = build_square(n)
        assert matrix.shape == (n, n), f"أبعاد خاطئة للرتبة {n}"
        assert L.shape == (n, n) and R.shape == (n, n), f"أبعاد L/R خاطئة للرتبة {n}"

        unique_vals = np.unique(matrix)
        assert unique_vals.size == n * n, f"تكرار في قيم المصفوفة للرتبة {n}"
        assert int(unique_vals.min()) == 1 and int(unique_vals.max()) == n * n

        report, layers = audit_square(matrix, category)
        assert layers.shape == (n, n)
        assert "النتيجة الإجمالية" in report

        if n in (4, 5, 8, 20):
            assert report["النتيجة الإجمالية"] == "ناجح بالكامل ✓", (
                f"فشل التدقيق للرتبة {n}: {report}"
            )
        print(f"OK n={n} | {category} | {report['النتيجة الإجمالية']}")


if __name__ == "__main__":
    test_orders_smoke()