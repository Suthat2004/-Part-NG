 <!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NG Part & BOI-CAT Audit System (TO-BE)</title>
  <!-- Tailwind CSS -->
  <script src="https://cdn.tailwindcss.com"></script>
  <!-- Fonts: Prompt & Sarabun -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Prompt:wght@400;500;600;700&family=Sarabun:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <!-- SheetJS for .xlsx export -->
  <script src="https://cdn.sheetjs.com/xlsx-0.20.2/package/dist/xlsx.full.min.js"></script>
  <style>
    body {
      font-family: 'Sarabun', sans-serif;
      background-color: #eef2f6;
    }
    h1, h2, h3, h4, .font-heading {
      font-family: 'Prompt', sans-serif;
    }
    .table-wrap::-webkit-scrollbar {
      height: 7px;
      width: 7px;
    }
    .table-wrap::-webkit-scrollbar-thumb {
      background: #cbd5e1;
      border-radius: 9999px;
    }
    @media print {
      body * {
        visibility: hidden;
      }
      #printableLabelSection, #printableLabelSection * {
        visibility: visible;
      }
      #printableLabelSection {
        position: fixed;
        inset: 0;
        width: 100%;
        background: #ffffff !important;
        padding: 16px !important;
      }
    }
  </style>
</head>
<body class="text-slate-800 antialiased selection:bg-blue-200 selection:text-blue-950">

  <!-- Non-blocking Toast Alert -->
  <div id="toastBox" class="fixed top-4 right-4 z-50 hidden max-w-md rounded-xl border p-4 text-sm font-semibold shadow-2xl transition-all"></div>

  <!-- Confirmation Modal (replaces confirm()) -->
  <div id="confirmModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-slate-900/60 p-4 backdrop-blur-xs">
    <div class="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl">
      <h3 id="confirmTitle" class="text-lg font-bold text-slate-900">ยืนยันการดำเนินการ</h3>
      <p id="confirmDesc" class="mt-2 text-sm text-slate-600"></p>
      <div class="mt-5 flex justify-end gap-3">
        <button id="confirmCancelBtn" type="button" class="rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-100">
          ยกเลิก
        </button>
        <button id="confirmOkBtn" type="button" class="rounded-xl bg-rose-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-rose-700">
          ยืนยัน
        </button>
      </div>
    </div>
  </div>

  <!-- BOI-CAT 001-236 Master Modal -->
  <div id="boiMasterModal" class="fixed inset-0 z-40 hidden items-center justify-center bg-slate-900/60 p-3 sm:p-6 backdrop-blur-xs">
    <div class="flex max-h-[90vh] w-full max-w-4xl flex-col rounded-2xl border border-slate-200 bg-white shadow-2xl">
      <div class="flex items-center justify-between border-b border-slate-200 px-5 py-4">
        <div>
          <h3 class="text-lg font-bold text-slate-900">ตารางมาสเตอร์ BOI-CAT 001–236 &amp; ราคาต่อหน่วย (บาท)</h3>
          <p class="text-xs text-slate-500">ค้นหา กรองกลุ่ม และแก้ไขราคาต่อหน่วยได้ทันที (มีผลกับยอดคำนวณและรายงาน)</p>
        </div>
        <button type="button" onclick="closeBoiMasterModal()" class="rounded-xl border border-slate-300 px-3 py-1.5 text-sm font-bold text-slate-600 hover:bg-slate-100">
          ✕ ปิด
        </button>
      </div>
      <div class="flex flex-col gap-3 border-b border-slate-100 bg-slate-50 px-5 py-3 sm:flex-row sm:items-center sm:justify-between">
        <input id="boiSearchInput" type="text" oninput="renderBoiMasterTable()" placeholder="ค้นหารหัส (เช่น 015) หรือหมวดหมู่..."
          class="w-full sm:w-72 rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm focus:border-blue-600 outline-none" />
        <select id="boiGroupFilter" onchange="renderBoiMasterTable()" class="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm font-medium focus:border-blue-600 outline-none">
          <option value="ALL">ทุกหมวดหมู่ (001–236)</option>
          <option value="Optical Glass / Lens">001–060: Optical Glass / Lens</option>
          <option value="Ground / Polished Parts">061–120: Ground / Polished Parts</option>
          <option value="Coating & Chemical">121–180: Coating &amp; Chemical</option>
          <option value="Body / Audio / Dashcam">181–236: Body / Audio / Dashcam</option>
        </select>
      </div>
      <div class="table-wrap flex-1 overflow-auto px-5 py-3">
        <table class="w-full text-left text-sm">
          <thead class="sticky top-0 bg-slate-100 text-xs uppercase text-slate-700">
            <tr>
              <th class="px-3 py-2.5">BOI-CAT</th>
              <th class="px-3 py-2.5">กลุ่มชิ้นส่วน (Category Group)</th>
              <th class="px-3 py-2.5 text-right">ราคาต่อหน่วย (บาท)</th>
              <th class="px-3 py-2.5 text-center">บันทึก</th>
            </tr>
          </thead>
          <tbody id="boiMasterTableBody" class="divide-y divide-slate-100"></tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- Main Wrapper -->
  <div class="mx-auto max-w-7xl px-3 py-4 sm:px-6 sm:py-6">

    <!-- Header -->
    <header class="rounded-2xl bg-gradient-to-r from-slate-900 via-blue-950 to-slate-900 p-5 sm:p-6 text-white shadow-lg">
      <div class="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
        <div>
          <div class="mb-2 inline-flex flex-wrap items-center gap-2 rounded-full border border-blue-400/30 bg-blue-500/20 px-3 py-1 text-xs font-medium text-blue-200">
            <span>🏭 แผนก CL • Body • AU/AC</span>
            <span>•</span>
            <span>BOI-CAT 001–236</span>
            <span>•</span>
            <span>บันทึกอัตโนมัติในเครื่อง (localStorage)</span>
          </div>
          <h1 class="text-xl sm:text-2xl lg:text-3xl font-bold tracking-tight">NG Part &amp; BOI-CAT Audit System (TO-BE)</h1>
          <p class="mt-1 text-xs sm:text-sm text-slate-300">
            ระบบจัดการของเสียแยกขั้นตอนรับเข้า (ดักซ้ำ 3 เงื่อนไข) • สแกน Part นับยอดลงกล่อง &amp; สร้าง QR • เบิกคืน Production &amp; iPad Audit • รายงานผลต่าง Excel/CSV
          </p>
        </div>

        <!-- Quick Utility Actions -->
        <div class="flex flex-wrap gap-2">
          <button type="button" onclick="openBoiMasterModal()" class="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2.5 text-xs sm:text-sm font-semibold text-white shadow hover:bg-indigo-500 transition">
            <span>📘 มาสเตอร์ BOI-CAT</span>
          </button>
          <button type="button" onclick="seedDemoData()" class="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-2.5 text-xs sm:text-sm font-semibold text-white shadow hover:bg-emerald-500 transition">
            <span>⚡ โหลดข้อมูลตัวอย่าง</span>
          </button>
          <button type="button" onclick="backupStateJson()" class="inline-flex items-center gap-1.5 rounded-xl bg-slate-700 border border-slate-500 px-3.5 py-2.5 text-xs sm:text-sm font-semibold text-white hover:bg-slate-600 transition">
            <span>💾 สำรอง JSON</span>
          </button>
          <label class="inline-flex cursor-pointer items-center gap-1.5 rounded-xl bg-slate-700 border border-slate-500 px-3.5 py-2.5 text-xs sm:text-sm font-semibold text-white hover:bg-slate-600 transition">
            <span>📂 กู้คืน JSON</span>
            <input type="file" accept=".json,application/json" onchange="restoreStateJson(event)" class="hidden" />
          </label>
          <button type="button" onclick="confirmResetSession()" class="inline-flex items-center gap-1.5 rounded-xl bg-rose-600/90 px-3.5 py-2.5 text-xs sm:text-sm font-semibold text-white shadow hover:bg-rose-600 transition">
            <span>🗑️ รีเซ็ตระบบ</span>
          </button>
        </div>
      </div>
    </header>

    <!-- Top 5 KPI Cards -->
    <section class="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
      <div class="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
        <p class="text-xs font-semibold text-slate-500">ยอดสแกนรับเข้ารวม</p>
        <p id="kpiTotalReceived" class="mt-1 font-heading text-2xl font-bold text-blue-700">0</p>
        <p id="kpiReceivedCount" class="mt-0.5 text-[11px] text-slate-400">0 รอบรับเข้า</p>
      </div>
      <div class="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
        <p class="text-xs font-semibold text-slate-500">ยอดสแกนนับลงกล่องรวม</p>
        <p id="kpiTotalBoxScanned" class="mt-1 font-heading text-2xl font-bold text-emerald-700">0</p>
        <p id="kpiBoxCount" class="mt-0.5 text-[11px] text-slate-400">0 กล่อง QR</p>
      </div>
      <div class="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
        <p class="text-xs font-semibold text-slate-500">ผลต่าง (สแกนกล่อง - รับเข้า)</p>
        <p id="kpiVariance" class="mt-1 font-heading text-2xl font-bold text-slate-800">+0</p>
        <p id="kpiVarianceNote" class="mt-0.5 text-[11px] text-slate-500">ยอดตรงกัน</p>
      </div>
      <div class="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
        <p class="text-xs font-semibold text-slate-500">ดักคีย์ซ้ำ (3 เงื่อนไข)</p>
        <p id="kpiDupBlocked" class="mt-1 font-heading text-2xl font-bold text-amber-600">0</p>
        <p class="mt-0.5 text-[11px] text-slate-400">ครั้งที่บล็อกอัตโนมัติ</p>
      </div>
      <div class="col-span-2 sm:col-span-1 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
        <p class="text-xs font-semibold text-slate-500">ยอดเบิกคืน / Rework</p>
        <p id="kpiReclaimedQty" class="mt-1 font-heading text-2xl font-bold text-purple-700">0</p>
        <p id="kpiNetRemaining" class="mt-0.5 text-[11px] text-slate-500">คงเหลือสุทธิ 0 ชิ้น</p>
      </div>
    </section>

    <!-- Navigation Tabs -->
    <nav class="mt-5 flex gap-2 overflow-x-auto rounded-2xl border border-slate-200 bg-white p-2 shadow-sm">
      <button type="button" id="tabBtn-receive" onclick="switchTab('receive')" class="nav-tab shrink-0 rounded-xl px-4 py-3 text-sm font-semibold transition">
        1. สแกนรับเข้า (กันซ้ำ 3 เงื่อนไข)
      </button>
      <button type="button" id="tabBtn-scan" onclick="switchTab('scan')" class="nav-tab shrink-0 rounded-xl px-4 py-3 text-sm font-semibold transition">
        2. สแกน Part นับยอด &amp; สร้าง QR
      </button>
      <button type="button" id="tabBtn-audit" onclick="switchTab('audit')" class="nav-tab shrink-0 rounded-xl px-4 py-3 text-sm font-semibold transition">
        3. เบิกคืน &amp; iPad Audit
      </button>
      <button type="button" id="tabBtn-report" onclick="switchTab('report')" class="nav-tab shrink-0 rounded-xl px-4 py-3 text-sm font-semibold transition">
        4. รายงาน &amp; ส่งออก Excel/CSV
      </button>
      <button type="button" id="tabBtn-baseline" onclick="switchTab('baseline')" class="nav-tab shrink-0 rounded-xl px-4 py-3 text-sm font-semibold transition">
        📊 ภาพรวม 3 แผนก (AS-IS)
      </button>
    </nav>

    <!-- ===================================================================== -->
    <!-- TAB 1: สแกนรับเข้า (RECEIVING / KEY-IN + 3-FACTOR DUPLICATE CHECK) -->
    <!-- ===================================================================== -->
    <section id="tab-receive" class="tab-section mt-4 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
      <div class="flex flex-col gap-3 border-b border-slate-100 pb-4 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <h2 class="text-lg sm:text-xl font-bold text-slate-900">ขั้นตอนที่ 1: สแกน / คีย์รับเข้าตามรอบที่ Production ส่ง</h2>
          <p class="text-xs sm:text-sm text-slate-500">
            แยกขั้นตอนรับเข้าออกจากนับลงกล่อง • ดักซ้ำพร้อมกัน: <strong>Part Number + วัน/เวลาที่คีย์ + จำนวน</strong> • ระบุวันที่คีย์ไว้เผื่อ Production เบิกคืน
          </p>
        </div>
        <div class="flex items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5">
          <label for="dupWindowMins" class="text-xs font-bold text-slate-700 whitespace-nowrap">
            หน้าต่างเวลาซ้ำ: <span id="dupWindowLabel" class="text-blue-700">±5 นาที</span>
          </label>
          <input id="dupWindowMins" type="range" min="1" max="30" value="5" oninput="updateDupWindowLabel()" class="w-28 accent-blue-600 cursor-pointer" />
        </div>
      </div>

      <form id="receiveForm" onsubmit="onReceiveSubmit(event)" class="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-12">
        <div class="lg:col-span-4">
          <label for="recPartInput" class="mb-1 block text-xs font-bold text-slate-700">Part Number (สแกนบาร์โค้ดหรือพิมพ์) *</label>
          <input id="recPartInput" type="text" required autocomplete="off" placeholder="ยิงสแกนหรือพิมพ์ เช่น PN-CL-8821"
            class="w-full rounded-xl border border-slate-300 px-3.5 py-3 text-base font-bold uppercase text-slate-900 focus:border-blue-600 focus:ring-2 focus:ring-blue-100 outline-none" />
        </div>

        <div class="lg:col-span-2">
          <label for="recDeptInput" class="mb-1 block text-xs font-bold text-slate-700">แผนก Production</label>
          <select id="recDeptInput" class="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-base font-semibold focus:border-blue-600 outline-none">
            <option value="CL">CL</option>
            <option value="Body">Body</option>
            <option value="AU/AC">AU/AC</option>
          </select>
        </div>

        <div class="lg:col-span-3">
          <label for="recBoiInput" class="mb-1 block text-xs font-bold text-slate-700">รหัส BOI-CAT (001–236)</label>
          <select id="recBoiInput" class="boi-select w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-sm font-semibold focus:border-blue-600 outline-none"></select>
        </div>

        <div class="lg:col-span-3">
          <label for="recQtyInput" class="mb-1 block text-xs font-bold text-slate-700">จำนวนรับเข้า (ชิ้น) *</label>
          <input id="recQtyInput" type="number" min="1" value="1" required
            class="w-full rounded-xl border border-slate-300 px-3.5 py-3 text-base font-bold text-blue-700 focus:border-blue-600 outline-none" />
        </div>

        <div class="lg:col-span-3">
          <label for="recDateInput" class="mb-1 block text-xs font-bold text-slate-700">วันที่คีย์ (ระบุหน้ากล่อง/เบิกคืน)</label>
          <input id="recDateInput" type="date" required class="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm font-semibold focus:border-blue-600 outline-none" />
        </div>

        <div class="lg:col-span-3">
          <label for="recTimeInput" class="mb-1 block text-xs font-bold text-slate-700">เวลาที่คีย์/สแกนรับ</label>
          <div class="flex gap-2">
            <input id="recTimeInput" type="time" step="1" required class="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm font-semibold focus:border-blue-600 outline-none" />
            <button type="button" onclick="setNowOnReceiveForm()" class="shrink-0 rounded-xl border border-slate-300 bg-slate-100 px-3 py-2 text-xs font-bold text-slate-700 hover:bg-slate-200">
              ตอนนี้
            </button>
          </div>
        </div>

        <div class="sm:col-span-2 lg:col-span-6 flex items-end">
          <button type="submit" class="w-full rounded-xl bg-blue-600 px-5 py-3 text-base font-bold text-white shadow-md hover:bg-blue-700 active:scale-[0.99] transition">
            ✅ บันทึกยอดสแกน / คีย์รับเข้า
          </button>
        </div>
      </form>

      <!-- Duplicate Alert Box -->
      <div id="dupAlertBox" class="mt-4 hidden rounded-2xl border-2 border-amber-400 bg-amber-50 p-4 sm:p-5">
        <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <span class="inline-block rounded-lg bg-amber-500 px-2.5 py-0.5 text-xs font-bold text-white">🚫 บล็อกรายการซ้ำอัตโนมัติ (3-Factor)</span>
            <h3 class="mt-1 text-base font-bold text-amber-950">พบข้อมูลซ้ำพร้อมกัน: Part Number + วัน/เวลาที่คีย์ + จำนวน</h3>
            <p id="dupAlertMessage" class="mt-1 text-sm text-amber-900"></p>
          </div>
          <div class="flex shrink-0 flex-wrap gap-2">
            <button type="button" onclick="overrideDuplicateSave()" class="rounded-xl bg-amber-600 px-4 py-2.5 text-sm font-bold text-white hover:bg-amber-700">
              ยืนยันบันทึกซ้ำ
            </button>
            <button type="button" onclick="dismissDuplicateAlert()" class="rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-bold text-slate-700 hover:bg-slate-100">
              ยกเลิก
            </button>
          </div>
        </div>
      </div>

      <!-- Filter Bar for Receiving Log -->
      <div class="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h3 class="text-base font-bold text-slate-900">ประวัติการสแกน / คีย์รับเข้า</h3>
        <div class="flex flex-wrap gap-2">
          <input id="filterRecPart" type="text" oninput="renderReceiveLogTable()" placeholder="🔍 ค้นหา Part Number..."
            class="rounded-xl border border-slate-300 px-3 py-2 text-sm uppercase focus:border-blue-600 outline-none" />
          <select id="filterRecDept" onchange="renderReceiveLogTable()" class="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm font-medium focus:border-blue-600 outline-none">
            <option value="ALL">ทุกแผนก</option>
            <option value="CL">CL</option>
            <option value="Body">Body</option>
            <option value="AU/AC">AU/AC</option>
          </select>
          <input id="filterRecDate" type="date" onchange="renderReceiveLogTable()"
            class="rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-blue-600 outline-none" />
          <button type="button" onclick="resetReceiveFilters()" class="rounded-xl border border-slate-200 bg-slate-100 px-3 py-2 text-xs font-bold text-slate-600 hover:bg-slate-200">
            ล้างตัวกรอง
          </button>
        </div>
      </div>

      <div class="table-wrap mt-3 overflow-x-auto rounded-xl border border-slate-200">
        <table class="w-full text-left text-sm">
          <thead class="bg-slate-50 text-xs uppercase text-slate-600 border-b border-slate-200">
            <tr>
              <th class="px-3.5 py-3">วันเวลาที่คีย์</th>
              <th class="px-3.5 py-3">วันที่คีย์</th>
              <th class="px-3.5 py-3">Part Number</th>
              <th class="px-3.5 py-3">แผนก</th>
              <th class="px-3.5 py-3">BOI-CAT</th>
              <th class="px-3.5 py-3 text-right">ยอดรับเข้า</th>
              <th class="px-3.5 py-3 text-right">มูลค่า (฿)</th>
              <th class="px-3.5 py-3">สถานะ</th>
              <th class="px-3.5 py-3 text-center">ลบ</th>
            </tr>
          </thead>
          <tbody id="receiveLogBody" class="divide-y divide-slate-100"></tbody>
        </table>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 2: สแกน Part นับยอด & สร้าง QR (BOX COUNTING & QR LABEL) -->
    <!-- ===================================================================== -->
    <section id="tab-scan" class="tab-section hidden mt-4">
      <div class="grid grid-cols-1 gap-5 lg:grid-cols-12">

        <!-- Left: Box Count Scanner & Variance -->
        <div class="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
          <h2 class="text-lg sm:text-xl font-bold text-slate-900">ขั้นตอนที่ 2: สแกน Part Number นับยอดลงกล่อง &amp; สร้าง QR</h2>
          <p class="text-xs sm:text-sm text-slate-500">
            สแกน/กรอก Part Number เพื่อสะสมยอดลงกล่อง เทียบกับยอดรับเข้าตาม (แผนก + BOI-CAT + วันที่คีย์) แบบเรียลไทม์
          </p>

          <div class="mt-4 grid grid-cols-1 gap-3 rounded-xl border border-slate-200 bg-slate-50 p-3.5 sm:grid-cols-2 lg:grid-cols-4">
            <div>
              <label for="scanBoxIdInput" class="mb-1 block text-xs font-bold text-slate-700">รหัสกล่อง (Box ID)</label>
              <input id="scanBoxIdInput" type="text" value="BOX-001" oninput="updateScanVarianceUI()"
                class="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm font-bold uppercase focus:border-emerald-600 outline-none" />
            </div>
            <div>
              <label for="scanDeptInput" class="mb-1 block text-xs font-bold text-slate-700">แผนก</label>
              <select id="scanDeptInput" onchange="updateScanVarianceUI()" class="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm font-semibold focus:border-emerald-600 outline-none">
                <option value="CL">CL</option>
                <option value="Body">Body</option>
                <option value="AU/AC">AU/AC</option>
              </select>
            </div>
            <div>
              <label for="scanBoiInput" class="mb-1 block text-xs font-bold text-slate-700">รหัส BOI-CAT</label>
              <select id="scanBoiInput" onchange="updateScanVarianceUI()" class="boi-select w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm font-semibold focus:border-emerald-600 outline-none"></select>
            </div>
            <div>
              <label for="scanKeyDateInput" class="mb-1 block text-xs font-bold text-slate-700">วันที่คีย์ (ติดกล่อง)</label>
              <input id="scanKeyDateInput" type="date" onchange="updateScanVarianceUI()" class="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm font-semibold focus:border-emerald-600 outline-none" />
            </div>
          </div>

          <form id="partCountForm" onsubmit="onPartCountSubmit(event)" class="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-12">
            <div class="sm:col-span-6">
              <label for="countPartInput" class="mb-1 block text-xs font-bold text-slate-700">สแกน / กรอก Part Number นับลงกล่อง *</label>
              <input id="countPartInput" type="text" required autocomplete="off" placeholder="ยิงบาร์โค้ด Part Number..."
                class="w-full rounded-xl border-2 border-emerald-400 px-3.5 py-3 text-base font-bold uppercase focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100 outline-none" />
            </div>
            <div class="sm:col-span-3">
              <label for="countQtyInput" class="mb-1 block text-xs font-bold text-slate-700">จำนวนต่อสแกน</label>
              <input id="countQtyInput" type="number" min="1" value="1" required
                class="w-full rounded-xl border border-slate-300 px-3 py-3 text-base font-bold text-emerald-700 focus:border-emerald-600 outline-none" />
            </div>
            <div class="sm:col-span-3 flex items-end">
              <button type="submit" class="w-full rounded-xl bg-emerald-600 px-4 py-3 text-base font-bold text-white shadow hover:bg-emerald-700 active:scale-[0.99] transition">
                + สแกนนับยอด
              </button>
            </div>
          </form>

          <!-- Variance Comparison Box -->
          <div class="mt-5 rounded-2xl border border-slate-200 bg-slate-50 p-4">
            <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
              <span class="text-xs font-bold uppercase text-slate-600">เทียบยอดกลุ่ม (แผนก + BOI-CAT + วันที่คีย์)</span>
              <span id="groupVarianceBadge" class="rounded-full bg-slate-200 px-3 py-1 text-xs font-bold text-slate-700">รอข้อมูล</span>
            </div>
            <div class="grid grid-cols-3 gap-3 text-center">
              <div class="rounded-xl border border-slate-200 bg-white p-3">
                <p class="text-xs text-slate-500">ยอดรับเข้าอ้างอิง</p>
                <p id="grpRefReceived" class="mt-1 font-heading text-xl sm:text-2xl font-bold text-blue-700">0</p>
              </div>
              <div class="rounded-xl border border-slate-200 bg-white p-3">
                <p class="text-xs text-slate-500">ยอดสแกนนับกลุ่มนี้</p>
                <p id="grpBoxScanned" class="mt-1 font-heading text-xl sm:text-2xl font-bold text-emerald-700">0</p>
              </div>
              <div class="rounded-xl border border-slate-200 bg-white p-3">
                <p class="text-xs text-slate-500">ผลต่าง (สแกน - รับ)</p>
                <p id="grpVarianceDiff" class="mt-1 font-heading text-xl sm:text-2xl font-bold text-slate-800">+0</p>
              </div>
            </div>

            <button type="button" onclick="createBoxQrLabel()" class="mt-4 w-full rounded-xl bg-slate-900 px-5 py-3.5 text-base font-bold text-white shadow-md hover:bg-blue-950 active:scale-[0.99] transition">
              🏷️ สร้าง QR Code ประจำกล่อง (ระบุวันที่คีย์ติดหน้ากล่อง)
            </button>
          </div>

          <h3 class="mt-5 text-sm font-bold text-slate-800">รายการสแกน Part Number นับลงกล่อง</h3>
          <div class="table-wrap mt-2 overflow-x-auto rounded-xl border border-slate-200">
            <table class="w-full text-left text-sm">
              <thead class="bg-slate-50 text-xs uppercase text-slate-600 border-b border-slate-200">
                <tr>
                  <th class="px-3 py-2.5">เวลา</th>
                  <th class="px-3 py-2.5">Box ID</th>
                  <th class="px-3 py-2.5">แผนก / BOI</th>
                  <th class="px-3 py-2.5">วันที่คีย์</th>
                  <th class="px-3 py-2.5">Part Number</th>
                  <th class="px-3 py-2.5 text-right">จำนวน</th>
                  <th class="px-3 py-2.5 text-center">ลบ</th>
                </tr>
              </thead>
              <tbody id="partCountLogBody" class="divide-y divide-slate-100"></tbody>
            </table>
          </div>
        </div>

        <!-- Right: Offline-Ready SVG/Canvas QR Label -->
        <div class="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm flex flex-col justify-between">
          <div>
            <div class="flex items-center justify-between gap-2">
              <h2 class="text-lg sm:text-xl font-bold text-slate-900">ฉลาก QR Code หน้ากล่อง</h2>
              <button type="button" onclick="window.print()" class="rounded-xl border border-slate-300 bg-slate-50 px-3 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100">
                🖨️ พิมพ์ป้ายแปะกล่อง
              </button>
            </div>
            <p class="mt-1 text-xs sm:text-sm text-slate-500">สร้าง QR Code ภายในเครื่อง (ไม่ต้องพึ่งอินเทอร์เน็ตภายนอก) ระบุวันที่คีย์เพื่ออ้างอิงเบิกคืน</p>

            <div class="mt-3">
              <label for="qrSelectDropdown" class="mb-1 block text-xs font-bold text-slate-700">เลือกกล่อง QR ที่สร้างไว้</label>
              <select id="qrSelectDropdown" onchange="renderQrLabelCard()" class="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm font-semibold focus:border-blue-600 outline-none"></select>
            </div>

            <div id="printableLabelSection" class="mt-4 rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 p-5">
              <div id="qrEmptyPlaceholder" class="py-14 text-center text-sm text-slate-400">
                ยังไม่มี QR Code ประจำกล่อง<br />สแกน Part Number แล้วกด "สร้าง QR Code ประจำกล่อง"
              </div>

              <div id="qrLabelCard" class="hidden">
                <div class="flex flex-col items-center border-b border-slate-200 pb-4">
                  <div id="qrGraphicContainer" class="rounded-xl border border-slate-200 bg-white p-3 shadow-xs"></div>
                  <p id="qrCardBoxId" class="mt-2.5 font-heading text-xl font-bold text-slate-900"></p>
                  <span id="qrCardDiffPill" class="mt-1 rounded-full px-3 py-0.5 text-xs font-bold"></span>
                </div>

                <div class="mt-4 space-y-2 text-sm">
                  <div class="flex justify-between">
                    <span class="text-slate-500">แผนก / รหัส BOI-CAT:</span>
                    <span id="qrCardDeptBoi" class="font-bold text-slate-900"></span>
                  </div>
                  <div class="flex justify-between rounded-lg bg-amber-100 px-3 py-1.5">
                    <span class="font-bold text-amber-950">📅 วันที่คีย์ (เบิกคืน):</span>
                    <span id="qrCardKeyDate" class="font-bold text-amber-950"></span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-slate-500">ยอดสแกนนับลงกล่อง:</span>
                    <span id="qrCardScannedQty" class="font-bold text-emerald-700"></span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-slate-500">ยอดรับเข้าอ้างอิง:</span>
                    <span id="qrCardRefQty" class="font-semibold text-blue-700"></span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-slate-500">ผลต่าง (สแกน - รับ):</span>
                    <span id="qrCardDiffText" class="font-bold"></span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-slate-500">มูลค่าประมาณการ:</span>
                    <span id="qrCardValueText" class="font-bold text-slate-900"></span>
                  </div>
                  <div class="border-t border-slate-200 pt-2">
                    <span class="block text-xs text-slate-500">รายการ Part ที่สแกนในกล่อง:</span>
                    <span id="qrCardPartsText" class="text-xs font-semibold text-slate-700 break-words"></span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 3: เบิกคืน & iPad Audit (RECLAIM & AUDIT VERIFICATION) -->
    <!-- ===================================================================== -->
    <section id="tab-audit" class="tab-section hidden mt-4 space-y-5">

      <!-- Sub-section A: Production Reclaim / Return -->
      <div class="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
        <h2 class="text-lg sm:text-xl font-bold text-slate-900">3A. บันทึกการเบิกคืนของ Production (Production Reclaim / Return)</h2>
        <p class="text-xs sm:text-sm text-slate-500">
          อ้างอิงตามวันที่คีย์ แผนก รหัส BOI-CAT และรหัสกล่อง เพื่อหักยอดเบิกคืนออกจากยอดคงเหลือสุทธิอย่างโปร่งใส
        </p>

        <form id="reclaimForm" onsubmit="onReclaimSubmit(event)" class="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-12">
          <div class="lg:col-span-2">
            <label for="reclaimDateInput" class="mb-1 block text-xs font-bold text-slate-700">วันที่คีย์ *</label>
            <input id="reclaimDateInput" type="date" required class="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm font-semibold focus:border-purple-600 outline-none" />
          </div>
          <div class="lg:col-span-2">
            <label for="reclaimDeptInput" class="mb-1 block text-xs font-bold text-slate-700">แผนก</label>
            <select id="reclaimDeptInput" class="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm font-semibold focus:border-purple-600 outline-none">
              <option value="CL">CL</option>
              <option value="Body">Body</option>
              <option value="AU/AC">AU/AC</option>
            </select>
          </div>
          <div class="lg:col-span-2">
            <label for="reclaimBoiInput" class="mb-1 block text-xs font-bold text-slate-700">BOI-CAT</label>
            <select id="reclaimBoiInput" class="boi-select w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm font-semibold focus:border-purple-600 outline-none"></select>
          </div>
          <div class="lg:col-span-2">
            <label for="reclaimBoxInput" class="mb-1 block text-xs font-bold text-slate-700">Box ID (ถ้ามี)</label>
            <input id="reclaimBoxInput" type="text" placeholder="เช่น BOX-001" class="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm font-semibold uppercase focus:border-purple-600 outline-none" />
          </div>
          <div class="lg:col-span-2">
            <label for="reclaimQtyInput" class="mb-1 block text-xs font-bold text-slate-700">จำนวนเบิกคืน *</label>
            <input id="reclaimQtyInput" type="number" min="1" value="1" required class="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm font-bold text-purple-700 focus:border-purple-600 outline-none" />
          </div>
          <div class="lg:col-span-2 flex items-end">
            <button type="submit" class="w-full rounded-xl bg-purple-600 px-4 py-2.5 text-sm font-bold text-white shadow hover:bg-purple-700 transition">
              ↩️ บันทึกเบิกคืน
            </button>
          </div>
          <div class="sm:col-span-2 lg:col-span-12">
            <label for="reclaimReasonInput" class="mb-1 block text-xs font-bold text-slate-700">เหตุผล / หมายเหตุการเบิกคืน</label>
            <input id="reclaimReasonInput" type="text" placeholder="เช่น Production เบิกคืนไปตรวจสอบซ้ำ / แก้ไขงาน / คัดแยกใหม่"
              class="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-purple-600 outline-none" />
          </div>
        </form>

        <div class="table-wrap mt-4 overflow-x-auto rounded-xl border border-slate-200">
          <table class="w-full text-left text-sm">
            <thead class="bg-slate-50 text-xs uppercase text-slate-600 border-b border-slate-200">
              <tr>
                <th class="px-3.5 py-2.5">เวลาบันทึก</th>
                <th class="px-3.5 py-2.5">วันที่คีย์</th>
                <th class="px-3.5 py-2.5">แผนก / BOI</th>
                <th class="px-3.5 py-2.5">Box ID</th>
                <th class="px-3.5 py-2.5 text-right">จำนวนเบิกคืน</th>
                <th class="px-3.5 py-2.5">เหตุผล</th>
                <th class="px-3.5 py-2.5 text-center">ลบ</th>
              </tr>
            </thead>
            <tbody id="reclaimLogBody" class="divide-y divide-slate-100"></tbody>
          </table>
        </div>
      </div>

      <!-- Sub-section B: iPad Audit Verification -->
      <div class="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
        <h2 class="text-lg sm:text-xl font-bold text-slate-900">3B. iPad ตรวจนับหน้ากล่อง (Audit Verification)</h2>
        <p class="text-xs sm:text-sm text-slate-500">
          เทียบยอดใน QR Code กล่องกับยอดที่ตรวจนับจริงหน้ากล่อง บันทึกสถานะ PASS / MISMATCH และหมายเหตุผู้ตรวจ
        </p>

        <div class="mt-4 grid grid-cols-1 gap-4 rounded-2xl border border-slate-200 bg-slate-50 p-4 lg:grid-cols-12">
          <div class="lg:col-span-5">
            <label for="auditBoxSelect" class="mb-1 block text-xs font-bold text-slate-700">เลือกกล่อง QR ที่ต้องการตรวจนับ</label>
            <select id="auditBoxSelect" onchange="onAuditBoxChange()" class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-3 text-sm font-semibold focus:border-blue-600 outline-none"></select>
          </div>
          <div class="lg:col-span-7">
            <label for="auditQrPasteInput" class="mb-1 block text-xs font-bold text-slate-700">หรือวาง/ยิงข้อมูล QR Code หน้ากล่อง</label>
            <input id="auditQrPasteInput" type="text" oninput="onAuditQrPaste(this.value)" placeholder='สแกน QR เช่น {"box_id":"BOX-001",...} หรือพิมพ์ Box ID'
              class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-3 text-sm focus:border-blue-600 outline-none" />
          </div>

          <div class="lg:col-span-4 rounded-xl border border-slate-200 bg-white p-4">
            <p class="text-xs text-slate-500">ยอดใน QR Code กล่อง (ชิ้น)</p>
            <p id="auditExpectedQty" class="mt-1 font-heading text-3xl font-bold text-blue-700">0</p>
            <p id="auditSelectedInfo" class="mt-1 text-xs text-slate-500">ยังไม่ได้เลือกกล่อง</p>
          </div>

          <div class="lg:col-span-4 rounded-xl border border-slate-200 bg-white p-4">
            <label for="auditActualQty" class="mb-1 block text-xs font-bold text-slate-700">ยอดตรวจนับจริงหน้ากล่อง (ชิ้น)</label>
            <input id="auditActualQty" type="number" min="0" value="0"
              class="w-full rounded-xl border-2 border-blue-400 px-3.5 py-2.5 font-heading text-2xl font-bold text-slate-900 focus:border-blue-600 outline-none" />
          </div>

          <div class="lg:col-span-4 rounded-xl border border-slate-200 bg-white p-4">
            <label for="auditNoteInput" class="mb-1 block text-xs font-bold text-slate-700">หมายเหตุผู้ตรวจ (Auditor Notes)</label>
            <input id="auditNoteInput" type="text" placeholder="เช่น นับครบถ้วน / ขาด 2 ชิ้น"
              class="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm focus:border-blue-600 outline-none" />
          </div>

          <div class="lg:col-span-12">
            <button type="button" onclick="onAuditSubmit()" class="w-full rounded-xl bg-blue-600 px-5 py-3.5 text-base font-bold text-white shadow-md hover:bg-blue-700 active:scale-[0.99] transition">
              📋 บันทึกผลการตรวจนับ Audit
            </button>
          </div>
        </div>

        <div class="table-wrap mt-4 overflow-x-auto rounded-xl border border-slate-200">
          <table class="w-full text-left text-sm">
            <thead class="bg-slate-50 text-xs uppercase text-slate-600 border-b border-slate-200">
              <tr>
                <th class="px-3.5 py-2.5">เวลาตรวจ</th>
                <th class="px-3.5 py-2.5">Box ID</th>
                <th class="px-3.5 py-2.5">แผนก / BOI</th>
                <th class="px-3.5 py-2.5">วันที่คีย์</th>
                <th class="px-3.5 py-2.5 text-right">ยอด QR</th>
                <th class="px-3.5 py-2.5 text-right">ยอดนับจริง</th>
                <th class="px-3.5 py-2.5 text-right">ผลต่าง</th>
                <th class="px-3.5 py-2.5 text-center">สถานะ</th>
                <th class="px-3.5 py-2.5">หมายเหตุ</th>
              </tr>
            </thead>
            <tbody id="auditLogBody" class="divide-y divide-slate-100"></tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 4: รายงาน & ส่งออก Excel/CSV (VARIANCE SUMMARY & EXPORT) -->
    <!-- ===================================================================== -->
    <section id="tab-report" class="tab-section hidden mt-4 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
      <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 class="text-lg sm:text-xl font-bold text-slate-900">ขั้นตอนที่ 4: รายงานสรุปผลต่าง &amp; ส่งออก Excel / CSV</h2>
          <p class="text-xs sm:text-sm text-slate-500">
            จัดกลุ่มตาม แผนก + BOI-CAT + วันที่คีย์ เทียบยอดรับเข้า ยอดสแกนกล่อง เบิกคืน คงเหลือสุทธิ ผลต่าง และมูลค่าบาท
          </p>
        </div>
        <div class="flex flex-wrap gap-2.5">
          <button type="button" onclick="exportToExcel()" class="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-3 text-sm font-bold text-white shadow hover:bg-emerald-700 transition">
            📥 ส่งออก Excel (.xlsx)
          </button>
          <button type="button" onclick="exportToCsv()" class="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-3 text-sm font-bold text-slate-700 hover:bg-slate-50 transition">
            📄 ส่งออก CSV
          </button>
        </div>
      </div>

      <div class="table-wrap mt-5 overflow-x-auto rounded-xl border border-slate-200">
        <table class="w-full text-left text-sm">
          <thead class="bg-slate-50 text-xs uppercase text-slate-600 border-b border-slate-200">
            <tr>
              <th class="px-3.5 py-3">แผนก</th>
              <th class="px-3.5 py-3">BOI-CAT</th>
              <th class="px-3.5 py-3">วันที่คีย์</th>
              <th class="px-3.5 py-3 text-right">รับเข้า</th>
              <th class="px-3.5 py-3 text-right">สแกนกล่อง</th>
              <th class="px-3.5 py-3 text-right">เบิกคืน</th>
              <th class="px-3.5 py-3 text-right">คงเหลือสุทธิ</th>
              <th class="px-3.5 py-3 text-right">ผลต่าง</th>
              <th class="px-3.5 py-3 text-right">มูลค่าสุทธิ (฿)</th>
            </tr>
          </thead>
          <tbody id="summaryReportBody" class="divide-y divide-slate-100"></tbody>
        </table>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 5: ภาพรวม 3 แผนก (AS-IS BASELINE) -->
    <!-- ===================================================================== -->
    <section id="tab-baseline" class="tab-section hidden mt-4">
      <div class="grid grid-cols-1 gap-5 lg:grid-cols-12">
        <div class="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
          <h2 class="text-lg font-bold text-slate-900">ภาพรวมของเสีย 3 เดือน แยกตามแผนก (AS-IS Baseline)</h2>
          <p class="mt-1 text-xs sm:text-sm text-slate-500">ข้อมูลอ้างอิงเดือนที่ 1–3 ของแผนก CL, Body และ AU/AC</p>
          <div class="table-wrap mt-4 overflow-x-auto rounded-xl border border-slate-200">
            <table class="w-full text-left text-sm">
              <thead class="bg-slate-50 text-xs uppercase text-slate-600 border-b border-slate-200">
                <tr>
                  <th class="px-4 py-3">แผนก</th>
                  <th class="px-4 py-3 text-right">เดือน 1</th>
                  <th class="px-4 py-3 text-right">เดือน 2</th>
                  <th class="px-4 py-3 text-right">เดือน 3</th>
                  <th class="px-4 py-3 text-right">รวม (ชิ้น)</th>
                  <th class="px-4 py-3 text-right">มูลค่าประมาณ (฿)</th>
                </tr>
              </thead>
              <tbody id="baselineTableBody" class="divide-y divide-slate-100"></tbody>
            </table>
          </div>
        </div>
        <div class="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-sm">
          <h2 class="text-lg font-bold text-slate-900">กราฟเปรียบเทียบยอดของเสีย 3 เดือน</h2>
          <div id="baselineBars" class="mt-5 space-y-5"></div>
        </div>
      </div>
    </section>

  </div>

  <script>
    // =========================================================================
    // 1. PURE JS QR CODE MATRIX ENCODER (OFFLINE-CAPABLE SVG RENDERER)
    // =========================================================================
    // Compact byte-mode QR generator supporting versions 1..10 (low/medium ECC)
    const PureQR = (() => {
      // GF(256) arithmetic for Reed-Solomon ECC
      const EXP = new Array(512);
      const LOG = new Array(256);
      (() => {
        let x = 1;
        for (let i = 0; i < 255; i++) {
          EXP[i] = x;
          LOG[x] = i;
          x <<= 1;
          if (x & 0x100) x ^= 0x11d;
        }
        for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
      })();

      function gfMul(a, b) {
        if (a === 0 || b === 0) return 0;
        return EXP[(LOG[a] + LOG[b]) % 255];
      }

      function rsGeneratorPoly(ecLen) {
        let poly = [1];
        for (let i = 0; i < ecLen; i++) {
          const next = new Array(poly.length + 1).fill(0);
          const factor = EXP[i];
          for (let j = 0; j < poly.length; j++) {
            next[j] ^= poly[j];
            next[j + 1] ^= gfMul(poly[j], factor);
          }
          poly = next;
        }
        return poly;
      }

      function rsEncode(dataBytes, ecLen) {
        const gen = rsGeneratorPoly(ecLen);
        const msg = dataBytes.concat(new Array(ecLen).fill(0));
        for (let i = 0; i < dataBytes.length; i++) {
          const coef = msg[i];
          if (coef !== 0) {
            for (let j = 0; j < gen.length; j++) {
              msg[i + j] ^= gfMul(gen[j], coef);
            }
          }
        }
        return msg.slice(dataBytes.length);
      }

      // Version capacities (L level) for versions 1..6 (byte mode)
      const VERSIONS = [
        { ver: 1, totalCodewords: 26, ecCodewords: 7, align: [] },
        { ver: 2, totalCodewords: 44, ecCodewords: 10, align: [6, 18] },
        { ver: 3, totalCodewords: 70, ecCodewords: 15, align: [6, 22] },
        { ver: 4, totalCodewords: 100, ecCodewords: 20, align: [6, 26] },
        { ver: 5, totalCodewords: 134, ecCodewords: 26, align: [6, 30] },
        { ver: 6, totalCodewords: 172, ecCodewords: 36, align: [6, 34] }
      ];

      function toUtf8Bytes(str) {
        return Array.from(new TextEncoder().encode(str));
      }

      function chooseVersion(byteLen) {
        for (const v of VERSIONS) {
          const dataCap = v.totalCodewords - v.ecCodewords;
          // 4 bits mode + 8 bits count (v1-9) + data bits
          const maxBytes = Math.floor((dataCap * 8 - 12) / 8);
          if (byteLen <= maxBytes) return v;
        }
        return VERSIONS[VERSIONS.length - 1];
      }

      function buildBitStream(bytes, vSpec) {
        const bits = [];
        const pushBits = (val, len) => {
          for (let i = len - 1; i >= 0; i--) bits.push((val >> i) & 1);
        };
        // Byte mode indicator = 0100
        pushBits(0b0100, 4);
        const usableBytes = Math.min(bytes.length, vSpec.totalCodewords - vSpec.ecCodewords - 2);
        pushBits(usableBytes, 8);
        for (let i = 0; i < usableBytes; i++) pushBits(bytes[i], 8);

        const totalDataBits = (vSpec.totalCodewords - vSpec.ecCodewords) * 8;
        const termLen = Math.min(4, totalDataBits - bits.length);
        pushBits(0, termLen);
        while (bits.length % 8 !== 0) bits.push(0);

        const padBytes = [0xec, 0x11];
        let padIdx = 0;
        while (bits.length < totalDataBits) {
          pushBits(padBytes[padIdx % 2], 8);
          padIdx++;
        }

        const dataCodewords = [];
        for (let i = 0; i < bits.length; i += 8) {
          let b = 0;
          for (let j = 0; j < 8; j++) b = (b << 1) | bits[i + j];
          dataCodewords.push(b);
        }
        const ecCodewords = rsEncode(dataCodewords, vSpec.ecCodewords);
        return dataCodewords.concat(ecCodewords);
      }

      function createMatrix(vSpec) {
        const size = 17 + vSpec.ver * 4;
        const grid = Array.from({ length: size }, () => new Array(size).fill(null));
        const reserved = Array.from({ length: size }, () => new Array(size).fill(false));

        const placeFinder = (r0, c0) => {
          for (let r = -1; r <= 7; r++) {
            for (let c = -1; c <= 7; c++) {
              const rr = r0 + r;
              const cc = c0 + c;
              if (rr < 0 || rr >= size || cc < 0 || cc >= size) continue;
              const inBorder = r === 0 || r === 6 || c === 0 || c === 6;
              const inCenter = r >= 2 && r <= 4 && c >= 2 && c <= 4;
              const isDark = r >= 0 && r <= 6 && c >= 0 && c <= 6 && (inBorder || inCenter);
              grid[rr][cc] = isDark ? 1 : 0;
              reserved[rr][cc] = true;
            }
          }
        };

        placeFinder(0, 0);
        placeFinder(0, size - 7);
        placeFinder(size - 7, 0);

        // Timing patterns
        for (let i = 8; i < size - 8; i++) {
          const val = i % 2 === 0 ? 1 : 0;
          if (!reserved[6][i]) { grid[6][i] = val; reserved[6][i] = true; }
          if (!reserved[i][6]) { grid[i][6] = val; reserved[i][6] = true; }
        }

        // Alignment patterns for v >= 2
        if (vSpec.align.length > 0) {
          const coords = vSpec.align;
          for (const r of coords) {
            for (const c of coords) {
              if (reserved[r][c]) continue;
              for (let dr = -2; dr <= 2; dr++) {
                for (let dc = -2; dc <= 2; dc++) {
                  const isDark = Math.abs(dr) === 2 || Math.abs(dc) === 2 || (dr === 0 && dc === 0);
                  grid[r + dr][c + dc] = isDark ? 1 : 0;
                  reserved[r + dr][c + dc] = true;
                }
              }
            }
          }
        }

        // Dark module
        grid[size - 8][8] = 1;
        reserved[size - 8][8] = true;

        // Reserve format info cells
        for (let i = 0; i < 9; i++) {
          if (i < size) { reserved[8][i] = true; reserved[i][8] = true; }
        }
        for (let i = 0; i < 8; i++) {
          reserved[8][size - 1 - i] = true;
          reserved[size - 1 - i][8] = true;
        }

        return { grid, reserved, size };
      }

      function placeCodewords(ctx, codewords) {
        const { grid, reserved, size } = ctx;
        const bitList = [];
        for (const cw of codewords) {
          for (let i = 7; i >= 0; i--) bitList.push((cw >> i) & 1);
        }

        let bitIdx = 0;
        let upward = true;
        for (let col = size - 1; col >= 1; col -= 2) {
          if (col === 6) col = 5;
          for (let count = 0; count < size; count++) {
            const row = upward ? size - 1 - count : count;
            for (const cOffset of [0, -1]) {
              const c = col + cOffset;
              if (c < 0 || reserved[row][c]) continue;
              const rawBit = bitIdx < bitList.length ? bitList[bitIdx++] : 0;
              // Mask 0: (row + col) % 2 === 0
              const masked = (row + c) % 2 === 0 ? rawBit ^ 1 : rawBit;
              grid[row][c] = masked;
            }
          }
          upward = !upward;
        }
      }

      // Format info for ECC L (01) + Mask 0 (000) -> 111011111000100
      function writeFormatInfo(ctx) {
        const { grid, size } = ctx;
        const fmtBits = [1,1,1,0,1,1,1,1,1,0,0,0,1,0,0];
        const coordsA = [[8,0],[8,1],[8,2],[8,3],[8,4],[8,5],[8,7],[8,8],[7,8],[5,8],[4,8],[3,8],[2,8],[1,8],[0,8]];
        coordsA.forEach(([r, c], idx) => { grid[r][c] = fmtBits[idx]; });
        for (let i = 0; i < 7; i++) grid[size - 1 - i][8] = fmtBits[i];
        for (let i = 7; i < 15; i++) grid[8][size - 15 + i] = fmtBits[i];
      }

      function toSvg(text, pxSize = 176) {
        const bytes = toUtf8Bytes(String(text || 'BOX-000'));
        const vSpec = chooseVersion(bytes.length);
        const codewords = buildBitStream(bytes, vSpec);
        const ctx = createMatrix(vSpec);
        placeCodewords(ctx, codewords);
        writeFormatInfo(ctx);

        const quiet = 4;
        const totalCells = ctx.size + quiet * 2;
        let rects = '';
        for (let r = 0; r < ctx.size; r++) {
          for (let c = 0; c < ctx.size; c++) {
            if (ctx.grid[r][c] === 1) {
              rects += `<rect x="${c + quiet}" y="${r + quiet}" width="1" height="1" fill="#0f172a"/>`;
            }
          }
        }
        return `<svg xmlns="http://www.w3.org/2000/svg" width="${pxSize}" height="${pxSize}" viewBox="0 0 ${totalCells} ${totalCells}" shape-rendering="crispEdges"><rect width="${totalCells}" height="${totalCells}" fill="#ffffff"/>${rects}</svg>`;
      }

      return { toSvg };
    })();

    // =========================================================================
    // 2. MASTER DATA & STATE MANAGEMENT
    // =========================================================================
    const STORAGE_KEY = 'ng_part_boi_audit_tobe_prod_v1';

    const ASIS_DATA = [
      { dept: 'CL', name: 'ผลิตเลนส์กล้องถ่ายรูป', m1: 4689, m2: 4236, m3: 4756, total: 13681, avgPrice: 545.86 },
      { dept: 'Body', name: 'ผลิตตัวกล้องถ่ายรูป', m1: 2367, m2: 2156, m3: 2653, total: 7176, avgPrice: 797.39 },
      { dept: 'AU/AC', name: 'เครื่องเสียง / กล้องติดรถยนต์', m1: 1246, m2: 1438, m3: 1356, total: 4040, avgPrice: 653.22 }
    ];

    function generateDefaultBoiMaster() {
      const list = [];
      for (let i = 1; i <= 236; i++) {
        const code = String(i).padStart(3, '0');
        let group = '';
        let unitPrice = 0;
        if (i <= 60) {
          group = 'Optical Glass / Lens';
          unitPrice = Number((185 + ((i * 37) % 465) + ((i * 11) % 100) / 100).toFixed(2));
        } else if (i <= 120) {
          group = 'Ground / Polished Parts';
          unitPrice = Number((320 + ((i * 53) % 620) + ((i * 19) % 100) / 100).toFixed(2));
        } else if (i <= 180) {
          group = 'Coating & Chemical';
          unitPrice = Number((125 + ((i * 29) % 350) + ((i * 7) % 100) / 100).toFixed(2));
        } else {
          group = 'Body / Audio / Dashcam';
          unitPrice = Number((260 + ((i * 41) % 940) + ((i * 17) % 100) / 100).toFixed(2));
        }
        list.push({ code, group, unitPrice });
      }
      return list;
    }

    let state = {
      boiMaster: generateDefaultBoiMaster(),
      receives: [],
      partScans: [],
      qrBoxes: [],
      reclaims: [],
      audits: [],
      dupBlockedCount: 0
    };

    let pendingDuplicateObj = null;
    let modalConfirmAction = null;

    function getBoiPrice(code) {
      const found = state.boiMaster.find((b) => b.code === code);
      return found ? Number(found.unitPrice) : 0;
    }

    function persistState() {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      } catch (err) {
        console.error('Failed to save to localStorage:', err);
        showToast('ไม่สามารถบันทึกลงพื้นที่จัดเก็บของเบราว์เซอร์ได้', 'error');
      }
    }

    function hydrateState() {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) return;
        const parsed = JSON.parse(raw);
        state = {
          boiMaster: Array.isArray(parsed.boiMaster) && parsed.boiMaster.length === 236
            ? parsed.boiMaster
            : generateDefaultBoiMaster(),
          receives: Array.isArray(parsed.receives) ? parsed.receives : [],
          partScans: Array.isArray(parsed.partScans) ? parsed.partScans : [],
          qrBoxes: Array.isArray(parsed.qrBoxes) ? parsed.qrBoxes : [],
          reclaims: Array.isArray(parsed.reclaims) ? parsed.reclaims : [],
          audits: Array.isArray(parsed.audits) ? parsed.audits : [],
          dupBlockedCount: Number(parsed.dupBlockedCount) || 0
        };
      } catch (err) {
        console.error('Failed to parse localStorage:', err);
      }
    }

    // =========================================================================
    // 3. UI UTILITIES (TOAST, MODAL, DATE/TIME, TABS)
    // =========================================================================
    function showToast(msg, type = 'info') {
      const box = document.getElementById('toastBox');
      const map = {
        success: 'border-emerald-300 bg-emerald-50 text-emerald-950',
        warning: 'border-amber-300 bg-amber-50 text-amber-950',
        error: 'border-rose-300 bg-rose-50 text-rose-950',
        info: 'border-blue-300 bg-blue-50 text-blue-950'
      };
      box.className = `fixed top-4 right-4 z-50 max-w-md rounded-xl border p-4 text-sm font-semibold shadow-2xl ${map[type] || map.info}`;
      box.textContent = msg;
      box.classList.remove('hidden');
      clearTimeout(window.__toastTimeout);
      window.__toastTimeout = setTimeout(() => box.classList.add('hidden'), 4000);
    }

    function askConfirm(title, desc, cb) {
      document.getElementById('confirmTitle').textContent = title;
      document.getElementById('confirmDesc').textContent = desc;
      modalConfirmAction = cb;
      const m = document.getElementById('confirmModal');
      m.classList.remove('hidden');
      m.classList.add('flex');
    }

    function closeConfirmDialog() {
      const m = document.getElementById('confirmModal');
      m.classList.add('hidden');
      m.classList.remove('flex');
      modalConfirmAction = null;
    }

    document.getElementById('confirmCancelBtn').addEventListener('click', closeConfirmDialog);
    document.getElementById('confirmOkBtn').addEventListener('click', () => {
      if (typeof modalConfirmAction === 'function') modalConfirmAction();
      closeConfirmDialog();
    });

    function todayISO() {
      const d = new Date();
      return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    }

    function nowTimeHMS() {
      const d = new Date();
      return [
        String(d.getHours()).padStart(2, '0'),
        String(d.getMinutes()).padStart(2, '0'),
        String(d.getSeconds()).padStart(2, '0')
      ].join(':');
    }

    function setNowOnReceiveForm() {
      document.getElementById('recDateInput').value = todayISO();
      document.getElementById('recTimeInput').value = nowTimeHMS();
    }

    function populateAllBoiDropdowns() {
      const html = state.boiMaster
        .map((b) => `<option value="${b.code}">BOI-${b.code} | ${b.group} (฿${Number(b.unitPrice).toFixed(2)})</option>`)
        .join('');
      document.querySelectorAll('.boi-select').forEach((sel) => {
        const prev = sel.value;
        sel.innerHTML = html;
        if (prev && state.boiMaster.some((b) => b.code === prev)) sel.value = prev;
      });
    }

    function switchTab(tabKey) {
      document.querySelectorAll('.tab-section').forEach((sec) => sec.classList.add('hidden'));
      document.querySelectorAll('.nav-tab').forEach((btn) => {
        btn.classList.remove('bg-blue-600', 'text-white', 'shadow');
        btn.classList.add('text-slate-600', 'hover:bg-slate-100');
      });
      document.getElementById(`tab-${tabKey}`).classList.remove('hidden');
      const active = document.getElementById(`tabBtn-${tabKey}`);
      active.classList.remove('text-slate-600', 'hover:bg-slate-100');
      active.classList.add('bg-blue-600', 'text-white', 'shadow');

      if (tabKey === 'receive') setTimeout(() => document.getElementById('recPartInput').focus(), 60);
      if (tabKey === 'scan') {
        updateScanVarianceUI();
        setTimeout(() => document.getElementById('countPartInput').focus(), 60);
      }
      if (tabKey === 'audit') {
        renderAuditBoxDropdown();
        renderReclaimTable();
        renderAuditTable();
      }
      if (tabKey === 'report') renderSummaryReport();
      if (tabKey === 'baseline') renderBaselineSection();
    }

    // =========================================================================
    // 4. BOI-CAT 001-236 MASTER MODAL
    // =========================================================================
    function openBoiMasterModal() {
      document.getElementById('boiMasterModal').classList.remove('hidden');
      document.getElementById('boiMasterModal').classList.add('flex');
      renderBoiMasterTable();
    }

    function closeBoiMasterModal() {
      document.getElementById('boiMasterModal').classList.add('hidden');
      document.getElementById('boiMasterModal').classList.remove('flex');
      populateAllBoiDropdowns();
      refreshAllUI();
    }

    function renderBoiMasterTable() {
      const q = document.getElementById('boiSearchInput').value.trim().toLowerCase();
      const grp = document.getElementById('boiGroupFilter').value;
      const tbody = document.getElementById('boiMasterTableBody');

      const filtered = state.boiMaster.filter((b) => {
        const matchGrp = grp === 'ALL' || b.group === grp;
        const matchQ = !q || b.code.includes(q) || b.group.toLowerCase().includes(q) || `boi-${b.code}`.includes(q);
        return matchGrp && matchQ;
      });

      tbody.innerHTML = filtered
        .map(
          (b) => `
          <tr class="hover:bg-slate-50">
            <td class="px-3 py-2 font-bold text-slate-900">BOI-${b.code}</td>
            <td class="px-3 py-2 text-xs text-slate-600">${b.group}</td>
            <td class="px-3 py-2 text-right">
              <input id="priceInput-${b.code}" type="number" step="0.01" min="0" value="${Number(b.unitPrice).toFixed(2)}"
                class="w-28 rounded-lg border border-slate-300 px-2.5 py-1 text-right text-sm font-semibold focus:border-blue-600 outline-none" />
            </td>
            <td class="px-3 py-2 text-center">
              <button type="button" onclick="saveSingleBoiPrice('${b.code}')" class="rounded-lg bg-blue-600 px-2.5 py-1 text-xs font-bold text-white hover:bg-blue-700">
                บันทึก
              </button>
            </td>
          </tr>
        `
        )
        .join('');
    }

    function saveSingleBoiPrice(code) {
      const inp = document.getElementById(`priceInput-${code}`);
      const newVal = parseFloat(inp.value);
      if (isNaN(newVal) || newVal < 0) {
        showToast('กรุณากรอกราคาต่อหน่วยให้ถูกต้อง', 'error');
        return;
      }
      const item = state.boiMaster.find((b) => b.code === code);
      if (item) {
        item.unitPrice = Number(newVal.toFixed(2));
        // Recalculate receiving values for matching BOI code
        state.receives.forEach((r) => {
          if (r.boiCat === code) {
            r.unitPrice = item.unitPrice;
            r.totalValue = Number((item.unitPrice * Number(r.qty)).toFixed(2));
          }
        });
        persistState();
        showToast(`อัปเดตราคา BOI-${code} เป็น ฿${item.unitPrice.toFixed(2)} แล้ว`, 'success');
      }
    }

    // =========================================================================
    // 5. TAB 1: RECEIVING & 3-FACTOR DUPLICATE CHECK
    // =========================================================================
    function updateDupWindowLabel() {
      const m = document.getElementById('dupWindowMins').value;
      document.getElementById('dupWindowLabel').textContent = `±${m} นาที`;
    }

    function findThreeFactorDuplicate(partNo, dept, qty, keyDate, keyTime, windowMins) {
      const normTime = keyTime.length === 5 ? `${keyTime}:00` : keyTime;
      const targetMs = new Date(`${keyDate}T${normTime}`).getTime();
      if (isNaN(targetMs)) return null;

      const maxDiffMs = windowMins * 60 * 1000;
      for (let i = state.receives.length - 1; i >= 0; i--) {
        const rec = state.receives[i];
        if (rec.partNo === partNo && rec.dept === dept && Number(rec.qty) === Number(qty)) {
          const recNormTime = rec.keyTime.length === 5 ? `${rec.keyTime}:00` : rec.keyTime;
          const recMs = new Date(`${rec.keyDate}T${recNormTime}`).getTime();
          if (!isNaN(recMs) && Math.abs(targetMs - recMs) <= maxDiffMs) {
            return rec;
          }
        }
      }
      return null;
    }

    function onReceiveSubmit(e) {
      e.preventDefault();
      const partEl = document.getElementById('recPartInput');
      const partNo = partEl.value.trim().toUpperCase();
      if (!partNo) {
        showToast('กรุณาสแกนหรือกรอก Part Number ก่อนบันทึก', 'error');
        partEl.focus();
        return;
      }

      const dept = document.getElementById('recDeptInput').value;
      const boiCat = document.getElementById('recBoiInput').value;
      const qty = Math.max(1, parseInt(document.getElementById('recQtyInput').value, 10) || 1);
      const keyDate = document.getElementById('recDateInput').value || todayISO();
      const rawTime = document.getElementById('recTimeInput').value || nowTimeHMS();
      const keyTime = rawTime.length === 5 ? `${rawTime}:00` : rawTime;
      const windowMins = parseInt(document.getElementById('dupWindowMins').value, 10) || 5;

      const unitPrice = getBoiPrice(boiCat);
      const candidate = {
        id: `RCV-${Date.now()}-${Math.floor(Math.random() * 1000)}`,
        partNo,
        dept,
        boiCat,
        qty,
        keyDate,
        keyTime,
        unitPrice,
        totalValue: Number((unitPrice * qty).toFixed(2)),
        status: 'ปกติ'
      };

      const dup = findThreeFactorDuplicate(partNo, dept, qty, keyDate, keyTime, windowMins);
      if (dup) {
        state.dupBlockedCount += 1;
        persistState();
        updateTopKpis();
        pendingDuplicateObj = candidate;
        document.getElementById('dupAlertMessage').textContent =
          `Part "${partNo}" • แผนก ${dept} • จำนวน ${qty} ชิ้น • ตรงกับรายการเดิมเวลา ${dup.keyDate} ${dup.keyTime} (ภายใน ±${windowMins} นาที)`;
        document.getElementById('dupAlertBox').classList.remove('hidden');
        showToast('🚫 ดักซ้ำ 3 เงื่อนไขอัตโนมัติ! ตรวจสอบหรือกด "ยืนยันบันทึกซ้ำ"', 'warning');
        return;
      }

      state.receives.push(candidate);
      persistState();
      partEl.value = '';
      document.getElementById('recQtyInput').value = 1;
      setNowOnReceiveForm();
      partEl.focus();
      refreshAllUI();
      showToast(`✅ บันทึกรับเข้า: ${partNo} (${dept} • BOI-${boiCat} • ${qty} ชิ้น)`, 'success');
    }

    function overrideDuplicateSave() {
      if (!pendingDuplicateObj) return;
      pendingDuplicateObj.status = 'ยืนยันซ้ำ (Override)';
      state.receives.push(pendingDuplicateObj);
      pendingDuplicateObj = null;
      document.getElementById('dupAlertBox').classList.add('hidden');
      document.getElementById('recPartInput').value = '';
      document.getElementById('recPartInput').focus();
      persistState();
      refreshAllUI();
      showToast('⚠️ บันทึกรายการซ้ำด้วยสถานะ "ยืนยันซ้ำ (Override)" แล้ว', 'warning');
    }

    function dismissDuplicateAlert() {
      pendingDuplicateObj = null;
      document.getElementById('dupAlertBox').classList.add('hidden');
      document.getElementById('recPartInput').value = '';
      document.getElementById('recPartInput').focus();
    }

    function deleteReceiveItem(id) {
      askConfirm('ลบรายการรับเข้า', 'ยืนยันลบรายการรับเข้านี้ใช่หรือไม่?', () => {
        state.receives = state.receives.filter((r) => r.id !== id);
        persistState();
        refreshAllUI();
        showToast('ลบรายการรับเข้าเรียบร้อยแล้ว', 'info');
      });
    }

    function resetReceiveFilters() {
      document.getElementById('filterRecPart').value = '';
      document.getElementById('filterRecDept').value = 'ALL';
      document.getElementById('filterRecDate').value = '';
      renderReceiveLogTable();
    }

    function renderReceiveLogTable() {
      const tbody = document.getElementById('receiveLogBody');
      const fPart = document.getElementById('filterRecPart').value.trim().toUpperCase();
      const fDept = document.getElementById('filterRecDept').value;
      const fDate = document.getElementById('filterRecDate').value;

      const rows = state.receives
        .slice()
        .reverse()
        .filter((r) => {
          const okPart = !fPart || r.partNo.includes(fPart);
          const okDept = fDept === 'ALL' || r.dept === fDept;
          const okDate = !fDate || r.keyDate === fDate;
          return okPart && okDept && okDate;
        });

      if (rows.length === 0) {
        tbody.innerHTML = `<tr><td colspan="9" class="px-4 py-8 text-center text-slate-400">ยังไม่มีข้อมูลการรับเข้า</td></tr>`;
        return;
      }

      tbody.innerHTML = rows
        .map((r) => {
          const isOv = r.status.includes('Override');
          const pill = isOv
            ? 'bg-amber-100 text-amber-900 border border-amber-300'
            : 'bg-blue-50 text-blue-700 border border-blue-200';
          return `
            <tr class="hover:bg-slate-50">
              <td class="px-3.5 py-2.5 text-xs text-slate-600">${r.keyDate} ${r.keyTime}</td>
              <td class="px-3.5 py-2.5 font-semibold text-slate-900">${r.keyDate}</td>
              <td class="px-3.5 py-2.5 font-bold text-slate-900">${r.partNo}</td>
              <td class="px-3.5 py-2.5 font-medium">${r.dept}</td>
              <td class="px-3.5 py-2.5"><span class="rounded bg-slate-100 px-2 py-0.5 text-xs font-bold">BOI-${r.boiCat}</span></td>
              <td class="px-3.5 py-2.5 text-right font-bold text-blue-700">${Number(r.qty).toLocaleString()}</td>
              <td class="px-3.5 py-2.5 text-right">${Number(r.totalValue).toLocaleString('en-US', { minimumFractionDigits: 2 })}</td>
              <td class="px-3.5 py-2.5"><span class="rounded-full px-2.5 py-0.5 text-xs font-bold ${pill}">${r.status}</span></td>
              <td class="px-3.5 py-2.5 text-center">
                <button type="button" onclick="deleteReceiveItem('${r.id}')" class="rounded-lg px-2 py-1 text-xs font-bold text-rose-600 hover:bg-rose-50">ลบ</button>
              </td>
            </tr>
          `;
        })
        .join('');
    }

    // =========================================================================
    // 6. TAB 2: PART COUNT SCANNING, VARIANCE & QR LABEL
    // =========================================================================
    function nextBoxCode() {
      return `BOX-${String(state.qrBoxes.length + 1).padStart(3, '0')}`;
    }

    function onPartCountSubmit(e) {
      e.preventDefault();
      const partInput = document.getElementById('countPartInput');
      const partNo = partInput.value.trim().toUpperCase();
      if (!partNo) {
        showToast('กรุณาสแกนหรือกรอก Part Number', 'error');
        partInput.focus();
        return;
      }

      const boxId = document.getElementById('scanBoxIdInput').value.trim().toUpperCase() || nextBoxCode();
      const dept = document.getElementById('scanDeptInput').value;
      const boiCat = document.getElementById('scanBoiInput').value;
      const keyDate = document.getElementById('scanKeyDateInput').value || todayISO();
      const qty = Math.max(1, parseInt(document.getElementById('countQtyInput').value, 10) || 1);

      state.partScans.push({
        id: `SCN-${Date.now()}-${Math.floor(Math.random() * 1000)}`,
        scanTime: `${todayISO()} ${nowTimeHMS()}`,
        boxId,
        dept,
        boiCat,
        keyDate,
        partNo,
        qty
      });

      persistState();
      partInput.value = '';
      document.getElementById('countQtyInput').value = 1;
      partInput.focus();
      refreshAllUI();
      showToast(`✅ สแกนนับ ${partNo} (+${qty} ชิ้น) ในกล่อง ${boxId}`, 'success');
    }

    function deletePartScanItem(id) {
      state.partScans = state.partScans.filter((s) => s.id !== id);
      persistState();
      refreshAllUI();
      showToast('ลบรายการสแกนนับแล้ว', 'info');
    }

    function computeGroupMetrics(dept, boiCat, keyDate) {
      const receivedQty = state.receives
        .filter((r) => r.dept === dept && r.boiCat === boiCat && r.keyDate === keyDate)
        .reduce((acc, r) => acc + Number(r.qty), 0);

      const scannedQty = state.partScans
        .filter((s) => s.dept === dept && s.boiCat === boiCat && s.keyDate === keyDate)
        .reduce((acc, s) => acc + Number(s.qty), 0);

      return {
        receivedQty,
        scannedQty,
        variance: scannedQty - receivedQty
      };
    }

    function updateScanVarianceUI() {
      const dept = document.getElementById('scanDeptInput').value;
      const boiCat = document.getElementById('scanBoiInput').value;
      const keyDate = document.getElementById('scanKeyDateInput').value || todayISO();

      const { receivedQty, scannedQty, variance } = computeGroupMetrics(dept, boiCat, keyDate);
      document.getElementById('grpRefReceived').textContent = receivedQty.toLocaleString();
      document.getElementById('grpBoxScanned').textContent = scannedQty.toLocaleString();

      const diffEl = document.getElementById('grpVarianceDiff');
      const badgeEl = document.getElementById('groupVarianceBadge');
      diffEl.textContent = `${variance >= 0 ? '+' : ''}${variance.toLocaleString()}`;

      if (receivedQty === 0 && scannedQty === 0) {
        diffEl.className = 'mt-1 font-heading text-xl sm:text-2xl font-bold text-slate-700';
        badgeEl.className = 'rounded-full bg-slate-200 px-3 py-1 text-xs font-bold text-slate-700';
        badgeEl.textContent = 'ยังไม่มีข้อมูลกลุ่มนี้';
      } else if (variance === 0) {
        diffEl.className = 'mt-1 font-heading text-xl sm:text-2xl font-bold text-emerald-700';
        badgeEl.className = 'rounded-full bg-emerald-100 px-3 py-1 text-xs font-bold text-emerald-800';
        badgeEl.textContent = '✅ ตรงกับยอดรับเข้า (0)';
      } else if (variance > 0) {
        diffEl.className = 'mt-1 font-heading text-xl sm:text-2xl font-bold text-amber-600';
        badgeEl.className = 'rounded-full bg-amber-100 px-3 py-1 text-xs font-bold text-amber-800';
        badgeEl.textContent = `⚠️ เกินยอดรับเข้า (+${variance})`;
      } else {
        diffEl.className = 'mt-1 font-heading text-xl sm:text-2xl font-bold text-rose-600';
        badgeEl.className = 'rounded-full bg-rose-100 px-3 py-1 text-xs font-bold text-rose-800';
        badgeEl.textContent = `⚠️ ขาดจากยอดรับเข้า (${variance})`;
      }
    }

    function renderPartCountTable() {
      const tbody = document.getElementById('partCountLogBody');
      const rows = state.partScans.slice().reverse();
      if (rows.length === 0) {
        tbody.innerHTML = `<tr><td colspan="7" class="px-4 py-6 text-center text-slate-400">ยังไม่มีรายการสแกน Part Number นับลงกล่อง</td></tr>`;
        return;
      }
      tbody.innerHTML = rows
        .map(
          (s) => `
          <tr class="hover:bg-slate-50">
            <td class="px-3 py-2 text-xs text-slate-500">${s.scanTime}</td>
            <td class="px-3 py-2 font-bold text-slate-900">${s.boxId}</td>
            <td class="px-3 py-2 text-xs">${s.dept} / BOI-${s.boiCat}</td>
            <td class="px-3 py-2 text-xs font-semibold text-slate-700">${s.keyDate}</td>
            <td class="px-3 py-2 font-bold text-emerald-800">${s.partNo}</td>
            <td class="px-3 py-2 text-right font-bold text-emerald-700">+${Number(s.qty).toLocaleString()}</td>
            <td class="px-3 py-2 text-center">
              <button type="button" onclick="deletePartScanItem('${s.id}')" class="rounded-lg px-2 py-1 text-xs font-bold text-rose-600 hover:bg-rose-50">ลบ</button>
            </td>
          </tr>
        `
        )
        .join('');
    }

    function createBoxQrLabel() {
      const boxId = document.getElementById('scanBoxIdInput').value.trim().toUpperCase() || nextBoxCode();
      const dept = document.getElementById('scanDeptInput').value;
      const boiCat = document.getElementById('scanBoiInput').value;
      const keyDate = document.getElementById('scanKeyDateInput').value || todayISO();

      const matchingScans = state.partScans.filter(
        (s) => s.boxId === boxId && s.dept === dept && s.boiCat === boiCat && s.keyDate === keyDate
      );
      const boxQty = matchingScans.reduce((acc, s) => acc + Number(s.qty), 0);

      if (boxQty <= 0) {
        showToast(`ไม่มียอดสแกนนับในกล่อง ${boxId} สำหรับกลุ่มที่เลือก`, 'warning');
        return;
      }

      const { receivedQty, variance } = computeGroupMetrics(dept, boiCat, keyDate);
      const unitPrice = getBoiPrice(boiCat);
      const estValue = Number((unitPrice * boxQty).toFixed(2));
      const partsArr = [...new Set(matchingScans.map((s) => s.partNo))];

      const labelObj = {
        box_id: boxId,
        dept,
        boi_cat: boiCat,
        key_date: keyDate,
        scanned_qty: boxQty,
        received_ref_qty: receivedQty,
        variance,
        value_thb: estValue,
        parts: partsArr,
        created_at: `${todayISO()} ${nowTimeHMS()}`
      };

      const idx = state.qrBoxes.findIndex((q) => q.box_id === boxId);
      if (idx >= 0) state.qrBoxes[idx] = labelObj;
      else state.qrBoxes.push(labelObj);

      document.getElementById('scanBoxIdInput').value = nextBoxCode();
      persistState();
      refreshAllUI();

      document.getElementById('qrSelectDropdown').value = boxId;
      renderQrLabelCard();
      showToast(`🏷️ สร้าง QR Code สำหรับกล่อง ${boxId} สำเร็จ`, 'success');
    }

    function renderQrDropdown() {
      const sel = document.getElementById('qrSelectDropdown');
      const prev = sel.value;
      if (state.qrBoxes.length === 0) {
        sel.innerHTML = `<option value="">-- ยังไม่มีกล่อง QR --</option>`;
        document.getElementById('qrEmptyPlaceholder').classList.remove('hidden');
        document.getElementById('qrLabelCard').classList.add('hidden');
        return;
      }

      sel.innerHTML = state.qrBoxes
        .slice()
        .reverse()
        .map(
          (b) =>
            `<option value="${b.box_id}">${b.box_id} • ${b.dept} • BOI-${b.boi_cat} • วันที่คีย์ ${b.key_date} (${b.scanned_qty} ชิ้น)</option>`
        )
        .join('');

      if (prev && state.qrBoxes.some((b) => b.box_id === prev)) sel.value = prev;
      renderQrLabelCard();
    }

    function renderQrLabelCard() {
      const boxId = document.getElementById('qrSelectDropdown').value;
      const box = state.qrBoxes.find((b) => b.box_id === boxId);
      if (!box) {
        document.getElementById('qrEmptyPlaceholder').classList.remove('hidden');
        document.getElementById('qrLabelCard').classList.add('hidden');
        return;
      }

      document.getElementById('qrEmptyPlaceholder').classList.add('hidden');
      document.getElementById('qrLabelCard').classList.remove('hidden');

      const qrPayload = JSON.stringify({
        box_id: box.box_id,
        dept: box.dept,
        boi_cat: box.boi_cat,
        key_date: box.key_date,
        scanned_qty: box.scanned_qty,
        received_ref_qty: box.received_ref_qty,
        variance: box.variance,
        value_thb: box.value_thb
      });

      document.getElementById('qrGraphicContainer').innerHTML = PureQR.toSvg(qrPayload, 176);
      document.getElementById('qrCardBoxId').textContent = box.box_id;
      document.getElementById('qrCardDeptBoi').textContent = `${box.dept} / BOI-${box.boi_cat}`;
      document.getElementById('qrCardKeyDate').textContent = box.key_date;
      document.getElementById('qrCardScannedQty').textContent = `${Number(box.scanned_qty).toLocaleString()} ชิ้น`;
      document.getElementById('qrCardRefQty').textContent = `${Number(box.received_ref_qty).toLocaleString()} ชิ้น`;

      const vStr = `${box.variance >= 0 ? '+' : ''}${Number(box.variance).toLocaleString()} ชิ้น`;
      const diffEl = document.getElementById('qrCardDiffText');
      const pillEl = document.getElementById('qrCardDiffPill');
      diffEl.textContent = vStr;

      if (box.variance === 0) {
        diffEl.className = 'font-bold text-emerald-700';
        pillEl.className = 'mt-1 rounded-full bg-emerald-100 px-3 py-0.5 text-xs font-bold text-emerald-800';
        pillEl.textContent = 'BALANCED (0)';
      } else {
        diffEl.className = 'font-bold text-amber-700';
        pillEl.className = 'mt-1 rounded-full bg-amber-100 px-3 py-0.5 text-xs font-bold text-amber-800';
        pillEl.textContent = `VARIANCE (${vStr})`;
      }

      document.getElementById('qrCardValueText').textContent =
        `฿${Number(box.value_thb).toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
      document.getElementById('qrCardPartsText').textContent = (box.parts || []).join(', ') || '-';
    }

    // =========================================================================
    // 7. TAB 3: PRODUCTION RECLAIM & iPad AUDIT
    // =========================================================================
    function onReclaimSubmit(e) {
      e.preventDefault();
      const keyDate = document.getElementById('reclaimDateInput').value || todayISO();
      const dept = document.getElementById('reclaimDeptInput').value;
      const boiCat = document.getElementById('reclaimBoiInput').value;
      const boxId = document.getElementById('reclaimBoxInput').value.trim().toUpperCase() || '-';
      const qty = Math.max(1, parseInt(document.getElementById('reclaimQtyInput').value, 10) || 1);
      const reason = document.getElementById('reclaimReasonInput').value.trim() || 'Production เบิกคืน';

      state.reclaims.push({
        id: `RCL-${Date.now()}-${Math.floor(Math.random() * 1000)}`,
        createdAt: `${todayISO()} ${nowTimeHMS()}`,
        keyDate,
        dept,
        boiCat,
        boxId,
        qty,
        reason
      });

      persistState();
      document.getElementById('reclaimQtyInput').value = 1;
      document.getElementById('reclaimReasonInput').value = '';
      refreshAllUI();
      showToast(`↩️ บันทึกการเบิกคืน ${qty} ชิ้น (${dept} • BOI-${boiCat} • ${keyDate})`, 'success');
    }

    function deleteReclaimItem(id) {
      state.reclaims = state.reclaims.filter((r) => r.id !== id);
      persistState();
      refreshAllUI();
      showToast('ลบรายการเบิกคืนแล้ว', 'info');
    }

    function renderReclaimTable() {
      const tbody = document.getElementById('reclaimLogBody');
      const rows = state.reclaims.slice().reverse();
      if (rows.length === 0) {
        tbody.innerHTML = `<tr><td colspan="7" class="px-4 py-6 text-center text-slate-400">ยังไม่มีประวัติการเบิกคืนของ Production</td></tr>`;
        return;
      }
      tbody.innerHTML = rows
        .map(
          (r) => `
          <tr class="hover:bg-slate-50">
            <td class="px-3.5 py-2.5 text-xs text-slate-500">${r.createdAt}</td>
            <td class="px-3.5 py-2.5 font-semibold text-slate-900">${r.keyDate}</td>
            <td class="px-3.5 py-2.5 text-xs font-semibold">${r.dept} / BOI-${r.boiCat}</td>
            <td class="px-3.5 py-2.5 font-bold text-slate-800">${r.boxId}</td>
            <td class="px-3.5 py-2.5 text-right font-bold text-purple-700">-${Number(r.qty).toLocaleString()}</td>
            <td class="px-3.5 py-2.5 text-slate-700">${r.reason}</td>
            <td class="px-3.5 py-2.5 text-center">
              <button type="button" onclick="deleteReclaimItem('${r.id}')" class="rounded-lg px-2 py-1 text-xs font-bold text-rose-600 hover:bg-rose-50">ลบ</button>
            </td>
          </tr>
        `
        )
        .join('');
    }

    function renderAuditBoxDropdown() {
      const sel = document.getElementById('auditBoxSelect');
      const prev = sel.value;
      if (state.qrBoxes.length === 0) {
        sel.innerHTML = `<option value="">-- ยังไม่มีกล่อง QR --</option>`;
        document.getElementById('auditExpectedQty').textContent = '0';
        document.getElementById('auditSelectedInfo').textContent = 'สร้าง QR กล่องในแท็บที่ 2 ก่อน';
        document.getElementById('auditActualQty').value = 0;
        return;
      }

      sel.innerHTML = state.qrBoxes
        .slice()
        .reverse()
        .map(
          (b) =>
            `<option value="${b.box_id}">${b.box_id} (${b.dept} | BOI-${b.boi_cat} | วันที่คีย์ ${b.key_date} | ${b.scanned_qty} ชิ้น)</option>`
        )
        .join('');

      if (prev && state.qrBoxes.some((b) => b.box_id === prev)) sel.value = prev;
      onAuditBoxChange();
    }

    function onAuditBoxChange() {
      const boxId = document.getElementById('auditBoxSelect').value;
      const box = state.qrBoxes.find((b) => b.box_id === boxId);
      if (!box) return;
      document.getElementById('auditExpectedQty').textContent = Number(box.scanned_qty).toLocaleString();
      document.getElementById('auditSelectedInfo').textContent =
        `แผนก ${box.dept} • BOI-${box.boi_cat} • วันที่คีย์ ${box.key_date}`;
      document.getElementById('auditActualQty').value = box.scanned_qty;
    }

    function onAuditQrPaste(raw) {
      const t = raw.trim();
      if (!t) return;
      let target = t.toUpperCase();
      try {
        const obj = JSON.parse(t);
        if (obj && obj.box_id) target = String(obj.box_id).toUpperCase();
      } catch (_) {}

      const found = state.qrBoxes.find((b) => b.box_id === target);
      if (found) {
        document.getElementById('auditBoxSelect').value = found.box_id;
        onAuditBoxChange();
        showToast(`สแกนพบกล่อง ${found.box_id} แล้ว`, 'info');
      }
    }

    function onAuditSubmit() {
      const boxId = document.getElementById('auditBoxSelect').value;
      const box = state.qrBoxes.find((b) => b.box_id === boxId);
      if (!box) {
        showToast('กรุณาเลือกกล่อง QR ก่อนบันทึกผล Audit', 'warning');
        return;
      }

      const actualQty = Math.max(0, parseInt(document.getElementById('auditActualQty').value, 10) || 0);
      const qrQty = Number(box.scanned_qty);
      const diff = actualQty - qrQty;
      const status = diff === 0 ? 'PASS' : 'MISMATCH';
      const note = document.getElementById('auditNoteInput').value.trim() || '-';

      state.audits.push({
        id: `AUD-${Date.now()}`,
        auditTime: `${todayISO()} ${nowTimeHMS()}`,
        boxId: box.box_id,
        dept: box.dept,
        boiCat: box.boi_cat,
        keyDate: box.key_date,
        qrQty,
        actualQty,
        diff,
        status,
        note
      });

      document.getElementById('auditQrPasteInput').value = '';
      document.getElementById('auditNoteInput').value = '';
      persistState();
      renderAuditTable();

      if (status === 'PASS') {
        showToast(`✅ PASS: กล่อง ${box.box_id} ยอดตรงกัน (${actualQty} ชิ้น)`, 'success');
      } else {
        showToast(`❌ MISMATCH: กล่อง ${box.box_id} ผลต่าง ${diff >= 0 ? '+' : ''}${diff} ชิ้น`, 'error');
      }
    }

    function renderAuditTable() {
      const tbody = document.getElementById('auditLogBody');
      const rows = state.audits.slice().reverse();
      if (rows.length === 0) {
        tbody.innerHTML = `<tr><td colspan="9" class="px-4 py-6 text-center text-slate-400">ยังไม่มีประวัติการตรวจนับ Audit</td></tr>`;
        return;
      }
      tbody.innerHTML = rows
        .map((a) => {
          const badge =
            a.status === 'PASS'
              ? `<span class="rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-bold text-emerald-800">PASS</span>`
              : `<span class="rounded-full bg-rose-100 px-2.5 py-0.5 text-xs font-bold text-rose-800">MISMATCH</span>`;
          return `
            <tr class="hover:bg-slate-50">
              <td class="px-3.5 py-2.5 text-xs text-slate-500">${a.auditTime}</td>
              <td class="px-3.5 py-2.5 font-bold text-slate-900">${a.boxId}</td>
              <td class="px-3.5 py-2.5 text-xs">${a.dept} / BOI-${a.boiCat}</td>
              <td class="px-3.5 py-2.5 text-xs font-semibold">${a.keyDate}</td>
              <td class="px-3.5 py-2.5 text-right font-semibold">${Number(a.qrQty).toLocaleString()}</td>
              <td class="px-3.5 py-2.5 text-right font-bold text-blue-700">${Number(a.actualQty).toLocaleString()}</td>
              <td class="px-3.5 py-2.5 text-right font-bold ${a.diff === 0 ? 'text-emerald-700' : 'text-rose-600'}">${a.diff >= 0 ? '+' : ''}${a.diff}</td>
              <td class="px-3.5 py-2.5 text-center">${badge}</td>
              <td class="px-3.5 py-2.5 text-xs text-slate-600">${a.note}</td>
            </tr>
          `;
        })
        .join('');
    }

    // =========================================================================
    // 8. TAB 4: SUMMARY REPORT & EXCEL / CSV EXPORT
    // =========================================================================
    function buildSummaryGroupRows() {
      const groupMap = new Map();
      const ensure = (dept, boiCat, keyDate) => {
        const k = `${dept}||${boiCat}||${keyDate}`;
        if (!groupMap.has(k)) {
          groupMap.set(k, {
            dept,
            boiCat,
            keyDate,
            receivedQty: 0,
            scannedQty: 0,
            reclaimedQty: 0,
            unitPrice: getBoiPrice(boiCat)
          });
        }
        return groupMap.get(k);
      };

      state.receives.forEach((r) => {
        ensure(r.dept, r.boiCat, r.keyDate).receivedQty += Number(r.qty);
      });
      state.partScans.forEach((s) => {
        ensure(s.dept, s.boiCat, s.keyDate).scannedQty += Number(s.qty);
      });
      state.reclaims.forEach((rc) => {
        ensure(rc.dept, rc.boiCat, rc.keyDate).reclaimedQty += Number(rc.qty);
      });

      return Array.from(groupMap.values())
        .map((g) => {
          const unitPrice = getBoiPrice(g.boiCat);
          const netRemainingQty = Math.max(0, g.scannedQty - g.reclaimedQty);
          const variance = g.scannedQty - g.receivedQty;
          const netValueThb = Number((netRemainingQty * unitPrice).toFixed(2));
          return {
            dept: g.dept,
            boiCat: g.boiCat,
            keyDate: g.keyDate,
            receivedQty: g.receivedQty,
            scannedQty: g.scannedQty,
            reclaimedQty: g.reclaimedQty,
            netRemainingQty,
            variance,
            unitPrice,
            netValueThb
          };
        })
        .sort((a, b) => a.dept.localeCompare(b.dept) || a.boiCat.localeCompare(b.boiCat) || a.keyDate.localeCompare(b.keyDate));
    }

    function renderSummaryReport() {
      const tbody = document.getElementById('summaryReportBody');
      const rows = buildSummaryGroupRows();
      if (rows.length === 0) {
        tbody.innerHTML = `<tr><td colspan="9" class="px-4 py-8 text-center text-slate-400">ยังไม่มีข้อมูลสรุปรายงาน</td></tr>`;
        return;
      }
      tbody.innerHTML = rows
        .map((r) => {
          const vCls = r.variance === 0 ? 'text-emerald-700' : r.variance > 0 ? 'text-amber-600' : 'text-rose-600';
          return `
            <tr class="hover:bg-slate-50">
              <td class="px-3.5 py-2.5 font-bold text-slate-900">${r.dept}</td>
              <td class="px-3.5 py-2.5 font-semibold">BOI-${r.boiCat}</td>
              <td class="px-3.5 py-2.5">${r.keyDate}</td>
              <td class="px-3.5 py-2.5 text-right font-semibold text-blue-700">${r.receivedQty.toLocaleString()}</td>
              <td class="px-3.5 py-2.5 text-right font-semibold text-emerald-700">${r.scannedQty.toLocaleString()}</td>
              <td class="px-3.5 py-2.5 text-right font-semibold text-purple-700">${r.reclaimedQty.toLocaleString()}</td>
              <td class="px-3.5 py-2.5 text-right font-bold text-slate-900">${r.netRemainingQty.toLocaleString()}</td>
              <td class="px-3.5 py-2.5 text-right font-bold ${vCls}">${r.variance >= 0 ? '+' : ''}${r.variance.toLocaleString()}</td>
              <td class="px-3.5 py-2.5 text-right font-bold text-slate-900">${r.netValueThb.toLocaleString('en-US', { minimumFractionDigits: 2 })}</td>
            </tr>
          `;
        })
        .join('');
    }

    function exportToExcel() {
      const summary = buildSummaryGroupRows().map((r) => ({
        'แผนก': r.dept,
        'BOI-CAT': r.boiCat,
        'วันที่คีย์': r.keyDate,
        'ยอดรับเข้า': r.receivedQty,
        'ยอดสแกนกล่อง': r.scannedQty,
        'ยอดเบิกคืน': r.reclaimedQty,
        'คงเหลือสุทธิ': r.netRemainingQty,
        'ผลต่าง (สแกน-รับ)': r.variance,
        'ราคาต่อหน่วย (บาท)': r.unitPrice,
        'มูลค่าคงเหลือสุทธิ (บาท)': r.netValueThb
      }));

      if (summary.length === 0 && state.receives.length === 0 && state.partScans.length === 0) {
        showToast('ยังไม่มีข้อมูลสำหรับส่งออก Excel', 'warning');
        return;
      }

      if (typeof XLSX === 'undefined') {
        showToast('ไม่พบไลบรารี XLSX กำลังส่งออก CSV แทน...', 'warning');
        exportToCsv();
        return;
      }

      const wb = XLSX.utils.book_new();
      XLSX.utils.book_append_sheet(wb, XLSX.utils.json_to_sheet(summary.length ? summary : [{}]), 'Variance_Summary');
      XLSX.utils.book_append_sheet(
        wb,
        XLSX.utils.json_to_sheet(
          state.receives.length
            ? state.receives.map((r) => ({
                'วันที่คีย์': r.keyDate,
                'เวลาคีย์': r.keyTime,
                'Part Number': r.partNo,
                'แผนก': r.dept,
                'BOI-CAT': r.boiCat,
                'ยอดรับเข้า': r.qty,
                'ราคาต่อหน่วย': r.unitPrice,
                'มูลค่า (บาท)': r.totalValue,
                'สถานะ': r.status
              }))
            : [{}]
        ),
        'Receiving_Log'
      );
      XLSX.utils.book_append_sheet(
        wb,
        XLSX.utils.json_to_sheet(
          state.partScans.length
            ? state.partScans.map((s) => ({
                'เวลาสแกน': s.scanTime,
                'Box ID': s.boxId,
                'แผนก': s.dept,
                'BOI-CAT': s.boiCat,
                'วันที่คีย์': s.keyDate,
                'Part Number': s.partNo,
                'จำนวนนับ': s.qty
              }))
            : [{}]
        ),
        'Box_Scan_Log'
      );
      XLSX.utils.book_append_sheet(
        wb,
        XLSX.utils.json_to_sheet(
          state.reclaims.length
            ? state.reclaims.map((rc) => ({
                'เวลาบันทึก': rc.createdAt,
                'วันที่คีย์': rc.keyDate,
                'แผนก': rc.dept,
                'BOI-CAT': rc.boiCat,
                'Box ID': rc.boxId,
                'จำนวนเบิกคืน': rc.qty,
                'เหตุผล': rc.reason
              }))
            : [{}]
        ),
        'Reclaim_Log'
      );
      XLSX.utils.book_append_sheet(
        wb,
        XLSX.utils.json_to_sheet(
          state.audits.length
            ? state.audits.map((a) => ({
                'เวลาตรวจ': a.auditTime,
                'Box ID': a.boxId,
                'แผนก': a.dept,
                'BOI-CAT': a.boiCat,
                'วันที่คีย์': a.keyDate,
                'ยอด QR': a.qrQty,
                'ยอดนับจริง': a.actualQty,
                'ผลต่าง': a.diff,
                'สถานะ': a.status,
                'หมายเหตุ': a.note
              }))
            : [{}]
        ),
        'Audit_Log'
      );

      XLSX.writeFile(wb, `NG_Part_BOI_TOBE_${todayISO()}.xlsx`);
      showToast('📥 ส่งออกไฟล์ Excel (.xlsx) สำเร็จ', 'success');
    }

    function exportToCsv() {
      const rows = buildSummaryGroupRows();
      if (rows.length === 0) {
        showToast('ยังไม่มีข้อมูลสำหรับส่งออก CSV', 'warning');
        return;
      }
      const headers = ['Department', 'BOI_CAT', 'Key_Date', 'Received_Qty', 'Box_Scanned_Qty', 'Reclaimed_Qty', 'Net_Remaining_Qty', 'Variance', 'Unit_Price_THB', 'Net_Value_THB'];
      const csvLines = [headers.join(',')].concat(
        rows.map((r) => [r.dept, r.boiCat, r.keyDate, r.receivedQty, r.scannedQty, r.reclaimedQty, r.netRemainingQty, r.variance, r.unitPrice, r.netValueThb].join(','))
      );
      const blob = new Blob(['\uFEFF' + csvLines.join('\n')], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `NG_Part_BOI_TOBE_${todayISO()}.csv`;
      link.click();
      URL.revokeObjectURL(url);
      showToast('📄 ส่งออกไฟล์ CSV สำเร็จ', 'success');
    }

    // =========================================================================
    // 9. TAB 5: AS-IS BASELINE VIEW
    // =========================================================================
    function renderBaselineSection() {
      const tbody = document.getElementById('baselineTableBody');
      const bars = document.getElementById('baselineBars');

      tbody.innerHTML = ASIS_DATA.map((d) => {
        const val = d.total * d.avgPrice;
        return `
          <tr class="hover:bg-slate-50">
            <td class="px-4 py-3 font-bold text-slate-900">${d.dept} <span class="block text-xs font-normal text-slate-500">${d.name}</span></td>
            <td class="px-4 py-3 text-right">${d.m1.toLocaleString()}</td>
            <td class="px-4 py-3 text-right">${d.m2.toLocaleString()}</td>
            <td class="px-4 py-3 text-right">${d.m3.toLocaleString()}</td>
            <td class="px-4 py-3 text-right font-bold text-blue-700">${d.total.toLocaleString()}</td>
            <td class="px-4 py-3 text-right font-semibold">฿${val.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td>
          </tr>
        `;
      }).join('');

      bars.innerHTML = ASIS_DATA.map((d) => {
        const p1 = Math.round((d.m1 / 5000) * 100);
        const p2 = Math.round((d.m2 / 5000) * 100);
        const p3 = Math.round((d.m3 / 5000) * 100);
        return `
          <div>
            <div class="mb-1.5 flex justify-between text-xs font-bold text-slate-700">
              <span>${d.dept} (${d.name})</span>
              <span>${d.total.toLocaleString()} ชิ้น</span>
            </div>
            <div class="space-y-1">
              <div class="flex items-center gap-2 text-xs"><span class="w-7 text-slate-400">M1</span><div class="h-2.5 rounded-full bg-blue-600" style="width:${p1}%"></div><span>${d.m1.toLocaleString()}</span></div>
              <div class="flex items-center gap-2 text-xs"><span class="w-7 text-slate-400">M2</span><div class="h-2.5 rounded-full bg-indigo-500" style="width:${p2}%"></div><span>${d.m2.toLocaleString()}</span></div>
              <div class="flex items-center gap-2 text-xs"><span class="w-7 text-slate-400">M3</span><div class="h-2.5 rounded-full bg-emerald-500" style="width:${p3}%"></div><span>${d.m3.toLocaleString()}</span></div>
            </div>
          </div>
        `;
      }).join('');
    }

    // =========================================================================
    // 10. TOP KPIs, BACKUP/RESTORE, DEMO DATA & RESET
    // =========================================================================
    function updateTopKpis() {
      const totalRec = state.receives.reduce((s, r) => s + Number(r.qty), 0);
      const totalScn = state.partScans.reduce((s, r) => s + Number(r.qty), 0);
      const totalRcl = state.reclaims.reduce((s, r) => s + Number(r.qty), 0);
      const variance = totalScn - totalRec;
      const netRemaining = Math.max(0, totalScn - totalRcl);

      document.getElementById('kpiTotalReceived').textContent = totalRec.toLocaleString();
      document.getElementById('kpiReceivedCount').textContent = `${state.receives.length.toLocaleString()} รอบรับเข้า`;

      document.getElementById('kpiTotalBoxScanned').textContent = totalScn.toLocaleString();
      document.getElementById('kpiBoxCount').textContent = `${state.qrBoxes.length.toLocaleString()} กล่อง QR`;

      const varEl = document.getElementById('kpiVariance');
      const varNote = document.getElementById('kpiVarianceNote');
      varEl.textContent = `${variance >= 0 ? '+' : ''}${variance.toLocaleString()}`;
      if (variance === 0) {
        varEl.className = 'mt-1 font-heading text-2xl font-bold text-emerald-700';
        varNote.textContent = 'ยอดตรงกัน';
      } else if (variance > 0) {
        varEl.className = 'mt-1 font-heading text-2xl font-bold text-amber-600';
        varNote.textContent = 'สแกนกล่องเกินรับเข้า';
      } else {
        varEl.className = 'mt-1 font-heading text-2xl font-bold text-rose-600';
        varNote.textContent = 'สแกนกล่องขาดจากรับเข้า';
      }

      document.getElementById('kpiDupBlocked').textContent = Number(state.dupBlockedCount).toLocaleString();
      document.getElementById('kpiReclaimedQty').textContent = totalRcl.toLocaleString();
      document.getElementById('kpiNetRemaining').textContent = `คงเหลือสุทธิ ${netRemaining.toLocaleString()} ชิ้น`;
    }

    function refreshAllUI() {
      updateTopKpis();
      renderReceiveLogTable();
      updateScanVarianceUI();
      renderPartCountTable();
      renderQrDropdown();
      renderReclaimTable();
      renderAuditBoxDropdown();
      renderAuditTable();
      renderSummaryReport();
    }

    function backupStateJson() {
      const jsonStr = JSON.stringify(state, null, 2);
      const blob = new Blob([jsonStr], { type: 'application/json;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `NG_Part_BOI_Backup_${todayISO()}.json`;
      a.click();
      URL.revokeObjectURL(url);
      showToast('💾 สำรองข้อมูลเป็นไฟล์ JSON เรียบร้อยแล้ว', 'success');
    }

    function restoreStateJson(event) {
      const file = event.target.files && event.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (ev) => {
        try {
          const parsed = JSON.parse(String(ev.target.result || '{}'));
          if (!parsed || typeof parsed !== 'object') throw new Error('Invalid JSON');
          state = {
            boiMaster: Array.isArray(parsed.boiMaster) && parsed.boiMaster.length === 236
              ? parsed.boiMaster
              : generateDefaultBoiMaster(),
            receives: Array.isArray(parsed.receives) ? parsed.receives : [],
            partScans: Array.isArray(parsed.partScans) ? parsed.partScans : [],
            qrBoxes: Array.isArray(parsed.qrBoxes) ? parsed.qrBoxes : [],
            reclaims: Array.isArray(parsed.reclaims) ? parsed.reclaims : [],
            audits: Array.isArray(parsed.audits) ? parsed.audits : [],
            dupBlockedCount: Number(parsed.dupBlockedCount) || 0
          };
          persistState();
          populateAllBoiDropdowns();
          refreshAllUI();
          showToast('📂 กู้คืนข้อมูลจากไฟล์ JSON สำเร็จ', 'success');
        } catch (err) {
          showToast('ไฟล์ JSON ไม่ถูกต้องหรือไม่สามารถอ่านได้', 'error');
        }
      };
      reader.readAsText(file);
      event.target.value = '';
    }

    function seedDemoData() {
      const dStr = todayISO();
      const tStr = nowTimeHMS();
      state = {
        boiMaster: generateDefaultBoiMaster(),
        receives: [
          {
            id: 'RCV-S1',
            partNo: 'PN-CL-1020',
            dept: 'CL',
            boiCat: '012',
            qty: 100,
            keyDate: dStr,
            keyTime: '08:15:00',
            unitPrice: getBoiPrice('012'),
            totalValue: Number((getBoiPrice('012') * 100).toFixed(2)),
            status: 'ปกติ'
          },
          {
            id: 'RCV-S2',
            partNo: 'PN-BD-5501',
            dept: 'Body',
            boiCat: '188',
            qty: 60,
            keyDate: dStr,
            keyTime: '09:00:00',
            unitPrice: getBoiPrice('188'),
            totalValue: Number((getBoiPrice('188') * 60).toFixed(2)),
            status: 'ปกติ'
          },
          {
            id: 'RCV-S3',
            partNo: 'PN-AU-7740',
            dept: 'AU/AC',
            boiCat: '215',
            qty: 40,
            keyDate: dStr,
            keyTime: tStr,
            unitPrice: getBoiPrice('215'),
            totalValue: Number((getBoiPrice('215') * 40).toFixed(2)),
            status: 'ยืนยันซ้ำ (Override)'
          }
        ],
        partScans: [
          { id: 'SCN-S1', scanTime: `${dStr} 09:30:00`, boxId: 'BOX-001', dept: 'CL', boiCat: '012', keyDate: dStr, partNo: 'PN-CL-1020', qty: 100 },
          { id: 'SCN-S2', scanTime: `${dStr} 09:45:00`, boxId: 'BOX-002', dept: 'Body', boiCat: '188', keyDate: dStr, partNo: 'PN-BD-5501', qty: 58 }
        ],
        qrBoxes: [
          {
            box_id: 'BOX-001',
            dept: 'CL',
            boi_cat: '012',
            key_date: dStr,
            scanned_qty: 100,
            received_ref_qty: 100,
            variance: 0,
            value_thb: Number((getBoiPrice('012') * 100).toFixed(2)),
            parts: ['PN-CL-1020'],
            created_at: `${dStr} 09:32:00`
          },
          {
            box_id: 'BOX-002',
            dept: 'Body',
            boi_cat: '188',
            key_date: dStr,
            scanned_qty: 58,
            received_ref_qty: 60,
            variance: -2,
            value_thb: Number((getBoiPrice('188') * 58).toFixed(2)),
            parts: ['PN-BD-5501'],
            created_at: `${dStr} 09:48:00`
          }
        ],
        reclaims: [
          {
            id: 'RCL-S1',
            createdAt: `${dStr} 10:15:00`,
            keyDate: dStr,
            dept: 'Body',
            boiCat: '188',
            boxId: 'BOX-002',
            qty: 5,
            reason: 'Production เบิกคืนไป Rework 5 ชิ้น'
          }
        ],
        audits: [
          {
            id: 'AUD-S1',
            auditTime: `${dStr} 10:30:00`,
            boxId: 'BOX-001',
            dept: 'CL',
            boiCat: '012',
            keyDate: dStr,
            qrQty: 100,
            actualQty: 100,
            diff: 0,
            status: 'PASS',
            note: 'ครบถ้วนตาม QR'
          }
        ],
        dupBlockedCount: 1
      };
      persistState();
      populateAllBoiDropdowns();
      document.getElementById('scanBoxIdInput').value = nextBoxCode();
      refreshAllUI();
      showToast('⚡ โหลดข้อมูลตัวอย่างพร้อมใช้งานแล้ว', 'success');
    }

    function confirmResetSession() {
      askConfirm(
        'รีเซ็ตข้อมูลทั้งหมดในระบบ',
        'ข้อมูลการรับเข้า การสแกนกล่อง QR Code การเบิกคืน และประวัติ Audit ทั้งหมดจะถูกลบ ต้องการดำเนินการต่อหรือไม่?',
        () => {
          state = {
            boiMaster: generateDefaultBoiMaster(),
            receives: [],
            partScans: [],
            qrBoxes: [],
            reclaims: [],
            audits: [],
            dupBlockedCount: 0
          };
          pendingDuplicateObj = null;
          document.getElementById('dupAlertBox').classList.add('hidden');
          persistState();
          populateAllBoiDropdowns();
          document.getElementById('scanBoxIdInput').value = 'BOX-001';
          refreshAllUI();
          showToast('🗑️ รีเซ็ตระบบเรียบร้อยแล้ว', 'info');
        }
      );
    }

    // =========================================================================
    // 11. INITIALIZATION
    // =========================================================================
    window.addEventListener('DOMContentLoaded', () => {
      hydrateState();
      populateAllBoiDropdowns();
      setNowOnReceiveForm();
      document.getElementById('scanKeyDateInput').value = todayISO();
      document.getElementById('reclaimDateInput').value = todayISO();
      document.getElementById('scanBoxIdInput').value = nextBoxCode();
      renderBaselineSection();
      refreshAllUI();
      switchTab('receive');
    });
  </script>
</body>
</html>
