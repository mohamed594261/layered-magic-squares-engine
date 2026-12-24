from pathlib import Path
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def _layer_palette(n: int) -> list[str]:
    """لوحة ألوان هادئة متكررة لتمييز الطبقات في Excel."""
    base = [
        "FFF2CC", "FCE4D6", "DDEBF7", "E2EFDA", "EDEDED",
        "E4DFEC", "D9E1F2", "F8CBAD", "C6E0B4", "FFF2DF",
    ]
    return [base[i % len(base)] for i in range(n)]


def export_square_to_excel(
    matrix: np.ndarray,
    layers: np.ndarray,
    report: dict[str, object],
    output_path: str | Path,
    fast_threshold: int = 200,
    styled_layers: bool = True,
) -> Path:
    """تصدير المصفوفة السحرية وخريطة الطبقات وتقرير الفحص إلى ملف Excel مع تسريع للرتب الكبرى."""
    n = matrix.shape[0]
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    use_write_only = n > fast_threshold
    wb = openpyxl.Workbook(write_only=use_write_only)

    thin = Side(border_style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    sum_fill = PatternFill(start_color="E8EEF5", end_color="E8EEF5", fill_type="solid")
    center_align = Alignment(horizontal="center", vertical="center")
    right_align = Alignment(horizontal="right", vertical="center")
    cell_font = Font(name="Calibri", size=10)
    sum_font = Font(name="Calibri", size=10, bold=True)
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    palette_hex = _layer_palette(n)
    fills = [
        PatternFill(start_color=hx, end_color=hx, fill_type="solid")
        for hx in palette_hex
    ]

    matrix_list = matrix.tolist()
    layers_list = layers.tolist()

    if use_write_only:
        ws1 = wb.create_sheet("المصفوفة السحرية")
        ws1.views.sheetView[0].rightToLeft = True

        for r in range(n):
            row_vals = matrix_list[r]
            row_lays = layers_list[r]
            row_cells = []
            for c in range(n):
                cell = openpyxl.cell.WriteOnlyCell(ws1, value=int(row_vals[c]))
                if styled_layers:
                    cell.fill = fills[(int(row_lays[c]) - 1) % len(fills)]
                row_cells.append(cell)

            end_col = get_column_letter(n)
            sum_cell = openpyxl.cell.WriteOnlyCell(ws1, value=f"=SUM(A{r + 1}:{end_col}{r + 1})")
            sum_cell.font = sum_font
            row_cells.append(sum_cell)
            ws1.append(row_cells)

        col_sum_cells = []
        for c in range(n):
            col_letter = get_column_letter(c + 1)
            c_cell = openpyxl.cell.WriteOnlyCell(ws1, value=f"=SUM({col_letter}1:{col_letter}{n})")
            c_cell.font = sum_font
            col_sum_cells.append(c_cell)
        ws1.append(col_sum_cells)

        ws2 = wb.create_sheet("توزيع الطبقات")
        ws2.views.sheetView[0].rightToLeft = True
        for r in range(n):
            row_lays = layers_list[r]
            row_cells = []
            for c in range(n):
                layer_num = int(row_lays[c])
                cell = openpyxl.cell.WriteOnlyCell(ws2, value=f"ط{layer_num}")
                if styled_layers:
                    cell.fill = fills[(layer_num - 1) % len(fills)]
                row_cells.append(cell)
            ws2.append(row_cells)

        ws3 = wb.create_sheet("تحليل الشروط")
        ws3.views.sheetView[0].rightToLeft = True
        h1 = openpyxl.cell.WriteOnlyCell(ws3, value="الشرط الرياضي والهندسي")
        h2 = openpyxl.cell.WriteOnlyCell(ws3, value="نتيجة الفحص")
        h1.font = header_font
        h2.font = header_font
        h1.fill = header_fill
        h2.fill = header_fill
        ws3.append([h1, h2])

        for key, val in report.items():
            k_cell = openpyxl.cell.WriteOnlyCell(ws3, value=str(key))
            v_cell = openpyxl.cell.WriteOnlyCell(ws3, value=str(val))
            ws3.append([k_cell, v_cell])

        wb.save(path)
        return path

    # الوضع القياسي للرتب الصغيرة والمتوسطة (مع حدود وتجميد ألواح وتنسيق كامل)
    ws1 = wb.active
    ws1.title = "المصفوفة السحرية"
    ws1.views.sheetView[0].rightToLeft = True

    for r in range(n):
        row_vals = matrix_list[r]
        row_lays = layers_list[r]
        for c in range(n):
            val = int(row_vals[c])
            layer_idx = (int(row_lays[c]) - 1) % len(fills)
            cell = ws1.cell(row=r + 1, column=c + 1, value=val)
            cell.alignment = center_align
            cell.border = border
            cell.font = cell_font
            if styled_layers:
                cell.fill = fills[layer_idx]

        end_col = get_column_letter(n)
        row_sum_cell = ws1.cell(row=r + 1, column=n + 1, value=f"=SUM(A{r + 1}:{end_col}{r + 1})")
        row_sum_cell.font = sum_font
        row_sum_cell.fill = sum_fill
        row_sum_cell.alignment = center_align
        row_sum_cell.border = border

    for c in range(n):
        col_letter = get_column_letter(c + 1)
        col_sum_cell = ws1.cell(row=n + 1, column=c + 1, value=f"=SUM({col_letter}1:{col_letter}{n})")
        col_sum_cell.font = sum_font
        col_sum_cell.fill = sum_fill
        col_sum_cell.alignment = center_align
        col_sum_cell.border = border

    ws1.freeze_panes = "A1"

    ws2 = wb.create_sheet("توزيع الطبقات")
    ws2.views.sheetView[0].rightToLeft = True
    for r in range(n):
        row_lays = layers_list[r]
        for c in range(n):
            layer_num = int(row_lays[c])
            cell = ws2.cell(row=r + 1, column=c + 1, value=f"ط{layer_num}")
            cell.alignment = center_align
            cell.border = border
            if styled_layers:
                cell.fill = fills[(layer_num - 1) % len(fills)]

    ws3 = wb.create_sheet("تحليل الشروط")
    ws3.views.sheetView[0].rightToLeft = True

    headers = ["الشرط الرياضي والهندسي", "نتيجة الفحص"]
    for col_idx, text in enumerate(headers, start=1):
        h_cell = ws3.cell(row=1, column=col_idx, value=text)
        h_cell.font = header_font
        h_cell.fill = header_fill
        h_cell.alignment = center_align
        h_cell.border = border

    for row_idx, (key, val) in enumerate(report.items(), start=2):
        k_cell = ws3.cell(row=row_idx, column=1, value=str(key))
        v_cell = ws3.cell(row=row_idx, column=2, value=str(val))
        k_cell.border = border
        v_cell.border = border
        k_cell.alignment = right_align
        v_cell.alignment = center_align

    ws3.column_dimensions["A"].width = 32
    ws3.column_dimensions["B"].width = 28

    col_width = 8
    for ws in (ws1, ws2):
        for col_idx in range(1, n + 2):
            ws.column_dimensions[get_column_letter(col_idx)].width = col_width
        for row_idx in range(1, n + 2):
            ws.row_dimensions[row_idx].height = 22

    wb.save(path)
    return path

def export_square_to_csv(
    matrix: np.ndarray,
    output_path: str | Path,
) -> Path:
    """تصدير سريع للمصفوفة السحرية بصيغة CSV للرتب الكبرى."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savetxt(path, matrix, fmt="%d", delimiter=",")
    return path

def export_csv_zip(
    matrix,
    layers,
    report: dict,
    output_path,
    delimiter: str = ",",
    compresslevel: int = 6,
) -> "Path":
    """تصدير المصفوفة والطبقات وتقرير التدقيق داخل ملف ZIP مضغوط للرتب الكبرى (مثل 3000 و5000)."""
    import io
    import json
    import zipfile
    from pathlib import Path
    import numpy as np

    out_path = Path(output_path)
    if out_path.suffix.lower() != ".zip":
        out_path = out_path.with_suffix(".zip")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    matrix_arr = np.asarray(matrix)
    layers_arr = np.asarray(layers)

    def _write_array_to_zip(zf: zipfile.ZipFile, arcname: str, arr: np.ndarray) -> None:
        buf = io.StringIO()
        fmt = "%d" if np.issubdtype(arr.dtype, np.integer) else "%.10g"
        np.savetxt(buf, arr, fmt=fmt, delimiter=delimiter)
        zf.writestr(arcname, buf.getvalue().encode("utf-8"))

    with zipfile.ZipFile(
        out_path,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=compresslevel,
    ) as zf:
        _write_array_to_zip(zf, "matrix.csv", matrix_arr)
        _write_array_to_zip(zf, "layers.csv", layers_arr)
        report_payload = json.dumps(report, ensure_ascii=False, indent=2).encode("utf-8")
        zf.writestr("report.json", report_payload)

    return out_path


def export_large_order_zip(
    n: int,
    matrix,
    layers,
    report: dict,
    output_dir="exports",
) -> "Path":
    """اختصار لتسمية ملف ZIP للرتب الكبرى مثل 1000 و3000 و5000."""
    from pathlib import Path

    target = Path(output_dir) / f"magic_square_{n}x{n}_bundle.zip"
    return export_csv_zip(matrix=matrix, layers=layers, report=report, output_path=target)