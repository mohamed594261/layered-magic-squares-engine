import sys
from pathlib import Path

from src.auditor import audit_square
from src.builder import build_square
from src.exporter import export_square_to_excel


def main() -> None:
    if len(sys.argv) > 1:
        raw = sys.argv[1].strip()
    else:
        raw = input("أدخل رتبة المربع السحري (مثل 4، 5، 7، 11، 20، 100): ").strip()

    try:
        n = int(raw)
        if n < 3:
            raise ValueError("الرتبة يجب أن تكون 3 أو أكبر.")
    except ValueError as exc:
        print(f"خطأ في الإدخال: {exc}")
        sys.exit(1)

    matrix, _, _, category = build_square(n)
    report, layers = audit_square(matrix, category)

    print("\n=== تقرير الفحص الهندسي ===")
    for key, value in report.items():
        print(f"- {key}: {value}")

    out_path = Path("outputs") / f"Magic_Square_{n}x{n}.xlsx"
    saved = export_square_to_excel(matrix, layers, report, out_path)
    print(f"\nتم حفظ الملف بنجاح: {saved}")


if __name__ == "__main__":
    main()
