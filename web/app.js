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

async function loadSquare(n) {
  statusMsg.textContent = `جاري توليد وفحص الرتبة ${n} × ${n}...`;
  const res = await fetch(`/api/generate?n=${encodeURIComponent(n)}`);
  const data = await res.json();
  if (!res.ok) {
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

  let html = `<table class="matrix"><tbody>`;
  for (let r = 0; r < n; r++) {
    html += "<tr>";
    for (let c = 0; c < n; c++) {
      const layerNum = layers[r][c];
      const bg = palette[(layerNum - 1) % palette.length];
      const text = viewMode === "values" ? grid[r][c] : `ط${layerNum}`;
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
  window.location.href = `/api/export?n=${encodeURIComponent(n)}`;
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
  window.location.href = `/api/export-csv?n=${encodeURIComponent(n)}`;
});