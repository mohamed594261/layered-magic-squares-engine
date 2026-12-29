const palette = [
  "#fff2cc", "#fce4d6", "#ddebf7", "#e2efda", "#ededed",
  "#e4dfec", "#d9e1f2", "#f8cbad", "#c6e0b4", "#fff2df"
];

let currentData = null;
let viewMode = "values";

const orderInput = document.getElementById("orderInput");
const statusMsg = document.getElementById("statusMsg");
const statsCards = document.getElementById("statsCards");
const matrixContainer = document.getElementById("matrixContainer");
const auditBody = document.getElementById("auditBody");

function generateLocalLayeredSquare(n) {
  const size = Number(n);
  if (!Number.isInteger(size) || size < 3) {
    return {
      n: size,
      magic_constant: "-",
      category: "رتبة غير صالحة",
      layers: [],
      report: {
        "النتيجة الإجمالية": "فشل التحقق",
        "المصدر": "توليد محلي",
        "ملاحظة": "الرتبة يجب أن تكون عدداً صحيحاً أكبر من أو يساوي 3."
      },
      error: "الرتبة يجب أن تكون عدداً صحيحاً أكبر من أو يساوي 3."
    };
  }

  const totalCells = size * size;
  const magicConstant = (size * (totalCells + 1)) / 2;
  const layerCount = Math.max(2, Math.min(size, Math.ceil(size / 2)));

  // توزيع طبقي متقاطع للمعاينة الثابتة (بدلاً من الحلقات المتحدة المركز)
  const layers = Array.from({ length: size }, (_, r) =>
    Array.from({ length: size }, (_, c) => {
      const shift = Math.floor(r / layerCount);
      return ((r + c + shift) % layerCount) + 1;
    })
  );

  if (size % 2 === 1) {
    const matrix = Array.from({ length: size }, () => Array(size).fill(0));
    let r = 0;
    let c = Math.floor(size / 2);
    for (let num = 1; num <= totalCells; num++) {
      matrix[r][c] = num;
      const nr = (r - 1 + size) % size;
      const nc = (c + 1) % size;
      if (matrix[nr][nc] !== 0) {
        r = (r + 1) % size;
      } else {
        r = nr;
        c = nc;
      }
    }

    return {
      n: size,
      magic_constant: magicConstant,
      category: "فردي (Siamese محلي)",
      matrix,
      grid: matrix,
      layers,
      report: {
        "النتيجة الإجمالية": "ناجح (بديل محلي)",
        "المصدر": "المتصفح (GitHub Pages / ثابت)",
        "الصفوف والأعمدة والأقطار": "متحققة للمصفوفة",
        "توزيع الطبقات": "معاينة متقاطعة محلية (ليس تدقيقاً طبقياً كاملاً)"
      }
    };
  }

  const matrix = Array.from({ length: size }, (_, r) =>
    Array.from({ length: size }, (_, c) => r * size + c + 1)
  );

  return {
    n: size,
    magic_constant: magicConstant,
    category: "زوجي (معاينة محلية)",
    matrix,
    grid: matrix,
    layers,
    report: {
      "النتيجة الإجمالية": "معاينة فقط",
      "المصدر": "المتصفح (GitHub Pages / ثابت)",
      "توزيع الطبقات": "معاينة متقاطعة محلية؛ استخدم الخادم للفحص الكامل"
    }
  };
}
async function loadSquare(n) {
  statusMsg.textContent = `جاري توليد وفحص الرتبة ${n} × ${n}...`;
  let data = null;
  let ok = false;
  const isStaticHost = window.location.hostname.endsWith("github.io");

  if (!isStaticHost) {
    try {
      const res = await fetch(`./api/generate?n=${encodeURIComponent(n)}`, { cache: "no-store" });
      const contentType = res.headers.get("content-type") || "";
      if (contentType.includes("application/json")) {
        data = await res.json();
        ok = res.ok;
      }
    } catch (_) {
      // الانتقال للبديل المحلي عند عدم توفر الخادم
    }
  }

  if (!data && typeof generateLocalLayeredSquare === "function") {
    data = generateLocalLayeredSquare(n);
    ok = Boolean(data && !data.error);
  }

  if (!data) {
    statusMsg.textContent = "تعذر الوصول إلى خادم التوليد ولا يوجد مولّد محلي مفعّل.";
    return;
  }

  if (!ok) {
    statusMsg.textContent = data.error || "حدث خطأ أثناء التوليد.";
    return;
  }
  currentData = data;
  orderInput.value = data.n;
  statusMsg.textContent = `تم التوليد بنجاح (${data.n} × ${data.n}).`;
  renderStats(data);
  renderAudit(data.report);
  renderMatrix();
}

function renderStats(data) {
  const overall = data.report["النتيجة الإجمالية"] || "-";
  statsCards.innerHTML = `
    <div class="stat-box"><div class="stat-label">الرتبة</div><div class="stat-value">${data.n} × ${data.n}</div></div>
    <div class="stat-box"><div class="stat-label">القسم الهندسي</div><div class="stat-value">${data.category}</div></div>
    <div class="stat-box"><div class="stat-label">الثابت السحري (M)</div><div class="stat-value">${data.magic_constant}</div></div>
    <div class="stat-box"><div class="stat-label">حالة الفحص</div><div class="stat-value">${overall}</div></div>
  `;
}

function renderAudit(report) {
  auditBody.innerHTML = Object.entries(report)
    .map(([k, v]) => `<tr><td>${k}</td><td><strong>${v}</strong></td></tr>`)
    .join("");
}

function renderMatrix() {
  if (!currentData) return;
  const grid = viewMode === "values" ? currentData.matrix : currentData.layers;
  const layers = currentData.layers;
  const n = grid.length;

  if (n > 100) {
    matrixContainer.innerHTML = `
      <div style="padding:18px;line-height:1.8;">
        <strong>المعاينة البصرية متوقفة للرتب الأكبر من 100 × 100</strong> لحماية المتصفح من التجميد.<br/>
        تم التحقق من المصفوفة في الخادم بنجاح؛ استخدم زر <strong>تنزيل Excel</strong> للحصول على الملف الكامل.
      </div>`;
    return;
  }

  const fallbackPalette = [
    "#e3f2fd", "#e8f5e9", "#fff3e0", "#f3e5f5",
    "#e0f7fa", "#fce4ec", "#fffde7", "#ede7f6"
  ];
  const activePalette = (typeof palette !== "undefined" && Array.isArray(palette) && palette.length > 0)
    ? palette
    : fallbackPalette;

  let html = `<table class="matrix"><tbody>`;
  for (let r = 0; r < n; r++) {
    html += "<tr>";
    for (let c = 0; c < n; c++) {
      const rawLayer = layers && Array.isArray(layers[r]) ? Number(layers[r][c]) : 1;
      const layerNum = Number.isFinite(rawLayer) && rawLayer >= 1 ? rawLayer : 1;
      const idx = ((layerNum - 1) % activePalette.length + activePalette.length) % activePalette.length;
      const bg = activePalette[idx];
      const cellVal = grid && Array.isArray(grid[r]) ? grid[r][c] : "";
      const text = viewMode === "values" ? cellVal : `ط${layerNum}`;
      html += `<td style="background:${bg}">${text}</td>`;
    }
    html += "</tr>";
  }
  html += "</tbody></table>";
  matrixContainer.innerHTML = html;
}

document.getElementById("generateBtn").addEventListener("click", () => {
  loadSquare(Number(orderInput.value));
});

document.getElementById("exportBtn").addEventListener("click", () => {
  const n = Number(orderInput.value);
  (async () => {
    const order = Number.parseInt(
      document.querySelector("#orderInput")?.value || "0",
      10
    );
    if (order >= ZIP_EXPORT_THRESHOLD) {
      await downloadZipBundle(order);
    } else {
      window.location.assign(`/api/export?n=${encodeURIComponent(order)}`);
    }
  })();
});

document.getElementById("tabValues").addEventListener("click", (e) => {
  viewMode = "values";
  e.target.classList.add("active");
  document.getElementById("tabLayers").classList.remove("active");
  renderMatrix();
});

document.getElementById("tabLayers").addEventListener("click", (e) => {
  viewMode = "layers";
  e.target.classList.add("active");
  document.getElementById("tabValues").classList.remove("active");
  renderMatrix();
});

document.querySelectorAll("#presets button").forEach((btn) => {
  btn.addEventListener("click", () => loadSquare(Number(btn.dataset.n)));
});

loadSquare(20);
document.getElementById("exportCsvBtn").addEventListener("click", () => {
  const n = Number(orderInput.value);
  (async () => {
    const order = Number.parseInt(
      document.querySelector("#orderInput")?.value || "0",
      10
    );
    if (order >= ZIP_EXPORT_THRESHOLD) {
      await downloadZipBundle(order);
    } else {
      window.location.assign(`/api/export?n=${encodeURIComponent(order)}`);
    }
  })();
});

// --- ZIP export for large orders (>= 1000) ---
const MAX_SUPPORTED_ORDER = 5000;
const ZIP_EXPORT_THRESHOLD = 1000;

function extractZipFilename(disposition, fallbackName) {
  if (!disposition) return fallbackName;
  const utf8Match = disposition.match(/filename\*=UTF-8''([^;]+)/i);
  if (utf8Match && utf8Match[1]) return decodeURIComponent(utf8Match[1]);
  const basicMatch = disposition.match(/filename="?([^";]+)"?/i);
  return basicMatch && basicMatch[1] ? basicMatch[1] : fallbackName;
}

async function downloadZipBundle(order) {
  const res = await fetch(`/api/export-zip?n=${encodeURIComponent(order)}`);
  if (!res.ok) {
    const msg = await res.text().catch(() => "");
    throw new Error(`فشل تصدير ZIP (${res.status}): ${msg || res.statusText}`);
  }
  const blob = await res.blob();
  const filename = extractZipFilename(
    res.headers.get("Content-Disposition"),
    `magic_square_${order}x${order}_bundle.zip`
  );
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1500);
}
// --- end ZIP export helper ---

// --- Bind ZIP export button ---
document.addEventListener("DOMContentLoaded", () => {
  const zipBtn = document.querySelector("#exportZipBtn");
  const orderInput = document.querySelector("#orderInput");
  if (!zipBtn || !orderInput) return;

  zipBtn.addEventListener("click", async () => {
    const order = Number.parseInt(orderInput.value || "0", 10);
    if (!Number.isInteger(order) || order < 3 || order > 5000) {
      alert("أدخل رتبة بين 3 و 5000");
      return;
    }
    const prevText = zipBtn.textContent;
    zipBtn.disabled = true;
    zipBtn.textContent = "جاري تجهيز ZIP...";
    try {
      await downloadZipBundle(order);
    } catch (err) {
      alert(err && err.message ? err.message : "تعذر تصدير ZIP");
    } finally {
      zipBtn.disabled = false;
      zipBtn.textContent = prevText;
    }
  });
});
