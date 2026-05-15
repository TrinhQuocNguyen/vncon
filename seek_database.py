"""
seek_database.py — Reseed SQLite conference database with 30 records.

Usage:
    python seek_database.py
"""

from __future__ import annotations

import json
import random
import sqlite3
from datetime import datetime, timedelta

import database
from data import CAP_LIST, HINH_THUC_LIST, LINH_VUC_LIST, TRUONG_LIST


def _date_str(days_from_now: int) -> str:
    return (datetime.now() + timedelta(days=days_from_now)).strftime("%d/%m/%Y")


def _build_rows(n: int = 30) -> list[dict]:
    random.seed(20260514)

    languages = ["Tiếng Việt", "Tiếng Anh", "Song ngữ"]
    venues = [
        "736 Nguyễn Trãi, Q.5, TP.HCM",
        "268 Lý Thường Kiệt, Q.10, TP.HCM",
        "59C Nguyễn Đình Chiểu, Q.3, TP.HCM",
        "Linh Trung, TP. Thủ Đức, TP.HCM",
        "Hình thức trực tuyến (Zoom/Google Meet)",
    ]
    chi_muc_pool = [
        ["Google Scholar"],
        ["VCI", "Google Scholar"],
        ["Scopus", "Google Scholar"],
        ["ISI (WoS)", "Scopus", "Google Scholar"],
    ]

    rows: list[dict] = []
    for i in range(1, n + 1):
        linh_vuc = LINH_VUC_LIST[(i - 1) % len(LINH_VUC_LIST)]
        cap = CAP_LIST[i % len(CAP_LIST)]
        hinh_thuc = HINH_THUC_LIST[(i + 1) % len(HINH_THUC_LIST)]
        don_vi = TRUONG_LIST[(i - 1) % len(TRUONG_LIST)]

        tom_tat_days = 4 + i * 2
        full_days = tom_tat_days + random.randint(5, 18)
        event_days = full_days + random.randint(25, 110)
        has_score = 1 if i % 4 in (0, 1) else 0
        chi_muc = chi_muc_pool[(i - 1) % len(chi_muc_pool)]

        base_slug = f"conf{i:02d}"

        row = {
            "ten_hoi_thao": f"Hội thảo Khoa học {linh_vuc} và Ứng dụng thực tiễn {2026 + (i % 2)} (#{i:02d})",
            "ten_tieng_anh": f"Conference on {linh_vuc} and Applied Research {2026 + (i % 2)} (#{i:02d})",
            "don_vi_to_chuc": don_vi,
            "linh_vuc": linh_vuc,
            "cap_hoi_thao": cap,
            "hinh_thuc": hinh_thuc,
            "dia_diem": random.choice(venues),
            "ngon_ngu": random.choice(languages),
            "deadline_tom_tat": _date_str(tom_tat_days),
            "deadline_bai_day_du": _date_str(full_days),
            "ngay_to_chuc": _date_str(event_days),
            "phi_tham_du": "Miễn phí" if i % 3 == 0 else f"{(i % 7 + 1) * 300_000:,}đ".replace(",", "."),
            "co_tinh_diem_hdgsnn": has_score,
            "ten_tap_chi_ky_yeu": (
                "Tạp chí Khoa học Ứng dụng (Google Scholar)"
                if not has_score
                else "Proceedings Indexed by Scopus/ISI"
            ),
            "khung_diem": "0.5 – 1.0 điểm" if has_score else "",
            "hoi_dong_nganh": f"Hội đồng ngành {linh_vuc}",
            "chi_muc_quoc_te": json.dumps(chi_muc, ensure_ascii=False),
            "email_lien_he": f"{base_slug}@hvu.edu.vn",
            "so_dien_thoai_zalo": f"0909{100000 + i:06d}",
            "link_zalo_nhom": f"https://zalo.me/g/{base_slug}",
            "link_facebook": f"https://facebook.com/{base_slug}",
            "website": f"https://hvu.edu.vn/hoi-thao/{base_slug}",
            "mo_ta": (
                f"Sự kiện học thuật số {i:02d} tập trung vào chủ đề {linh_vuc}, "
                "kết nối giảng viên, nhà nghiên cứu và học viên cao học trên toàn quốc."
            ),
            "cfp_image_data": "",
        }
        rows.append(row)

    return rows


def reseed_database(records: int = 30) -> int:
    database.init_db()

    rows = _build_rows(records)

    with sqlite3.connect(database.DB_PATH) as conn:
        conn.execute("DELETE FROM conferences")
        conn.executemany(
            """INSERT INTO conferences (
                ten_hoi_thao, ten_tieng_anh, don_vi_to_chuc, linh_vuc,
                cap_hoi_thao, hinh_thuc, dia_diem, ngon_ngu,
                deadline_tom_tat, deadline_bai_day_du, ngay_to_chuc,
                phi_tham_du, co_tinh_diem_hdgsnn, ten_tap_chi_ky_yeu,
                khung_diem, hoi_dong_nganh, chi_muc_quoc_te,
                email_lien_he, so_dien_thoai_zalo, link_zalo_nhom,
                link_facebook, website, mo_ta, cfp_image_data
            ) VALUES (
                :ten_hoi_thao, :ten_tieng_anh, :don_vi_to_chuc, :linh_vuc,
                :cap_hoi_thao, :hinh_thuc, :dia_diem, :ngon_ngu,
                :deadline_tom_tat, :deadline_bai_day_du, :ngay_to_chuc,
                :phi_tham_du, :co_tinh_diem_hdgsnn, :ten_tap_chi_ky_yeu,
                :khung_diem, :hoi_dong_nganh, :chi_muc_quoc_te,
                :email_lien_he, :so_dien_thoai_zalo, :link_zalo_nhom,
                :link_facebook, :website, :mo_ta, :cfp_image_data
            )""",
            rows,
        )
        conn.commit()
        count = conn.execute("SELECT COUNT(*) FROM conferences").fetchone()[0]

    return count


if __name__ == "__main__":
    inserted = reseed_database(30)
    print(f"Seed completed: {inserted} records in conferences table.")
