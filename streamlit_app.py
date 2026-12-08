import io
import json
from datetime import datetime
import pandas as pd
import qrcode
import streamlit as st

st.set_page_config(
    page_title="NG Part & BOI-CAT Audit System",
    page_icon="📦",
    layout="wide",
)


def build_default_price_master() -> pd.DataFrame:
    """สร้างตารางรหัส BOI-CAT 001-236 และราคาต่อหน่วยมาตรฐาน (บาท)"""
    rows = []
    for i in range(1, 237):
        code = f"{i:03d}"
        if i <= 60:
            group = "001-060: Optical Glass / Lens"
            price = round(180.0 + (i * 7.5) % 470.0, 2)
        elif i <= 120:
            group = "061-120: Ground / Polished Parts"
            price = round(320.0 + (i * 11.2) % 630.0, 2)
        elif i <= 180:
            group = "121-180: Coating & Chemical"
            price = round(120.0 + (i * 5.8) % 360.0, 2)
        else:
            group = "181-236: Body / Audio / Dashcam Parts"
            price = round(250.0 + (i * 9.4) % 950.0, 2)
        rows.append(
            {
                "boi_cat": code,
                "group": group,
                "item_name": f"Part / Material BOI-CAT {code}",
                "unit_price": price,
            }
        )
    return pd.DataFrame(rows)


def make_qr_png_bytes(payload: dict) -> bytes:
    """สร้างรูปภาพ QR Code (PNG bytes) จากข้อมูลกล่อง"""
    qr = qrcode.QRCode(version=1, box_size=8, border=3)
    qr.add_data(json.dumps(payload, ensure_ascii=False))
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


if "price_df" not in st.session_state:
    st.session_state.price_df = build_default_price_master()

if "scans" not in st.session_state:
    st.session_state.scans = []

if "serial_set" not in st.session_state:
    st.session_state.serial_set = set()

price_map = st.session_state.price_df.set_index("boi_cat")["unit_price"].to_dict()
boi_options = st.session_state.price_df["boi_cat"].tolist()

st.title("📦 ระบบจัดการ Part NG และการตรวจนับก่อนทำลาย (TO-BE)")
st.caption("รองรับแผนก CL, Body และ AU/AC | รหัส BOI-CAT 001–236 | ลดการคีย์ซ้ำและเพิ่มความแม่นยำในการ Audit")

df_scans = pd.DataFrame(st.session_state.scans)
total_items = int(df_scans["qty"].sum()) if not df_scans.empty else 0
total_value = float(df_scans["total_value"].sum()) if not df_scans.empty else 0.0
unique_serials = len(st.session_state.serial_set)

k1, k2, k3 = st.columns(3)
k1.metric("จำนวน Part NG ที่บันทึกแล้ว", f"{total_items:,} ชิ้น")
k2.metric("มูลค่าของเสียรวม (บาท)", f"{total_value:,.2f} ฿")
k3.metric("จำนวน Serial ไม่ซ้ำ", f"{unique_serials:,} รายการ")

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "1. สแกนรับเข้า (กันคีย์ซ้ำ)",
        "2. สร้าง QR Code ประจำกล่อง",
        "3. iPad ตรวจนับ (Audit)",
        "4. สรุปรายงาน & ส่งออก Excel",
    ]
)

with tab1:
    st.subheader("สแกนรับ Part NG เข้าฐานข้อมูลกลาง")
    with st.form("scan_form", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns([2, 1.5, 1.5, 1])
        serial_input = c1.text_input("Serial / รหัสชิ้นงาน", placeholder="เช่น SN-CL-0001")
        dept_input = c2.selectbox("แผนก", ["CL", "Body", "AU/AC"])
        boi_input = c3.selectbox("รหัส BOI-CAT (001-236)", boi_options)
        qty_input = c4.number_input("จำนวน", min_value=1, value=1, step=1)
        submitted = st.form_submit_button("บันทึกข้อมูล", type="primary")

    if submitted:
        s_clean = serial_input.strip()
        if not s_clean:
            st.error("กรุณากรอก Serial / รหัสชิ้นงานก่อนบันทึก")
        elif s_clean in st.session_state.serial_set:
            st.warning(f"⚠️ ตรวจพบการสแกนซ้ำ: รหัส `{s_clean}` ถูกบันทึกไปแล้ว ระบบบล็อกรายการซ้ำอัตโนมัติ")
        else:
            u_price = float(price_map.get(boi_input, 0.0))
            t_val = round(u_price * int(qty_input), 2)
            st.session_state.serial_set.add(s_clean)
            st.session_state.scans.append(
                {
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "serial_id": s_clean,
                    "dept": dept_input,
                    "boi_cat": boi_input,
                    "qty": int(qty_input),
                    "unit_price": u_price,
                    "total_value": t_val,
                }
            )
            st.success(f"✅ บันทึกสำเร็จ: `{s_clean}` | แผนก {dept_input} | BOI-CAT {boi_input} | มูลค่า {t_val:,.2f} บาท")

    if not df_scans.empty:
        st.dataframe(df_scans.iloc[::-1], use_container_width=True, hide_index=True)

with tab2:
    st.subheader("สรุปยอดรายกล่องและสร้าง QR Code แปะหน้ากล่อง")
    if df_scans.empty:
        st.info("กรุณาบันทึกข้อมูล Part NG ในแท็บแรกก่อนสร้าง QR Code")
    else:
        g1, g2, g3 = st.columns(3)
        box_id = g1.text_input("รหัสกล่อง (Box ID)", value="BOX-CL-001")
        qr_dept = g2.selectbox("เลือกแผนกของกล่อง", ["CL", "Body", "AU/AC"], key="qr_dept")
        qr_boi = g3.selectbox("เลือกรหัส BOI-CAT ของกล่อง", boi_options, key="qr_boi")

        matched = df_scans[(df_scans["dept"] == qr_dept) & (df_scans["boi_cat"] == qr_boi)]
        box_qty = int(matched["qty"].sum()) if not matched.empty else 0
        box_val = float(matched["total_value"].sum()) if not matched.empty else 0.0

        payload = {
            "box_id": box_id.strip() or "BOX-001",
            "dept": qr_dept,
            "boi_cat": qr_boi,
            "total_qty": box_qty,
            "total_value": round(box_val, 2),
        }

        col_qr_img, col_qr_info = st.columns([1, 2])
        with col_qr_img:
            png_bytes = make_qr_png_bytes(payload)
            st.image(png_bytes, caption=f"QR Code: {payload['box_id']}", width=220)
            st.download_button(
                "ดาวน์โหลด QR Code (PNG)",
                data=png_bytes,
                file_name=f"{payload['box_id']}_{qr_dept}_BOI-{qr_boi}.png",
                mime="image/png",
            )
        with col_qr_info:
            st.json(payload)
            st.write(f"**ยอดรวมในระบบของกล่องนี้:** {box_qty:,} ชิ้น | **มูลค่า:** {box_val:,.2f} บาท")

with tab3:
    st.subheader("จำลองการสแกน QR Code และตรวจนับยอดบน iPad")
    a1, a2, a3 = st.columns(3)
    audit_box = a1.text_input("Box ID ที่สแกนได้จาก QR", value="BOX-CL-001")
    expected_qty = a2.number_input("ยอดใน QR Code / ระบบ (ชิ้น)", min_value=0, value=total_items, step=1)
    actual_qty = a3.number_input("ยอดที่ตรวจนับจริงหน้ากล่อง (ชิ้น)", min_value=0, value=total_items, step=1)

    if actual_qty == expected_qty:
        st.success(f"✅ PASS — ยอดตรงกัน ({actual_qty:,} ชิ้น) พร้อมส่งเข้ากระบวนการ Audit / ทำลาย")
    else:
        diff = actual_qty - expected_qty
        st.error(f"❌ MISMATCH — ยอดไม่ตรงกัน (ระบบ {expected_qty:,} vs นับจริง {actual_qty:,} | ผลต่าง {diff:+,} ชิ้น) ต้องตรวจสอบซ้ำก่อนส่งทำลาย")

with tab4:
    st.subheader("สรุปยอดรายแผนก / รหัส BOI-CAT และส่งออกไฟล์ Excel")
    if df_scans.empty:
        st.info("ยังไม่มีข้อมูลสำหรับสรุปรายงาน")
    else:
        summary_tbl = (
            df_scans.groupby(["dept", "boi_cat"], as_index=False)
            .agg(
                records=("serial_id", "count"),
                total_qty=("qty", "sum"),
                unit_price=("unit_price", "first"),
                total_value=("total_value", "sum"),
            )
            .sort_values(["dept", "boi_cat"])
        )
        st.dataframe(summary_tbl, use_container_width=True, hide_index=True)

        excel_buf = io.BytesIO()
        with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
            summary_tbl.to_excel(writer, sheet_name="Summary_BOI_CAT", index=False)
            df_scans.to_excel(writer, sheet_name="Scan_Log", index=False)
        excel_buf.seek(0)

        st.download_button(
            "ดาวน์โหลดรายงาน Excel (.xlsx)",
            data=excel_buf,
            file_name="NG_Scrap_Audit_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
