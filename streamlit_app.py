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
    df_keyed: pd.DataFrame,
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
    if df_keyed.empty:
        return False, ""

    p_clean = str(part_no).strip().upper()
    q_val = int(qty)

    cand = df_keyed[
        (df_keyed["Part_No"].astype(str).str.strip().str.upper() == p_clean)
        & (df_keyed["ยอดรับเข้า"].astype(int) == q_val)
        & (df_keyed["แผนก"] == dept)
    ].copy()

    if cand.empty:
        return False, ""

    cand["dt_obj"] = pd.to_datetime(cand["วันเวลาที่สแกนรับ"])
    diffs = (cand["dt_obj"] - key_dt).abs()
    hits = cand[diffs <= timedelta(minutes=window_minutes)]

    if not hits.empty:
        last_str = hits["วันเวลาที่สแกนรับ"].iloc[-1]
        return (
            True,
            f"พบรายการซ้ำพร้อมกัน: Part `{p_clean}` | จำนวน `{q_val}` ชิ้น | วันเวลาใกล้เคียง `{last_str}` (ภายใน ±{window_minutes} นาที)",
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

if "keyed_rows" not in st.session_state:
    st.session_state.keyed_rows = []

if "part_scans" not in st.session_state:
    st.session_state.part_scans = []

if "created_qrs" not in st.session_state:
    st.session_state.created_qrs = []

if "audits" not in st.session_state:
    st.session_state.audits = []

if "dup_blocked_count" not in st.session_state:
    st.session_state.dup_blocked_count = 0

if "pending_dup" not in st.session_state:
    st.session_state.pending_dup = None

price_map = st.session_state.boi_df.set_index("boi_cat")["unit_price"].to_dict()
boi_list = st.session_state.boi_df["boi_cat"].tolist()
baseline_df = build_baseline_summary()

df_keyed = pd.DataFrame(st.session_state.keyed_rows)
df_scans = pd.DataFrame(st.session_state.part_scans)
df_qrs = pd.DataFrame(st.session_state.created_qrs)

total_keyed_qty = int(df_keyed["ยอดรับเข้า"].sum()) if not df_keyed.empty else 0
total_scanned_qty = int(df_scans["จำนวนที่สแกนนับ"].sum()) if not df_scans.empty else 0
overall_diff = total_scanned_qty - total_keyed_qty

st.title("📦 NG Part & BOI-CAT Audit System (TO-BE)")
st.caption("สแกนได้ทั้ง '1. สแกนรับเข้า (กันซ้ำ 3 เงื่อนไข)' และ '2. สแกน Part นับยอดลงกล่อง & สร้าง QR' พร้อมคำนวณผลต่างอัตโนมัติ")

k1, k2, k3, k4 = st.columns(4)
k1.metric("ยอดสแกนรับเข้ารวม (ชิ้น)", f"{total_keyed_qty:,}")
k2.metric("ยอดสแกนนับลงกล่องรวม (ชิ้น)", f"{total_scanned_qty:,}")
k3.metric("ผลต่าง (สแกนนับ - รับเข้า)", f"{overall_diff:+,} ชิ้น")
k4.metric("จำนวนครั้งที่ดักซ้ำ", f"{st.session_state.dup_blocked_count:,}")

t_dash, t_key, t_scan, t_audit, t_export = st.tabs(
    [
        "📊 ภาพรวม 3 แผนก (AS-IS)",
        "1. สแกนรับเข้า (กันซ้ำ 3 เงื่อนไข)",
        "2. สแกน Part นับยอด & สร้าง QR",
        "3. iPad ตรวจนับ (Audit)",
        "4. รายงาน & ส่งออก Excel",
    ]
)

# ==========================================================
# TAB 0: ภาพรวม 3 แผนก
# ==========================================================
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

# ==========================================================
# TAB 1: สแกนรับเข้า (รองรับยิงสแกน + ดักซ้ำ 3 ตัวพร้อมกัน)
# ==========================================================
with t_key:
    st.subheader("ขั้นตอนที่ 1: สแกนรับ Part Number เข้าระบบตามรอบที่ Production ส่ง")
    st.caption("ยิงบาร์โค้ด/สแกน Part Number ได้เลย | ดักซ้ำพร้อมกัน: Part Number + วัน/เวลาที่สแกนรับ + จำนวน | ระบุวันที่คีย์เพื่ออ้างอิงตอน Production มาเบิกคืน")

    tol_min = st.slider("ช่วงเวลาเทียบวัน/เวลาซ้ำ (± นาที)", min_value=1, max_value=30, value=5)

    with st.form("form_scan_receive", clear_on_submit=True):
        r1c1, r1c2, r1c3 = st.columns([2.2, 1.4, 1.4])
        part_in = r1c1.text_input("สแกน / กรอก Part Number (รับเข้า)", placeholder="ยิงสแกนหรือพิมพ์ Part Number เช่น PN-CL-8821")
        dept_in = r1c2.selectbox("แผนก Production", ["CL", "Body", "AU/AC"])
        boi_in = r1c3.selectbox("รหัส BOI-CAT (001-236)", boi_list)

        r2c1, r2c2, r2c3 = st.columns([1.5, 1.5, 1.5])
        key_date_in = r2c1.date_input("วันที่คีย์/รับเข้า", value=datetime.now().date())
        key_time_in = r2c2.time_input("เวลาที่สแกนรับ", value=datetime.now().time().replace(microsecond=0))
        qty_in = r2c3.number_input("จำนวนที่สแกนรับเข้า (ชิ้น)", min_value=1, value=1, step=1)

        submitted = st.form_submit_button("บันทึกยอดสแกนรับเข้า", type="primary")

    if submitted:
        p_clean = part_in.strip().upper()
        combined_dt = datetime.combine(key_date_in, key_time_in)
        if not p_clean:
            st.error("กรุณาสแกนหรือกรอก Part Number ก่อนบันทึก")
        else:
            is_dup, dup_msg = check_3factor_duplicate(
                df_keyed=df_keyed,
                part_no=p_clean,
                key_dt=combined_dt,
                qty=int(qty_in),
                dept=dept_in,
                window_minutes=tol_min,
            )
            u_price = float(price_map[boi_in])
            t_val = round(u_price * int(qty_in), 2)
            new_rec = {
                "วันเวลาที่สแกนรับ": combined_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "วันที่คีย์": key_date_in.strftime("%Y-%m-%d"),
                "Part_No": p_clean,
                "แผนก": dept_in,
                "BOI-CAT": boi_in,
                "ยอดรับเข้า": int(qty_in),
                "ราคาต่อหน่วย": u_price,
                "มูลค่าตามยอดรับเข้า": t_val,
                "สถานะ": "สแกนรับเข้าแล้ว",
            }
            if is_dup:
                st.session_state.dup_blocked_count += 1
                st.session_state.pending_dup = {"row": new_rec, "msg": dup_msg}
            else:
                st.session_state.keyed_rows.append(new_rec)
                st.success(f"✅ สแกนรับเข้าสำเร็จ: Part `{p_clean}` | แผนก `{dept_in}` | BOI-CAT `{boi_in}` | `{qty_in}` ชิ้น")
                st.rerun()

    if st.session_state.pending_dup is not None:
        st.warning(f"🚫 {st.session_state.pending_dup['msg']} — ระบบบล็อกการบันทึกซ้ำอัตโนมัติ")
        col_ok, col_cancel = st.columns([1, 1])
        if col_ok.button("ยืนยันบันทึกซ้ำ (กรณีหัวหน้างานรับรองว่าไม่ซ้ำ)"):
            row_ov = dict(st.session_state.pending_dup["row"])
            row_ov["สถานะ"] = "ยืนยันบันทึกซ้ำ (Override)"
            st.session_state.keyed_rows.append(row_ov)
            st.session_state.pending_dup = None
            st.rerun()
        if col_cancel.button("ยกเลิกรายการซ้ำ"):
            st.session_state.pending_dup = None
            st.rerun()

    if not df_keyed.empty:
        st.markdown("### รายการที่สแกนรับเข้าแล้ว")
        st.dataframe(df_keyed.iloc[::-1], use_container_width=True, hide_index=True)
    else:
        st.info("ยังไม่มีข้อมูลที่สแกนรับเข้าในรอบนี้")

# ==========================================================
# TAB 2: สแกน Part Number มานับยอด & สร้าง QR
# ==========================================================
with t_scan:
    st.subheader("ขั้นตอนที่ 2: สแกน Part Number มานับยอดลงกล่อง คำนวณผลต่าง และสร้าง QR Code")
    st.caption("สแกน/กรอก Part Number เพื่อบวกยอดนับลงกล่อง เทียบกับยอดสแกนรับเข้าอัตโนมัติ แล้วสร้าง QR Code แปะหน้ากล่อง (ระบุวันที่คีย์)")

    s1, s2, s3, s4 = st.columns([1.3, 1.2, 1.3, 1.3])
    box_target = s1.text_input("รหัสกล่องเป้าหมาย (Box ID)", value=f"BOX-{len(st.session_state.created_qrs)+1:03d}")
    sc_dept = s2.selectbox("แผนก", ["CL", "Body", "AU/AC"], key="sc_dept")
    sc_boi = s3.selectbox("รหัส BOI-CAT", boi_list, key="sc_boi")
    sc_key_date = s4.date_input("วันที่คีย์ (อ้างอิงกล่อง/เบิกคืน)", value=datetime.now().date(), key="sc_key_date")
    sc_key_date_str = sc_key_date.strftime("%Y-%m-%d")

    with st.form("form_scan_part", clear_on_submit=True):
        f1, f2, f3 = st.columns([2.5, 1.2, 1.3])
        scan_part_in = f1.text_input("สแกน / กรอก Part Number (นับลงกล่อง)", placeholder="ยิงบาร์โค้ดหรือพิมพ์ Part Number เช่น PN-CL-8821")
        scan_qty_in = f2.number_input("จำนวนที่นับได้ต่อการสแกน", min_value=1, value=1, step=1)
        scan_btn = st.form_submit_button("สแกนบวกยอดนับ", type="primary")

    if scan_btn:
        sp_clean = scan_part_in.strip().upper()
        if not sp_clean:
            st.error("กรุณาสแกนหรือกรอก Part Number ก่อน")
        else:
            st.session_state.part_scans.append(
                {
                    "เวลาสแกนนับ": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Box_ID": box_target.strip() or f"BOX-{len(st.session_state.created_qrs)+1:03d}",
                    "แผนก": sc_dept,
                    "BOI-CAT": sc_boi,
                    "วันที่คีย์": sc_key_date_str,
                    "Part_No": sp_clean,
                    "จำนวนที่สแกนนับ": int(scan_qty_in),
                }
            )
            st.success(f"✅ สแกนนับ Part `{sp_clean}` จำนวน `+{int(scan_qty_in)}` ชิ้น ลงกล่อง `{box_target.strip()}`")
            st.rerun()

    df_scans_now = pd.DataFrame(st.session_state.part_scans)

    keyed_grp_qty = (
        int(
            df_keyed[
                (df_keyed["แผนก"] == sc_dept)
                & (df_keyed["BOI-CAT"] == sc_boi)
                & (df_keyed["วันที่คีย์"] == sc_key_date_str)
            ]["ยอดรับเข้า"].sum()
        )
        if not df_keyed.empty
        else 0
    )

    scanned_grp_qty = (
        int(
            df_scans_now[
                (df_scans_now["แผนก"] == sc_dept)
                & (df_scans_now["BOI-CAT"] == sc_boi)
                & (df_scans_now["วันที่คีย์"] == sc_key_date_str)
            ]["จำนวนที่สแกนนับ"].sum()
        )
        if not df_scans_now.empty
        else 0
    )

    grp_diff = scanned_grp_qty - keyed_grp_qty

    m_a, m_b, m_c = st.columns(3)
    m_a.metric("ยอดสแกนรับเข้า (กลุ่มที่เลือก)", f"{keyed_grp_qty:,} ชิ้น")
    m_b.metric("ยอดสแกนนับได้ (กลุ่มที่เลือก)", f"{scanned_grp_qty:,} ชิ้น")
    m_c.metric("ผลต่าง (สแกนนับ - รับเข้า)", f"{grp_diff:+,} ชิ้น")

    if grp_diff == 0:
        st.success(f"ยอดสแกนนับ ({scanned_grp_qty:,} ชิ้น) ตรงกับยอดสแกนรับเข้า ({keyed_grp_qty:,} ชิ้น) — ผลต่าง 0 ชิ้น")
    elif grp_diff > 0:
        st.warning(f"ยอดสแกนนับเกินยอดสแกนรับเข้า {grp_diff:+,} ชิ้น (สแกนนับ {scanned_grp_qty:,} vs รับเข้า {keyed_grp_qty:,})")
    else:
        st.error(f"ยอดสแกนนับขาดจากยอดสแกนรับเข้า {grp_diff:+,} ชิ้น (สแกนนับ {scanned_grp_qty:,} vs รับเข้า {keyed_grp_qty:,})")

    if not df_scans_now.empty:
        st.markdown("### ประวัติการสแกน Part Number มานับยอด")
        st.dataframe(df_scans_now.iloc[::-1], use_container_width=True, hide_index=True)

        st.markdown("### สร้าง QR Code ประจำกล่องจากยอดที่สแกนนับ")
        box_scans = df_scans_now[
            (df_scans_now["แผนก"] == sc_dept)
            & (df_scans_now["BOI-CAT"] == sc_boi)
            & (df_scans_now["วันที่คีย์"] == sc_key_date_str)
        ]
        box_counted_total = int(box_scans["จำนวนที่สแกนนับ"].sum()) if not box_scans.empty else 0
        scanned_parts_list = sorted(box_scans["Part_No"].unique().tolist()) if not box_scans.empty else []

        if st.button("สร้าง QR Code กล่องนี้ (ตามยอดที่สแกนนับ)", type="primary"):
            if box_counted_total <= 0:
                st.warning("ยังไม่มียอดสแกนนับสำหรับกลุ่มนี้")
            else:
                u_price = float(price_map[sc_boi])
                est_box_val = round(u_price * box_counted_total, 2)
                qr_rec = {
                    "สร้างเมื่อ": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Box_ID": box_target.strip() or f"BOX-{len(st.session_state.created_qrs)+1:03d}",
                    "แผนก": sc_dept,
                    "BOI-CAT": sc_boi,
                    "วันที่คีย์": sc_key_date_str,
                    "ยอดรับเข้าอ้างอิง": keyed_grp_qty,
                    "ยอดสแกนนับลงกล่อง": box_counted_total,
                    "ผลต่างเทียบยอดรับเข้า": grp_diff,
                    "มูลค่าประมาณการ (บาท)": est_box_val,
                    "รายการ Part ที่สแกน": ", ".join(scanned_parts_list[:8]),
                }
                st.session_state.created_qrs.append(qr_rec)
                st.success(f"สร้าง QR Code สำหรับกล่อง `{qr_rec['Box_ID']}` เรียบร้อยแล้ว")
                st.rerun()

    df_qrs_now = pd.DataFrame(st.session_state.created_qrs)
    if not df_qrs_now.empty:
        st.markdown("### รายการ QR Code ที่สร้างแล้ว")
        sel_qr = st.selectbox(
            "เลือก QR Code เพื่อดู/พิมพ์แปะหน้ากล่อง",
            options=list(range(len(df_qrs_now))),
            format_func=lambda i: f"{df_qrs_now.iloc[i]['Box_ID']} | {df_qrs_now.iloc[i]['แผนก']} | BOI-{df_qrs_now.iloc[i]['BOI-CAT']} | วันที่คีย์ {df_qrs_now.iloc[i]['วันที่คีย์']} ({df_qrs_now.iloc[i]['ยอดสแกนนับลงกล่อง']} ชิ้น)",
        )
        r_qr = df_qrs_now.iloc[sel_qr]
        payload = {
            "box_id": r_qr["Box_ID"],
            "dept": r_qr["แผนก"],
            "boi_cat": r_qr["BOI-CAT"],
            "key_date": r_qr["วันที่คีย์"],
            "scanned_box_qty": int(r_qr["ยอดสแกนนับลงกล่อง"]),
            "keyed_ref_qty": int(r_qr["ยอดรับเข้าอ้างอิง"]),
            "diff_vs_key": int(r_qr["ผลต่างเทียบยอดรับเข้า"]),
            "value_thb": float(r_qr["มูลค่าประมาณการ (บาท)"]),
        }
        q1, q2 = st.columns([1, 2])
        with q1:
            render_qr_card(payload)
        with q2:
            st.markdown(f"**Box ID:** `{payload['box_id']}` | **แผนก:** `{payload['dept']}` | **BOI-CAT:** `{payload['boi_cat']}`")
            st.markdown(f"**วันที่คีย์ (เผื่อ Production เบิกคืน):** `{payload['key_date']}`")
            st.markdown(f"**ยอดสแกนนับลงกล่อง:** `{payload['scanned_box_qty']:,}` ชิ้น | **ยอดรับเข้าอ้างอิง:** `{payload['keyed_ref_qty']:,}` ชิ้น | **ผลต่าง:** `{payload['diff_vs_key']:+,}` ชิ้น")
            st.json(payload)

# ==========================================================
# TAB 3: iPad ตรวจนับ (Audit)
# ==========================================================
with t_audit:
    st.subheader("ขั้นตอนที่ 3: ตรวจนับหน้ากล่องผ่าน iPad ก่อนส่งทำลาย (Audit Verification)")
    df_qrs_aud = pd.DataFrame(st.session_state.created_qrs)
    if df_qrs_aud.empty:
        st.info("ยังไม่มี QR Code กล่องที่สร้างจากแท็บ '2. สแกน Part นับยอด & สร้าง QR'")
    else:
        pick_a = st.selectbox(
            "เลือกกล่องที่ต้องการตรวจนับ",
            options=list(range(len(df_qrs_aud))),
            format_func=lambda i: f"{df_qrs_aud.iloc[i]['Box_ID']} (ยอดใน QR: {df_qrs_aud.iloc[i]['ยอดสแกนนับลงกล่อง']} ชิ้น | วันที่คีย์ {df_qrs_aud.iloc[i]['วันที่คีย์']})",
        )
        b_item = df_qrs_aud.iloc[pick_a]
        qr_q = int(b_item["ยอดสแกนนับลงกล่อง"])

        ac1, ac2 = st.columns(2)
        ac1.metric("ยอดใน QR Code / หน้ากล่อง (ชิ้น)", f"{qr_q:,}")
        aud_actual = ac2.number_input("ยอดที่ตรวจนับซ้ำจริงบน iPad (ชิ้น)", min_value=0, value=qr_q, step=1)

        if st.button("บันทึกผล Audit กล่องนี้", type="primary"):
            a_diff = int(aud_actual) - qr_q
            a_stat = "PASS" if a_diff == 0 else "MISMATCH"
            st.session_state.audits.append(
                {
                    "เวลาตรวจ": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Box_ID": b_item["Box_ID"],
                    "แผนก": b_item["แผนก"],
                    "BOI-CAT": b_item["BOI-CAT"],
                    "วันที่คีย์": b_item["วันที่คีย์"],
                    "ยอดใน QR": qr_q,
                    "ยอดนับ Audit": int(aud_actual),
                    "ผลต่าง Audit": a_diff,
                    "สถานะ Audit": a_stat,
                }
            )
            if a_stat == "PASS":
                st.success(f"✅ PASS: กล่อง `{b_item['Box_ID']}` ยอดตรงกัน ({qr_q:,} ชิ้น) พร้อมส่งทำลาย")
            else:
                st.error(f"❌ MISMATCH: กล่อง `{b_item['Box_ID']}` ยอดไม่ตรงกัน (ผลต่าง {a_diff:+,} ชิ้น)")

        if st.session_state.audits:
            st.dataframe(pd.DataFrame(st.session_state.audits).iloc[::-1], use_container_width=True, hide_index=True)

# ==========================================================
# TAB 4: รายงาน & ส่งออก Excel
# ==========================================================
with t_export:
    st.subheader("ขั้นตอนที่ 4: สรุปผลต่าง (สแกน Part นับ vs ยอดสแกนรับเข้า) และส่งออก Excel")
    if df_keyed.empty and df_scans.empty:
        st.info("ยังไม่มีข้อมูลสำหรับสรุปรายงาน")
    else:
        key_sum = (
            df_keyed.groupby(["แผนก", "BOI-CAT", "วันที่คีย์"], as_index=False)
            .agg(
                จำนวนรอบสแกนรับ=("Part_No", "count"),
                ยอดรับเข้ารวม=("ยอดรับเข้า", "sum"),
                ราคาต่อหน่วย=("ราคาต่อหน่วย", "first"),
            )
            if not df_keyed.empty
            else pd.DataFrame(columns=["แผนก", "BOI-CAT", "วันที่คีย์", "จำนวนรอบสแกนรับ", "ยอดรับเข้ารวม", "ราคาต่อหน่วย"])
        )

        scan_sum = (
            df_scans.groupby(["แผนก", "BOI-CAT", "วันที่คีย์"], as_index=False)
            .agg(
                จำนวนครั้งที่สแกนนับ=("Part_No", "count"),
                ยอดสแกนนับรวม=("จำนวนที่สแกนนับ", "sum"),
            )
            if not df_scans.empty
            else pd.DataFrame(columns=["แผนก", "BOI-CAT", "วันที่คีย์", "จำนวนครั้งที่สแกนนับ", "ยอดสแกนนับรวม"])
        )

        rep_merged = pd.merge(key_sum, scan_sum, on=["แผนก", "BOI-CAT", "วันที่คีย์"], how="outer").fillna(0)
        for col in ["จำนวนรอบสแกนรับ", "ยอดรับเข้ารวม", "จำนวนครั้งที่สแกนนับ", "ยอดสแกนนับรวม"]:
            rep_merged[col] = rep_merged[col].astype(int)
        rep_merged["ราคาต่อหน่วย"] = pd.to_numeric(rep_merged["ราคาต่อหน่วย"], errors="coerce").fillna(0.0)
        rep_merged["ผลต่าง (สแกนนับ - รับเข้า)"] = rep_merged["ยอดสแกนนับรวม"] - rep_merged["ยอดรับเข้ารวม"]
        rep_merged["มูลค่ายอดสแกนนับ (บาท)"] = (rep_merged["ยอดสแกนนับรวม"] * rep_merged["ราคาต่อหน่วย"]).round(2)
        rep_merged = rep_merged.sort_values(["แผนก", "BOI-CAT", "วันที่คีย์"])

        st.dataframe(rep_merged, use_container_width=True, hide_index=True)

        excel_buf = io.BytesIO()
        with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
            rep_merged.to_excel(writer, sheet_name="Receive_vs_Scan_Variance", index=False)
            if not df_keyed.empty:
                df_keyed.to_excel(writer, sheet_name="Receive_Scan_Log", index=False)
            if not df_scans.empty:
                df_scans.to_excel(writer, sheet_name="Part_Count_Scan_Log", index=False)
            if not df_qrs.empty:
                df_qrs.to_excel(writer, sheet_name="QR_Boxes", index=False)
            if st.session_state.audits:
                pd.DataFrame(st.session_state.audits).to_excel(writer, sheet_name="Audit_Log", index=False)
        excel_buf.seek(0)

        st.download_button(
            label="ดาวน์โหลดรายงาน Excel (.xlsx)",
            data=excel_buf,
            file_name="TO_BE_Receive_vs_Count_Scan_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
