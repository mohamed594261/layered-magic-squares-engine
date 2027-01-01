function resolveMagicSum(data, n) {
  const raw = data?.magic_sum ?? data?.magic_constant;
  const parsed = Number(raw);
  if (Number.isFinite(parsed) && parsed > 0) {
    return parsed;
  }
  const order = Number(n) || Number(data?.n);
  return Number.isFinite(order) && order > 0
    ? (order * (order * order + 1)) / 2
    : null;
}

function normalizeSquarePayload(data, fallbackN = null) {
  const n = Number(data?.n ?? fallbackN);
  return {
    ...data,
    n,
    magic_sum: resolveMagicSum(data, n),
  };
}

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

function buildDoublyEvenMagic(size) {
  const total = size * size;
  const matrix = Array.from({ length: size }, (_, r) =>
    Array.from({ length: size }, (_, c) => {
      const val = r * size + c + 1;
      const inBlock = (r % 4 === c % 4) || ((r % 4) + (c % 4) === 3);
      return inBlock ? (total + 1 - val) : val;
    })
  );
  return matrix;
}

function buildSinglyEvenMagic(size) {
  const half = size / 2;
  const subSize = half * half;
  const sub = Array.from({ length: half }, () => Array(half).fill(0));
  let r = 0, c = Math.floor(half / 2);
  for (let k = 1; k <= subSize; k++) {
    sub[r][c] = k;
    const nr = (r - 1 + half) % half;
    const nc = (c + 1) % half;
    if (sub[nr][nc] !== 0) r = (r + 1) % half;
    else { r = nr; c = nc; }
  }

  const quadrantOffsets = [
    [0, 0],
    [2 * subSize, subSize],
    [3 * subSize, 2 * subSize],
    [subSize, 3 * subSize]
  ];

  const matrix = Array.from({ length: size }, () => Array(size).fill(0));
  for (let i = 0; i < half; i++) {
    for (let j = 0; j < half; j++) {
      const base = sub[i][j];
      matrix[i][j] = base;
      matrix[i + half][j + half] = base + subSize;
      matrix[i][j + half] = base + 2 * subSize;
      matrix[i + half][j] = base + 3 * subSize;
    }
  }

  const k = (size - 2) / 4;
  for (let i = 0; i < half; i++) {
    for (let j = 0; j < k; j++) {
      const col = (i === Math.floor(half / 2)) ? j + 1 : j;
      const tmp = matrix[i][col];
      matrix[i][col] = matrix[i + half][col];
      matrix[i + half][col] = tmp;
    }
    for (let j = 0; j < k - 1; j++) {
      const col = size - 1 - j;
      const tmp = matrix[i][col];
      matrix[i][col] = matrix[i + half][col];
      matrix[i + half][col] = tmp;
    }
  }

  const mid = Math.floor(half / 2);
  let tmp = matrix[mid][0];
  matrix[mid][0] = matrix[mid + half][0];
  matrix[mid + half][0] = tmp;

  tmp = matrix[mid][k];
  matrix[mid][k] = matrix[mid + half][k];
  matrix[mid + half][k] = tmp;

  return matrix;
}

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

  const layers = Array.from({ length: size }, (_, r) =>
    Array.from({ length: size }, (_, c) => {
      const shift = Math.floor(r / layerCount);
      return ((r + c + shift) % layerCount) + 1;
    })
  );

  let matrix;
  let category;
  let parityNote;

  if (size % 2 === 1) {
    matrix = Array.from({ length: size }, () => Array(size).fill(0));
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
    category = "فردي (Siamese محلي)";
    parityNote = "مربع سحري حقيقي (الصفوف/الأعمدة/الأقطار)";
  } else if (size % 4 === 0) {
    matrix = buildDoublyEvenMagic(size);
    category = "زوجي مضاعف لـ 4 (محلي حقيقي)";
    parityNote = "مربع سحري حقيقي (عكس الأقطار الفرعية)";
  } else {
    matrix = buildSinglyEvenMagic(size);
    category = "زوجي فردي 4k+2 (محلي حقيقي)";
    parityNote = "مربع سحري حقيقي (Strachey محلي)";
  }

  return {
    n: size,
    magic_constant: magicConstant,
    category,
    matrix,
    grid: matrix,
    layers,
    report: {
      "النتيجة الإجمالية": "غير مكتمل (الشروط الطبقية غير متحققة)",
      "المصدر": "المتصفح (GitHub Pages / ثابت)",
      "المجموع السحري": parityNote,
      "الشرط الطبقي الصارم": "غير متحقق محلياً (يحتاج محرك Python)"
    }
  };
}
async function loadSquare(n) {
  statusMsg.textContent = `جاري توليد وفحص الرتبة ${n} × ${n}...`;
  let data = null;
  let ok = false;

  try {
    const staticRes = await fetch(`./data/square_${n}.json`, { cache: "no-store" });
    const ctype = (staticRes.headers.get("content-type") || "").toLowerCase();
    if (staticRes.ok && ctype.includes("application/json")) {
      const candidate = await staticRes.json();
      if (candidate && Array.isArray(candidate.matrix) && Array.isArray(candidate.layers)) {
        data = candidate;
        ok = !candidate.error;
      }
    }
  } catch (err) {
    console.warn(`تعذر تحميل ملف JSON الجاهز للرتبة ${n}:`, err);
  }

  const isStaticHost = window.location.hostname.endsWith("github.io");

  if (!data && !isStaticHost) {
    try {
      const res = await fetch(`./api/generate?n=${encodeURIComponent(n)}`, { cache: "no-store" });
      const contentType = (res.headers.get("content-type") || "").toLowerCase();
      if (res.ok && contentType.includes("application/json")) {
        const apiData = await res.json();
        if (apiData && Array.isArray(apiData.matrix) && Array.isArray(apiData.layers)) {
          data = apiData;
          ok = !apiData.error;
        }
      }
    } catch (err) {
      console.warn(`تعذر الوصول إلى ./api/generate للرتبة ${n}:`, err);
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
  const n = data?.n;
  const overall = data.report["النتيجة الإجمالية"] || "-";
  statsCards.innerHTML = `
    <div class="stat-box"><div class="stat-label">الرتبة</div><div class="stat-value">${data.n} × ${data.n}</div></div>
    <div class="stat-box"><div class="stat-label">القسم الهندسي</div><div class="stat-value">${data.category}</div></div>
    <div class="stat-box"><div class="stat-label">الثابت السحري (M)</div><div class="stat-value">${resolveMagicSum(data, data?.n)}</div></div>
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
async function saveSquareToDatabase(data) {
  const payloadSource = data || (typeof currentData !== "undefined" ? currentData : null);
  if (!payloadSource || !payloadSource.n) {
    if (typeof setStatus === "function") setStatus("?? ???? ?????? ????? ?????? ?????.", true);
    return;
  }

  const n = Number(payloadSource.n);
  const fileName = `square_${n}.json`;
  const payload = typeof normalizeSquarePayload === "function"
    ? normalizeSquarePayload(payloadSource, n)
    : payloadSource;
  const jsonText = JSON.stringify(payload, null, 2) + "\n";

  try {
    const res = await fetch("/api/save-square", {
      method: "POST",
      headers: { "Content-Type": "application/json; charset=utf-8" },
      body: JSON.stringify({ fileName, n, payload }),
    });
    if (res.ok) {
      if (typeof setStatus === "function") {
        setStatus(`?? ??? ${fileName} ?? ????? ???????? ??????? (web/data/).`);
      }
      return;
    }
  } catch (_) {
    // Fallback to browser download on static hosts
  }

  const blob = new Blob([jsonText], { type: "application/json;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = fileName;
  a.click();
  URL.revokeObjectURL(url);
  if (typeof setStatus === "function") {
    setStatus(`?? ????? ????? ${fileName}.`);
  }
}

document.getElementById("saveDbBtn")?.addEventListener("click", () => {
  const targetData = typeof currentData !== "undefined" ? currentData : null;
  saveSquareToDatabase(targetData);
});
