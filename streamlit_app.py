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
        & (df_keyed["ยอดคีย์"].astype(int) == q_val)
        & (df_keyed["แผนก"] == dept)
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

if "keyed_rows" not in st.session_state:
    st.session_state.keyed_rows = []

if "box_counts" not in st.session_state:
    st.session_state.box_counts = []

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
df_boxes = pd.DataFrame(st.session_state.box_counts)

total_keyed_qty = int(df_keyed["ยอดคีย์"].sum()) if not df_keyed.empty else 0
total_box_qty = int(df_boxes["ยอดนับลงกล่อง"].sum()) if not df_boxes.empty else 0
overall_diff = total_box_qty - total_keyed_qty

# Header & Top KPIs
st.title("📦 NG Part & BOI-CAT Audit System (TO-BE)")
st.caption("แยกชัดเจนระหว่าง '1. คีย์ข้อมูลรับเข้า' กับ '2. สแกนนับยอดลงกล่อง' พร้อมคำนวณผลต่างอัตโนมัติ")

k1, k2, k3, k4 = st.columns(4)
k1.metric("ยอดคีย์รับเข้ารวม (ชิ้น)", f"{total_keyed_qty:,}")
k2.metric("ยอดสแกนนับลงกล่องรวม (ชิ้น)", f"{total_box_qty:,}")
k3.metric("ผลต่าง (นับลงกล่อง - คีย์)", f"{overall_diff:+,} ชิ้น")
k4.metric("จำนวนครั้งที่ดักคีย์ซ้ำ", f"{st.session_state.dup_blocked_count:,}")

t_dash, t_key, t_box, t_audit, t_export = st.tabs(
    [
        "📊 ภาพรวม 3 แผนก (AS-IS)",
        "1. คีย์ข้อมูลรับเข้า (กันคีย์ซ้ำ)",
        "2. สแกนนับยอดลงกล่อง & สร้าง QR",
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
# TAB 1: คีย์ข้อมูลรับเข้า (แยกส่วนชัดเจน + ดักซ้ำ 3 ตัวพร้อมกัน)
# ==========================================================
with t_key:
    st.subheader("ขั้นตอนที่ 1: คีย์ข้อมูลรับเข้าตามรอบที่ Production ส่ง")
    st.caption("ดักซ้ำพร้อมกัน 3 เงื่อนไข: Part Number + วัน/เวลาที่คีย์ + จำนวน | ระบุวันที่คีย์เพื่ออ้างอิงตอน Production มาเบิกคืน")

    tol_min = st.slider("ช่วงเวลาเทียบวัน/เวลาที่คีย์ซ้ำ (± นาที)", min_value=1, max_value=30, value=5)

    with st.form("form_key_in", clear_on_submit=True):
        r1c1, r1c2, r1c3 = st.columns([2.2, 1.4, 1.4])
        part_in = r1c1.text_input("Part Number", placeholder="เช่น PN-CL-8821")
        dept_in = r1c2.selectbox("แผนก Production", ["CL", "Body", "AU/AC"])
        boi_in = r1c3.selectbox("รหัส BOI-CAT (001-236)", boi_list)

        r2c1, r2c2, r2c3 = st.columns([1.5, 1.5, 1.5])
        key_date_in = r2c1.date_input("วันที่คีย์", value=datetime.now().date())
        key_time_in = r2c2.time_input("เวลาที่คีย์", value=datetime.now().time().replace(microsecond=0))
        qty_in = r2c3.number_input("จำนวนที่คีย์รับเข้า (ชิ้น)", min_value=1, value=1, step=1)

        submitted = st.form_submit_button("บันทึกยอดคีย์รับเข้า", type="primary")

    if submitted:
        p_clean = part_in.strip().upper()
        combined_dt = datetime.combine(key_date_in, key_time_in)
        if not p_clean:
            st.error("กรุณากรอก Part Number ก่อนบันทึก")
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
                "วันเวลาที่คีย์": combined_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "วันที่คีย์": key_date_in.strftime("%Y-%m-%d"),
                "Part_No": p_clean,
                "แผนก": dept_in,
                "BOI-CAT": boi_in,
                "ยอดคีย์": int(qty_in),
                "ราคาต่อหน่วย": u_price,
                "มูลค่าตามยอดคีย์": t_val,
                "สถานะ": "คีย์รับเข้าแล้ว",
            }
            if is_dup:
                st.session_state.dup_blocked_count += 1
                st.session_state.pending_dup = {"row": new_rec, "msg": dup_msg}
            else:
                st.session_state.keyed_rows.append(new_rec)
                st.success(f"✅ บันทึกยอดคีย์สำเร็จ: Part `{p_clean}` | แผนก `{dept_in}` | BOI-CAT `{boi_in}` | `{qty_in}` ชิ้น")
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
        st.markdown("### รายการที่คีย์รับเข้าแล้ว")
        st.dataframe(df_keyed.iloc[::-1], use_container_width=True, hide_index=True)
    else:
        st.info("ยังไม่มีข้อมูลที่คีย์รับเข้าในรอบนี้")

# ==========================================================
# TAB 2: สแกนนับยอดลงกล่อง & สร้าง QR (แยกส่วนชัดเจน + คำนวณผลต่าง)
# ==========================================================
with t_box:
    st.subheader("ขั้นตอนที่ 2: สแกนนับยอดลงกล่อง คำนวณผลต่าง และสร้าง QR Code")
    st.caption("แยกจากการคีย์รับเข้า: เลือกแผนก / BOI-CAT / วันที่คีย์ เพื่อเทียบ 'ยอดคีย์รับเข้า' กับ 'ยอดสแกนนับลงกล่อง' และคำนวณผลต่างทันที")

    if df_keyed.empty:
        st.info("กรุณาคีย์ข้อมูลรับเข้าในแท็บ '1. คีย์ข้อมูลรับเข้า (กันคีย์ซ้ำ)' ก่อน เพื่อใช้เทียบยอดตอนนับลงกล่อง")
    else:
        c1, c2, c3, c4 = st.columns([1.4, 1.2, 1.3, 1.3])
        box_id_in = c1.text_input("รหัสกล่อง (Box ID)", value=f"BOX-{len(st.session_state.box_counts)+1:03d}")
        b_dept = c2.selectbox("แผนก", ["CL", "Body", "AU/AC"], key="box_tab_dept")
        b_boi = c3.selectbox("รหัส BOI-CAT", boi_list, key="box_tab_boi")
        b_date = c4.date_input("วันที่คีย์ (ติดหน้ากล่อง)", value=datetime.now().date(), key="box_tab_date")

        b_date_str = b_date.strftime("%Y-%m-%d")
        matched_key = df_keyed[
            (df_keyed["แผนก"] == b_dept)
            & (df_keyed["BOI-CAT"] == b_boi)
            & (df_keyed["วันที่คีย์"] == b_date_str)
        ]

        keyed_ref_qty = int(matched_key["ยอดคีย์"].sum()) if not matched_key.empty else 0
        prev_counted_qty = (
            int(
                df_boxes[
                    (df_boxes["แผนก"] == b_dept)
                    & (df_boxes["BOI-CAT"] == b_boi)
                    & (df_boxes["วันที่คีย์"] == b_date_str)
                ]["ยอดนับลงกล่อง"].sum()
            )
            if not df_boxes.empty
            else 0
        )

        # กรอก / สแกนยอดนับจริงลงกล่อง
        n1, n2, n3 = st.columns(3)
        n1.metric("ยอดคีย์รับเข้าของกลุ่มนี้ (ชิ้น)", f"{keyed_ref_qty:,}")
        counted_now = n2.number_input(
            "ยอดสแกนนับจริงลงกล่องนี้ (ชิ้น)",
            min_value=0,
            value=max(0, keyed_ref_qty - prev_counted_qty),
            step=1,
        )
        # ผลต่างเทียบกับยอดคีย์รับเข้า (รวมยอดที่นับลงกล่องไปแล้วในกลุ่มเดียวกัน)
        cum_counted = prev_counted_qty + int(counted_now)
        diff_vs_key = cum_counted - keyed_ref_qty
        n3.metric("ผลต่าง (นับลงกล่องรวม - ยอดคีย์)", f"{diff_vs_key:+,} ชิ้น")

        if diff_vs_key == 0:
            st.success(f"✅ ยอดนับลงกล่องรวม ({cum_counted:,} ชิ้น) ตรงกับยอดคีย์รับเข้า ({keyed_ref_qty:,} ชิ้น) — ผลต่าง 0 ชิ้น")
        elif diff_vs_key > 0:
            st.warning(f"⚠️ ยอดนับลงกล่องเกินยอดคีย์รับเข้า {diff_vs_key:+,} ชิ้น (นับลงกล่องรวม {cum_counted:,} vs คีย์ {keyed_ref_qty:,})")
        else:
            st.error(f"⚠️ ยอดนับลงกล่องขาดจากยอดคีย์รับเข้า {diff_vs_key:+,} ชิ้น (นับลงกล่องรวม {cum_counted:,} vs คีย์ {keyed_ref_qty:,})")

        if st.button("บันทึกยอดนับลงกล่อง & สร้าง QR Code", type="primary"):
            box_code_clean = box_id_in.strip() or f"BOX-{len(st.session_state.box_counts)+1:03d}"
            u_price = float(price_map[b_boi])
            box_val = round(u_price * int(counted_now), 2)
            diff_this_box = int(counted_now) - keyed_ref_qty
            box_status = "ตรงกับยอดคีย์" if diff_vs_key == 0 else ("เกินยอดคีย์" if diff_vs_key > 0 else "ขาดจากยอดคีย์")

            box_record = {
                "เวลาที่นับลงกล่อง": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Box_ID": box_code_clean,
                "แผนก": b_dept,
                "BOI-CAT": b_boi,
                "วันที่คีย์": b_date_str,
                "ยอดคีย์อ้างอิง": keyed_ref_qty,
                "ยอดนับลงกล่อง": int(counted_now),
                "ผลต่างเทียบยอดคีย์": diff_this_box,
                "มูลค่ากล่อง (บาท)": box_val,
                "สถานะเทียบยอดคีย์": box_status,
            }
            st.session_state.box_counts.append(box_record)
            st.success(f"บันทึกยอดลงกล่อง `{box_code_clean}` (`{counted_now}` ชิ้น) และสร้าง QR Code เรียบร้อยแล้ว")
            st.rerun()

    # แสดงตารางผลต่างรายกล่อง & QR Code
    df_boxes_now = pd.DataFrame(st.session_state.box_counts)
    if not df_boxes_now.empty:
        st.markdown("### ตารางสรุปยอดนับลงกล่องและผลต่างเทียบยอดคีย์รับเข้า")
        st.dataframe(df_boxes_now.iloc[::-1], use_container_width=True, hide_index=True)

        st.markdown("### พิมพ์ / แสดง QR Code ประจำกล่อง (ระบุวันที่คีย์เผื่อ Production เบิกคืน)")
        sel_box_idx = st.selectbox(
            "เลือกรายการกล่องเพื่อดู QR Code",
            options=list(range(len(df_boxes_now))),
            format_func=lambda idx: f"{df_boxes_now.iloc[idx]['Box_ID']} | {df_boxes_now.iloc[idx]['แผนก']} | BOI-{df_boxes_now.iloc[idx]['BOI-CAT']} | วันที่คีย์ {df_boxes_now.iloc[idx]['วันที่คีย์']} ({df_boxes_now.iloc[idx]['ยอดนับลงกล่อง']} ชิ้น)",
        )
        row_sel = df_boxes_now.iloc[sel_box_idx]
        qr_payload = {
            "box_id": row_sel["Box_ID"],
            "dept": row_sel["แผนก"],
            "boi_cat": row_sel["BOI-CAT"],
            "key_date": row_sel["วันที่คีย์"],
            "box_counted_qty": int(row_sel["ยอดนับลงกล่อง"]),
            "keyed_ref_qty": int(row_sel["ยอดคีย์อ้างอิง"]),
            "diff_vs_key": int(row_sel["ผลต่างเทียบยอดคีย์"]),
            "value_thb": float(row_sel["มูลค่ากล่อง (บาท)"]),
        }
        q_col1, q_col2 = st.columns([1, 2])
        with q_col1:
            render_qr_card(qr_payload)
        with q_col2:
            st.markdown(f"**Box ID:** `{qr_payload['box_id']}` | **แผนก:** `{qr_payload['dept']}` | **BOI-CAT:** `{qr_payload['boi_cat']}`")
            st.markdown(f"**วันที่คีย์:** `{qr_payload['key_date']}` | **ยอดนับลงกล่อง:** `{qr_payload['box_counted_qty']:,}` ชิ้น")
            st.markdown(f"**ยอดคีย์อ้างอิง:** `{qr_payload['keyed_ref_qty']:,}` ชิ้น | **ผลต่าง:** `{qr_payload['diff_vs_key']:+,}` ชิ้น")
            st.json(qr_payload)

# ==========================================================
# TAB 3: iPad ตรวจนับ (Audit)
# ==========================================================
with t_audit:
    st.subheader("ขั้นตอนที่ 3: ตรวจนับหน้ากล่องผ่าน iPad ก่อนส่งทำลาย (Audit Verification)")
    df_boxes_aud = pd.DataFrame(st.session_state.box_counts)
    if df_boxes_aud.empty:
        st.info("ยังไม่มีข้อมูลกล่องที่นับลงกล่องและสร้าง QR Code")
    else:
        pick_i = st.selectbox(
            "เลือกกล่องที่ต้องการตรวจนับ",
            options=list(range(len(df_boxes_aud))),
            format_func=lambda idx: f"{df_boxes_aud.iloc[idx]['Box_ID']} (ยอดใน QR/กล่อง: {df_boxes_aud.iloc[idx]['ยอดนับลงกล่อง']} ชิ้น | วันที่คีย์ {df_boxes_aud.iloc[idx]['วันที่คีย์']})",
        )
        b_row = df_boxes_aud.iloc[pick_i]
        qr_qty = int(b_row["ยอดนับลงกล่อง"])

        ac1, ac2 = st.columns(2)
        ac1.metric("ยอดใน QR Code / หน้ากล่อง (ชิ้น)", f"{qr_qty:,}")
        audit_actual = ac2.number_input("ยอดที่ตรวจนับซ้ำจริงบน iPad (ชิ้น)", min_value=0, value=qr_qty, step=1)

        if st.button("บันทึกผล Audit กล่องนี้", type="primary"):
            audit_diff = int(audit_actual) - qr_qty
            a_status = "PASS" if audit_diff == 0 else "MISMATCH"
            st.session_state.audits.append(
                {
                    "เวลาตรวจ": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Box_ID": b_row["Box_ID"],
                    "แผนก": b_row["แผนก"],
                    "BOI-CAT": b_row["BOI-CAT"],
                    "วันที่คีย์": b_row["วันที่คีย์"],
                    "ยอดใน QR": qr_qty,
                    "ยอดนับ Audit": int(audit_actual),
                    "ผลต่าง Audit": audit_diff,
                    "สถานะ Audit": a_status,
                }
            )
            if a_status == "PASS":
                st.success(f"✅ PASS: กล่อง `{b_row['Box_ID']}` ยอดตรงกัน ({qr_qty:,} ชิ้น) พร้อมส่งทำลาย")
            else:
                st.error(f"❌ MISMATCH: กล่อง `{b_row['Box_ID']}` ยอดไม่ตรงกัน (ผลต่าง {audit_diff:+,} ชิ้น)")

        if st.session_state.audits:
            st.dataframe(pd.DataFrame(st.session_state.audits).iloc[::-1], use_container_width=True, hide_index=True)

# ==========================================================
# TAB 4: รายงาน & ส่งออก Excel
# ==========================================================
with t_export:
    st.subheader("ขั้นตอนที่ 4: สรุปผลต่าง คีย์ vs นับลงกล่อง และส่งออก Excel")
    if df_keyed.empty and df_boxes.empty:
        st.info("ยังไม่มีข้อมูลสำหรับสรุปรายงาน")
    else:
        key_grp = (
            df_keyed.groupby(["แผนก", "BOI-CAT", "วันที่คีย์"], as_index=False)
            .agg(
                จำนวนรอบคีย์=("Part_No", "count"),
                ยอดคีย์รวม=("ยอดคีย์", "sum"),
                ราคาต่อหน่วย=("ราคาต่อหน่วย", "first"),
            )
            if not df_keyed.empty
            else pd.DataFrame(columns=["แผนก", "BOI-CAT", "วันที่คีย์", "จำนวนรอบคีย์", "ยอดคีย์รวม", "ราคาต่อหน่วย"])
        )

        box_grp = (
            df_boxes.groupby(["แผนก", "BOI-CAT", "วันที่คีย์"], as_index=False)
            .agg(
                จำนวนกล่อง=("Box_ID", "count"),
                ยอดนับลงกล่องรวม=("ยอดนับลงกล่อง", "sum"),
            )
            if not df_boxes.empty
            else pd.DataFrame(columns=["แผนก", "BOI-CAT", "วันที่คีย์", "จำนวนกล่อง", "ยอดนับลงกล่องรวม"])
        )

        merged_rep = pd.merge(key_grp, box_grp, on=["แผนก", "BOI-CAT", "วันที่คีย์"], how="outer").fillna(0)
        for col in ["จำนวนรอบคีย์", "ยอดคีย์รวม", "จำนวนกล่อง", "ยอดนับลงกล่องรวม"]:
            merged_rep[col] = merged_rep[col].astype(int)
        merged_rep["ราคาต่อหน่วย"] = pd.to_numeric(merged_rep["ราคาต่อหน่วย"], errors="coerce").fillna(0.0)
        merged_rep["ผลต่าง (นับกล่อง - คีย์)"] = merged_rep["ยอดนับลงกล่องรวม"] - merged_rep["ยอดคีย์รวม"]
        merged_rep["มูลค่านับลงกล่อง (บาท)"] = (merged_rep["ยอดนับลงกล่องรวม"] * merged_rep["ราคาต่อหน่วย"]).round(2)
        merged_rep = merged_rep.sort_values(["แผนก", "BOI-CAT", "วันที่คีย์"])

        st.dataframe(merged_rep, use_container_width=True, hide_index=True)

        excel_out = io.BytesIO()
        with pd.ExcelWriter(excel_out, engine="openpyxl") as writer:
            merged_rep.to_excel(writer, sheet_name="Key_vs_Box_Variance", index=False)
            if not df_keyed.empty:
                df_keyed.to_excel(writer, sheet_name="Keyed_Log", index=False)
            if not df_boxes.empty:
                df_boxes.to_excel(writer, sheet_name="Box_Count_Log", index=False)
            if st.session_state.audits:
                pd.DataFrame(st.session_state.audits).to_excel(writer, sheet_name="Audit_Log", index=False)
        excel_out.seek(0)

        st.download_button(
            "ดาวน์โหลดรายงาน Excel (.xlsx)",
            data=excel_out,
            file_name="TO_BE_Key_vs_Box_Variance_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
            "ดาวน์โหลดรายงาน Excel (.xlsx)",
            data=buf,
            file_name="TO_BE_NG_Scrap_Audit_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
