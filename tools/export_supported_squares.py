from __future__ import annotations

import argparse
import inspect
import json
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.auditor import audit_square  # noqa: E402
from src.builder import build_square, combine_layers_ranks  # noqa: E402


def to_py(obj: Any) -> Any:
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, dict):
        return {str(k): to_py(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_py(x) for x in obj]
    return obj


def discover_supported_orders() -> list[int]:
    """استخراج الرتب المدعومة من رسالة الخطأ في build_layers_ranks أو عبر التجربة."""
    try:
        from src.builder import build_layers_ranks

        src = inspect.getsource(build_layers_ranks)
        # يلتقط الأرقام من سطر الرسالة أو القوائم إن وُجدت
        match = re.search(r"المدعوم:\s*([^\n\"']+)", src)
        if match:
            nums = [int(x) for x in re.findall(r"\d+", match.group(1))]
            if nums:
                return sorted(set(nums))
    except Exception:
        pass

    # احتياطي: تجربة مدى شائع حتى 1000
    supported: list[int] = []
    for n in range(4, 1001):
        try:
            build_square(n)
            supported.append(n)
        except Exception:
            continue
    return supported


def verify_magic_matrix(matrix: list[list[int]], n: int) -> dict[str, Any]:
    expected_sum = n * (n * n + 1) // 2
    flat = [v for row in matrix for v in row]

    unique_ok = len(flat) == n * n and len(set(flat)) == n * n and min(flat) == 1 and max(flat) == n * n
    rows_ok = all(sum(row) == expected_sum for row in matrix)
    cols_ok = all(sum(matrix[i][j] for i in range(n)) == expected_sum for j in range(n))
    diag1_ok = sum(matrix[i][i] for i in range(n)) == expected_sum
    diag2_ok = sum(matrix[i][n - 1 - i] for i in range(n)) == expected_sum

    return {
        "expected_sum": expected_sum,
        "unique_ok": unique_ok,
        "rows_ok": rows_ok,
        "cols_ok": cols_ok,
        "diag1_ok": diag1_ok,
        "diag2_ok": diag2_ok,
        "all_ok": all([unique_ok, rows_ok, cols_ok, diag1_ok, diag2_ok]),
    }


def export_order(n: int, out_dir: Path, strict_verify: bool = True) -> tuple[bool, str]:
    matrix, layers, ranks, category = build_square(n)
    report, _ = audit_square(matrix, category=category)

    layers_arr = np.asarray(layers)
    ranks_arr = np.asarray(ranks)
    combined = combine_layers_ranks(layers_arr, ranks_arr)
    combined_list = [[int(x) for x in row] for row in combined.tolist()]

    magic_sum = n * (n * n + 1) // 2
    checks = verify_magic_matrix(combined_list, n)

    if strict_verify and not checks["all_ok"]:
        return False, f"n={n}: فشل التحقق الرياضي {checks}"

    payload = {
        "n": n,
        "magic_constant": magic_sum,
        "magic_sum": magic_sum,
        "category": to_py(category),
        "matrix": combined_list,
        "grid": combined_list,
        "layers": to_py(layers_arr),
        "ranks": to_py(ranks_arr),
        "report": to_py(report),
        "verification": checks,
    }

    out_path = out_dir / f"square_{n}.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    overall = report.get("النتيجة الإجمالية", "") if isinstance(report, dict) else ""
    return True, f"n={n} ({category}) -> {out_path.name} | audit={overall} | magic_ok={checks['all_ok']}"


def main() -> None:
    parser = argparse.ArgumentParser(description="توليد وتدقيق وحفظ ملفات square_n.json للرتب المدعومة.")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "web" / "data", help="مجلد حفظ ملفات JSON")
    parser.add_argument("--max-n", type=int, default=200, help="حد أقصى للرتبة في التوليد الجماعي (لتجنب زمن طويل جداً)")
    parser.add_argument("--orders", type=int, nargs="*", help="تحديد رتب معينة يدوياً (اختياري)")
    parser.add_argument("--allow-unverified", action="store_true", help="حفظ الملف حتى لو فشل أحد شروط التحقق")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    orders = sorted(set(args.orders)) if args.orders else [n for n in discover_supported_orders() if n <= args.max_n]

    ok_count = 0
    failed: list[str] = []

    for n in orders:
        try:
            ok, msg = export_order(n, args.out_dir, strict_verify=not args.allow_unverified)
            print(msg)
            if ok:
                ok_count += 1
            else:
                failed.append(msg)
        except Exception as exc:
            err = f"n={n}: خطأ أثناء التوليد -> {exc}"
            print(err)
            failed.append(err)

    print(f"\nالملخص: نجح {ok_count} من {len(orders)} | فشل {len(failed)}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()