import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import src.builder as b
import src.auditor as a


def test_manual_30x30_reference_strict_diag2():
    ref_path = ROOT / "matrix_30x30_text.txt"
    if not ref_path.exists():
        return
    raw = ref_path.read_text(encoding="utf-8-sig").strip()
    m = np.array([[int(x) for x in line.split()] for line in raw.splitlines()], dtype=np.int64)
    rep, sq_l = a.audit_square(m, category="30")
    rep_s, met = a.apply_strict_diag2_policy(rep, sq_l, strict_diag2=True)
    assert met["d1_uniq"] == 30
    assert met["d2_uniq"] == 30
    assert met["d2_layer_ok"] is True
    assert list(rep_s.items())[-1][0] == "??????? ?????????"


def test_eleven_orders_diag2_classification():
    expected_strict = {
        6: True,
        10: True,
        30: False,
        50: True,
        60: False,
        70: True,
        90: False,
        300: False,
        600: True,
        700: True,
        900: False,
    }
    for n, expected_ok in expected_strict.items():
        layers, ranks = b.build_layers_ranks(n)
        m = b.combine_layers_ranks(layers, ranks)
        rep, sq_l = a.audit_square(m, category=str(n))
        _, met = a.apply_strict_diag2_policy(rep, sq_l, strict_diag2=True)
        assert met["d1_uniq"] == n
        assert met["d2_layer_ok"] is expected_ok, f"Mismatch for n={n}: {met}"


def test_shift_to_target_uniform_and_remainder():
    n = 30
    layers, ranks = b.build_layers_ranks(n)
    m = b.combine_layers_ranks(layers, ranks)
    base_t = b.magic_constant(n)

    shifted, info = b.shift_to_target(m, base_t + n * 100)
    assert info["exact_uniform_shift"] is True
    assert info["shift_d"] == 100
    assert info["remainder_r"] == 0
    assert np.all(shifted.sum(axis=1) == base_t + n * 100)

    rem_info = b.compute_target_shift(n, base_t + 7)
    assert rem_info["exact_uniform_shift"] is False
    assert rem_info["remainder_r"] == 7

    try:
        b.shift_to_target(m, base_t + 7)
        assert False, "Expected ValueError for non-uniform shift"
    except ValueError:
        pass
