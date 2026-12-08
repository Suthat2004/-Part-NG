import io
import json
import urllib.parse
from datetime import datetime, timedelta
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="NG Part & BOI-CAT Audit System (TO-BE)",
    page_icon="📦",
    layout="wide",
)


def init_boi_master() -> pd.DataFrame:
    """สร้างตารางรหัส BOI-CAT 001-236 และราคาต่อหน่วย (บาท)"""
    rows = []
    for i in range(1, 237):
        code = f"{i:03d}"
        if i <= 60:
            group = "001-060: Optical Glass / Lens"
            price = round(180.0 + ((i * 37) % 470) + ((i * 13) % 100) / 100, 2)
        elif i <= 120:
            group = "061-120: Ground / Polished Parts"
            price = round(320.0 + ((i * 53) % 630) + ((i * 19) % 100) / 100, 2)
        elif i <= 180:
            group = "121-180: Coating & Chemical"
            price = round(120.0 + ((i * 29) % 360) + ((i * 7) % 100) / 100, 2)
        else:
            group = "181-236: Body / Audio / Dashcam Parts"
            price = round(250.0 + ((i * 41) % 950) + ((i * 17) % 100) / 100, 2)
        rows.append(
            {
                "boi_cat": code,
                "group": group,
                "unit_price": price,
            }
        )
    return pd.DataFrame(rows)


def build_baseline_summary() -> pd.DataFrame:
    """ข้อมูลสรุปของเสีย 3 เดือน แยกตามแผนก (CL, Body, AU/AC)"""
    data = [
        {"dept": "CL", "dept_name": "ผลิตเลนส์กล้องถ่ายรูป", "m1": 4689, "m2": 4236, "m3": 4756, "avg_price": 545.86},
        {"dept": "Body", "dept_name": "ผลิตตัวกล้องถ่ายรูป", "m1": 2367, "m2": 2156, "m3": 2653, "avg_price": 797.39},
        {"dept": "AU/AC", "dept_name": "เครื่องเสียง / กล้องติดรถยนต์", "m1": 1246, "m2": 1438, "m3": 1356, "avg_price": 653.22},
    ]
    df = pd.DataFrame(data)
    df["total_qty"] = df["m1"] + df["m2"] + df["m3"]
    df["est_value_thb"] = (df["total_qty"] * df["avg_price"]).round(2)
    return df


def check_3factor_duplicate(
    df_scans: pd.DataFrame,
    part_no: str,
    key_dt: datetime,
    qty: int,
    dept: str,
    window_minutes: int = 5,
):
    """
    ดักซ้ำพร้อมกัน 3 เงื่อนไข:
    1) Part Number ตรงกัน
    2) วัน/เวลาที่คีย์ อยู่ในช่วงเวลาใกล้เคียงกัน (ภายใน ±window_minutes นาที)
    3) จำนวน (qty) ตรงกัน
    """
    if df_scans.empty:
        return False, ""

    p_clean = str(part_no).strip().upper()
    q_val = int(qty)

    cand = df_scans[
        (df_scans["Part_No"].astype(str).str.strip().str.upper() == p_clean)
        & (df_scans["จำนวน"].astype(int) == q_val)
        & (df_scans["แผนก"] == dept)
    ].copy()

    if cand.empty:
        return False, ""

    cand["dt_obj"] = pd.to_datetime(cand["วันเวลาที่คีย์"])
    diffs = (cand["dt_obj"] - key_dt).abs()
    hits = cand[diffs <= timedelta(minutes=window_minutes)]

    if not hits.empty:
        last_str = hits["วันเวลาที่คีย์"].iloc[-1]
        return (
            True,
            f"พบรายการซ้ำพร้อมกัน: Part `{p_clean}` | จำนวน `{q_val}` ชิ้น | วันเวลาที่คีย์ใกล้เคียง `{last_str}` (ภายใน ±{window_minutes} นาที)",
        )
    return False, ""


def render_qr_card(payload: dict):
    """แสดง QR Code สำหรับแปะหน้ากล่อง"""
    encoded = urllib.parse.quote(json.dumps(payload, ensure_ascii=False))
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=220x220&data={encoded}"
    st.image(qr_url, caption=f"QR Code กล่อง: {payload['box_id']}", width=220)


# Session State Initialization
if "boi_df" not in st.session_state:
    st.session_state.boi_df = init_boi_master()

if "scans" not in st.session_state:
    st.session_state.scans = []

if "boxes" not in st.session_state:
    st.session_state.boxes = {}

if "audits" not in st.session_state:
    st.session_state.audits = []

if "dup_blocked_count" not in st.session_state:
    st.session_state.dup_blocked_count = 0

if "pending_dup" not in st.session_state:
    st.session_state.pending_dup = None

price_map = st.session_state.boi_df.set_index("boi_cat")["unit_price"].to_dict()
boi_list = st.session_state.boi_df["boi_cat"].tolist()
baseline_df = build_baseline_summary()

st.title("📦 NG Part & BOI-CAT Audit System (TO-BE)")
st.caption("คีย์ตามรอบส่งของ Production (CL, Body, AU/AC) | ดักซ้ำด้วย Part Number + วัน/เวลาที่คีย์ + จำนวน | พร้อม QR & Audit")

df_scans = pd.DataFrame(st.session_state.scans)
active_qty = int(df_scans["จำนวน"].sum()) if not df_scans.empty else 0
active_val = float(df_scans["total_value"].sum()) if not df_scans.empty else 0.0

k1, k2, k3, k4 = st.columns(4)
k1.metric("ยอดคีย์คงเหลือรอคัดแยก/ทำลาย", f"{active_qty:,} ชิ้น")
k2.metric("มูลค่าของเสียรวม (บาท)", f"{active_val:,.2f}")
k3.metric("จำนวนกล่องที่สร้าง QR", f"{len(st.session_state.boxes):,}")
k4.metric("จำนวนครั้งที่ดักคีย์ซ้ำ", f"{st.session_state.dup_blocked_count:,}")

t_dash, t_key, t_box, t_audit, t_export = st.tabs(
    [
        "📊 ภาพรวม 3 แผนก (AS-IS)",
        "1. คีย์รอบงาน & ดักซ้ำ 3 เงื่อนไข",
        "2. ลงกล่อง & สร้าง QR (ระบุวันที่คีย์)",
        "3. iPad ตรวจนับ (Audit)",
        "4. สรุปรายงาน & ส่งออก Excel",
    ]
)

with t_dash:
    st.subheader("ภาพรวมข้อมูลของเสีย 3 เดือน (เดือนที่ 1 – เดือนที่ 3)")
    c_tbl, c_ch = st.columns([1.3, 1])
    with c_tbl:
        st.dataframe(baseline_df, use_container_width=True, hide_index=True)
        st.info(
            f"ยอดรวมทั้ง 3 แผนก: **{baseline_df['total_qty'].sum():,} รายการ** "
            f"| มูลค่าประมาณการ: **{baseline_df['est_value_thb'].sum():,.2f} บาท**"
        )
    with c_ch:
        st.bar_chart(baseline_df.set_index("dept")[["m1", "m2", "m3"]], height=280)

with t_key:
    st.subheader("คีย์งานตามรอบที่ Production ส่ง (ดักซ้ำพร้อมกัน: Part Number + วัน/เวลาที่คีย์ + จำนวน)")
    tol_min = st.slider("ช่วงเวลาเทียบวัน/เวลาที่คีย์ซ้ำ (± นาที)", min_value=1, max_value=30, value=5)

    with st.form("form_3factor", clear_on_submit=True):
        r1c1, r1c2, r1c3 = st.columns([2, 1.5, 1.5])
        part_in = r1c1.text_input("Part Number", placeholder="เช่น PN-CL-8821")
        dept_in = r1c2.selectbox("แผนก Production", ["CL", "Body", "AU/AC"])
        boi_in = r1c3.selectbox("รหัส BOI-CAT (001-236)", boi_list)

        r2c1, r2c2, r2c3, r2c4 = st.columns([1.3, 1.3, 1.2, 1.4])
        key_date_in = r2c1.date_input("วันที่คีย์", value=datetime.now().date())
        key_time_in = r2c2.time_input("เวลาที่คีย์", value=datetime.now().time().replace(microsecond=0))
        qty_in = r2c3.number_input("จำนวน (ชิ้น)", min_value=1, value=1, step=1)
        box_hint_in = r2c4.text_input("รหัสกล่อง/รอบ (ถ้ามี)", placeholder="เช่น BOX-CL-01")

        submitted = st.form_submit_button("ตรวจสอบและบันทึก", type="primary")

    if submitted:
        p_clean = part_in.strip().upper()
        combined_dt = datetime.combine(key_date_in, key_time_in)
        if not p_clean:
            st.error("กรุณากรอก Part Number ก่อนบันทึก")
        else:
            is_dup, dup_msg = check_3factor_duplicate(
                df_scans=df_scans,
                part_no=p_clean,
                key_dt=combined_dt,
                qty=int(qty_in),
                dept=dept_in,
                window_minutes=tol_min,
            )
            u_price = float(price_map[boi_in])
            t_val = round(u_price * int(qty_in), 2)
            new_row = {
                "วันเวลาที่คีย์": combined_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "วันที่คีย์": key_date_in.strftime("%Y-%m-%d"),
                "Part_No": p_clean,
                "แผนก": dept_in,
                "BOI-CAT": boi_in,
                "จำนวน": int(qty_in),
                "กล่อง/รอบ": box_hint_in.strip() or "-",
                "ราคาต่อหน่วย": u_price,
                "total_value": t_val,
                "สถานะ": "ปกติ (รอคัดแยก)",
            }
            if is_dup:
                st.session_state.dup_blocked_count += 1
                st.session_state.pending_dup = {"row": new_row, "msg": dup_msg}
            else:
                st.session_state.scans.append(new_row)
                st.success(f"✅ บันทึกสำเร็จ: Part `{p_clean}` | จำนวน `{qty_in}` | วันที่คีย์ `{key_date_in}`")

    # กรณีตรวจพบซ้ำทั้ง 3 เงื่อนไข: บล็อกทันทีและให้เลือกยืนยันเฉพาะกรณีพิเศษ
    if st.session_state.pending_dup is not None:
        st.warning(f"🚫 {st.session_state.pending_dup['msg']} — ระบบบล็อกการบันทึกซ้ำอัตโนมัติ")
        col_ok, col_cancel = st.columns([1, 1])
        if col_ok.button("ยืนยันบันทึกซ้ำ (กรณีหัวหน้างานรับรองว่าไม่ซ้ำ)"):
            row_override = dict(st.session_state.pending_dup["row"])
            row_override["สถานะ"] = "ยืนยันบันทึกซ้ำ (Override)"
            st.session_state.scans.append(row_override)
            st.session_state.pending_dup = None
            st.rerun()
        if col_cancel.button("ยกเลิกรายการซ้ำ"):
            st.session_state.pending_dup = None
            st.rerun()

    if not df_scans.empty:
        st.dataframe(
            df_scans.rename(columns={"total_value": "มูลค่ารวม (บาท)"}).iloc[::-1],
            use_container_width=True,
            hide_index=True,
        )

with t_box:
    st.subheader("เก็บใส่กล่อง ระบุวันที่คีย์ และสร้าง QR Code (รองรับการเบิกคืนของ Production)")
    if df_scans.empty:
        st.info("กรุณาคีย์ข้อมูลในแท็บ '1. คีย์รอบงาน & ดักซ้ำ 3 เงื่อนไข' ก่อน")
    else:
        b1, b2, b3, b4 = st.columns(4)
        box_id_in = b1.text_input("รหัสกล่อง (Box ID)", value=f"BOX-{len(st.session_state.boxes)+1:03d}")
        b_dept = b2.selectbox("แผนก", ["CL", "Body", "AU/AC"], key="b_dept")
        b_boi = b3.selectbox("รหัส BOI-CAT", boi_list, key="b_boi")
        b_date = b4.date_input("วันที่คีย์ (ติดหน้ากล่อง)", value=datetime.now().date(), key="b_date")

        matched = df_scans[
            (df_scans["แผนก"] == b_dept)
            & (df_scans["BOI-CAT"] == b_boi)
            & (df_scans["วันที่คีย์"] == b_date.strftime("%Y-%m-%d"))
        ]
        box_qty = int(matched["จำนวน"].sum()) if not matched.empty else 0
        box_val = float(matched["total_value"].sum()) if not matched.empty else 0.0
        parts_in_box = sorted(matched["Part_No"].unique().tolist()) if not matched.empty else []

        if st.button("สร้างป้ายกล่อง & QR Code", type="primary"):
            if box_qty == 0:
                st.warning("ไม่พบยอดคีย์ตามเงื่อนไขแผนก / BOI-CAT / วันที่คีย์ ที่เลือก")
            else:
                payload = {
                    "box_id": box_id_in.strip(),
                    "dept": b_dept,
                    "boi_cat": b_boi,
                    "key_date": b_date.strftime("%Y-%m-%d"),
                    "total_qty": box_qty,
                    "total_value": round(box_val, 2),
                    "parts": parts_in_box[:5],
                }
                st.session_state.boxes[payload["box_id"]] = payload
                st.success(f"สร้างข้อมูลกล่อง `{payload['box_id']}` (วันที่คีย์ {payload['key_date']}) สำเร็จ")

        if st.session_state.boxes:
            sel_b = st.selectbox("เลือกกล่องเพื่อดู QR Code และข้อมูลหน้ากล่อง", list(st.session_state.boxes.keys()))
            info = st.session_state.boxes[sel_b]
            q_left, q_right = st.columns([1, 2])
            with q_left:
                render_qr_card(info)
            with q_right:
                st.markdown(f"**รหัสกล่อง:** `{info['box_id']}` | **แผนก:** `{info['dept']}` | **BOI-CAT:** `{info['boi_cat']}`")
                st.markdown(f"**วันที่คีย์ (เผื่อ Production เบิกคืน):** `{info['key_date']}`")
                st.markdown(f"**ยอดรวมในกล่อง:** `{info['total_qty']:,}` ชิ้น | **มูลค่า:** `{info['total_value']:,.2f}` บาท")
                st.json(info)

with t_audit:
    st.subheader("ตรวจนับยอดหน้ากล่องผ่าน iPad ก่อนส่งทำลาย (Audit Verification)")
    if not st.session_state.boxes:
        st.info("ยังไม่มีกล่องที่สร้าง QR Code สำหรับตรวจนับ")
    else:
        a_box = st.selectbox("เลือก Box ID", list(st.session_state.boxes.keys()), key="a_box")
        p_data = st.session_state.boxes[a_box]
        sys_qty = int(p_data["total_qty"])

        ac1, ac2 = st.columns(2)
        ac1.metric("ยอดในระบบ / QR Code (ชิ้น)", f"{sys_qty:,}")
        cnt_qty = ac2.number_input("ยอดที่ตรวจนับจริงหน้ากล่อง (ชิ้น)", min_value=0, value=sys_qty, step=1)

        if st.button("ยืนยันผล Audit", type="primary"):
            diff = int(cnt_qty) - sys_qty
            res_status = "PASS" if diff == 0 else "MISMATCH"
            st.session_state.audits.append(
                {
                    "เวลาตรวจ": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Box ID": a_box,
                    "วันที่คีย์": p_data["key_date"],
                    "แผนก": p_data["dept"],
                    "BOI-CAT": p_data["boi_cat"],
                    "ยอดระบบ": sys_qty,
                    "ยอดนับจริง": int(cnt_qty),
                    "ผลต่าง": diff,
                    "สถานะ": res_status,
                }
            )
            if res_status == "PASS":
                st.success(f"✅ PASS: กล่อง `{a_box}` ยอดตรงกัน ({sys_qty} ชิ้น) พร้อมส่งทำลาย")
            else:
                st.error(f"❌ MISMATCH: กล่อง `{a_box}` ยอดไม่ตรงกัน (ผลต่าง {diff:+d} ชิ้น) ต้องตรวจสอบซ้ำ")

        if st.session_state.audits:
            st.dataframe(pd.DataFrame(st.session_state.audits), use_container_width=True, hide_index=True)

with t_export:
    st.subheader("สรุปรายงานส่ง Audit / ทำลาย และดาวน์โหลด Excel")
    if df_scans.empty:
        st.info("ยังไม่มีข้อมูลสำหรับสรุปรายงาน")
    else:
        sum_rep = (
            df_scans.groupby(["แผนก", "BOI-CAT", "วันที่คีย์"], as_index=False)
            .agg(
                จำนวนรอบที่คีย์=("Part_No", "count"),
                ยอดรวมชิ้น=("จำนวน", "sum"),
                ราคาต่อหน่วย=("ราคาต่อหน่วย", "first"),
                มูลค่ารวมบาท=("total_value", "sum"),
            )
            .sort_values(["แผนก", "BOI-CAT", "วันที่คีย์"])
        )
        st.dataframe(sum_rep, use_container_width=True, hide_index=True)

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            sum_rep.to_excel(writer, sheet_name="Summary_BOI_CAT", index=False)
            df_scans.to_excel(writer, sheet_name="Key_Log", index=False)
            if st.session_state.audits:
                pd.DataFrame(st.session_state.audits).to_excel(writer, sheet_name="Audit_Log", index=False)
        buf.seek(0)

        st.download_button(
            "ดาวน์โหลดรายงาน Excel (.xlsx)",
            data=buf,
            file_name="TO_BE_NG_Scrap_Audit_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
