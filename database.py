"""
database.py — SQLite3 database layer for HV Conference Portal
Trường Đại học Hùng Vương TP.HCM
"""

import sqlite3
import json
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hv_conferences.db")

_SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS conferences (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    ten_hoi_thao          TEXT NOT NULL,
    ten_tieng_anh         TEXT DEFAULT '',
    don_vi_to_chuc        TEXT DEFAULT '',
    linh_vuc              TEXT DEFAULT '',
    cap_hoi_thao          TEXT DEFAULT '',
    hinh_thuc             TEXT DEFAULT '',
    dia_diem              TEXT DEFAULT '',
    ngon_ngu              TEXT DEFAULT '',
    deadline_tom_tat      TEXT DEFAULT '',
    deadline_bai_day_du   TEXT DEFAULT '',
    ngay_to_chuc          TEXT DEFAULT '',
    phi_tham_du           TEXT DEFAULT 'Miễn phí',
    co_tinh_diem_hdgsnn   INTEGER DEFAULT 0,
    ten_tap_chi_ky_yeu    TEXT DEFAULT '',
    khung_diem            TEXT DEFAULT '',
    hoi_dong_nganh        TEXT DEFAULT '',
    chi_muc_quoc_te       TEXT DEFAULT '[]',
    email_lien_he         TEXT DEFAULT '',
    so_dien_thoai_zalo    TEXT DEFAULT '',
    link_zalo_nhom        TEXT DEFAULT '',
    link_facebook         TEXT DEFAULT '',
    website               TEXT DEFAULT '',
    mo_ta                 TEXT DEFAULT '',
    cfp_image_data        TEXT DEFAULT '',
    created_at            TEXT DEFAULT (datetime('now','localtime'))
);
"""


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables and seed with mock data if the DB is empty."""
    with _get_conn() as conn:
        conn.executescript(_SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM conferences").fetchone()[0] == 0:
            _seed(conn)


def _row_to_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["co_tinh_diem_hdgsnn"] = bool(d["co_tinh_diem_hdgsnn"])
    try:
        d["chi_muc_quoc_te"] = json.loads(d.get("chi_muc_quoc_te") or "[]")
    except (json.JSONDecodeError, TypeError):
        d["chi_muc_quoc_te"] = []
    return d


def get_all_conferences() -> list:
    with _get_conn() as conn:
        rows = conn.execute("SELECT * FROM conferences ORDER BY id").fetchall()
    return [_row_to_dict(r) for r in rows]


def get_conference_by_id(conf_id: int) -> dict | None:
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM conferences WHERE id = ?", (conf_id,)
        ).fetchone()
    return _row_to_dict(row) if row else None


def update_cfp_image(conf_id: int, image_data_b64: str) -> None:
    """Store a base64-encoded CFP image string for a conference."""
    with _get_conn() as conn:
        conn.execute(
            "UPDATE conferences SET cfp_image_data = ? WHERE id = ?",
            (image_data_b64, conf_id),
        )


def add_conference(conf: dict) -> int:
    """Insert a new conference row and return its ID."""
    with _get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO conferences (
                ten_hoi_thao, ten_tieng_anh, don_vi_to_chuc,
                linh_vuc, cap_hoi_thao, hinh_thuc,
                dia_diem, ngon_ngu,
                deadline_tom_tat, deadline_bai_day_du, ngay_to_chuc,
                phi_tham_du, co_tinh_diem_hdgsnn,
                ten_tap_chi_ky_yeu, khung_diem, hoi_dong_nganh,
                chi_muc_quoc_te,
                email_lien_he, so_dien_thoai_zalo,
                link_zalo_nhom, link_facebook, website,
                mo_ta, cfp_image_data
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                conf.get("ten_hoi_thao", ""),
                conf.get("ten_tieng_anh", ""),
                conf.get("don_vi_to_chuc", ""),
                conf.get("linh_vuc", ""),
                conf.get("cap_hoi_thao", ""),
                conf.get("hinh_thuc", ""),
                conf.get("dia_diem", ""),
                conf.get("ngon_ngu", ""),
                conf.get("deadline_tom_tat", ""),
                conf.get("deadline_bai_day_du", ""),
                conf.get("ngay_to_chuc", ""),
                conf.get("phi_tham_du", "Miễn phí"),
                1 if conf.get("co_tinh_diem_hdgsnn") else 0,
                conf.get("ten_tap_chi_ky_yeu", ""),
                conf.get("khung_diem", ""),
                conf.get("hoi_dong_nganh", ""),
                json.dumps(conf.get("chi_muc_quoc_te", []), ensure_ascii=False),
                conf.get("email_lien_he", ""),
                conf.get("so_dien_thoai_zalo", ""),
                conf.get("link_zalo_nhom", ""),
                conf.get("link_facebook", ""),
                conf.get("website", ""),
                conf.get("mo_ta", ""),
                conf.get("cfp_image_data", ""),
            ),
        )
        return int(cur.lastrowid)


# ═══════════════════════════════════════════════════════════════
# Seed data
# ═══════════════════════════════════════════════════════════════

def _seed(conn: sqlite3.Connection) -> None:
    """Populate 12 mock Vietnamese conferences."""
    today = datetime.now()

    def ds(days: int) -> str:
        return (today + timedelta(days=days)).strftime("%d/%m/%Y")

    rows = [
        # 1 — HVUH · CNTT · Quốc tế · Tính điểm · URGENT
        dict(
            ten_hoi_thao="Hội thảo Quốc tế về Trí tuệ Nhân tạo và Học máy trong Giáo dục Đại học",
            ten_tieng_anh="International Conference on AI & Machine Learning in Higher Education (ICAIED 2026)",
            don_vi_to_chuc="Trường Đại học Hùng Vương TP.HCM",
            linh_vuc="Công nghệ thông tin",
            cap_hoi_thao="Quốc tế",
            hinh_thuc="Hybrid",
            dia_diem="736 Nguyễn Trãi, Q.5, TP. Hồ Chí Minh",
            ngon_ngu="Song ngữ",
            deadline_tom_tat=ds(8),
            deadline_bai_day_du=ds(12),
            ngay_to_chuc=ds(90),
            phi_tham_du="1.500.000đ",
            co_tinh_diem_hdgsnn=1,
            ten_tap_chi_ky_yeu="Journal of AI & Education — JAIED (Q2 Scopus)",
            khung_diem="0.75 – 1.0 điểm",
            hoi_dong_nganh="Hội đồng ngành Công nghệ thông tin",
            chi_muc_quoc_te=json.dumps(["Scopus", "Google Scholar"]),
            email_lien_he="icaied2026@hvu.edu.vn",
            so_dien_thoai_zalo="028.3838.9999",
            link_zalo_nhom="https://zalo.me/g/icaied2026hvu",
            link_facebook="https://facebook.com/icaied2026.hvu",
            website="https://icaied2026.hvu.edu.vn",
            mo_ta=(
                "Hội thảo quy tụ các nhà khoa học, giảng viên và nhà nghiên cứu hàng đầu "
                "trong lĩnh vực Trí tuệ Nhân tạo và Học máy ứng dụng trong giáo dục đại học, "
                "với các chủ đề như ChatGPT trong giảng dạy, phân tích dữ liệu học tập và hệ thống "
                "khuyến nghị khóa học. Bài báo được chọn đăng trên tạp chí JAIED chỉ mục Scopus Q2. "
                "Đây là cơ hội tuyệt vời để kết nối học thuật quốc tế và nâng cao chỉ số công bố khoa học."
            ),
            cfp_image_data="",
        ),
        # 2 — HVUH · Kinh tế · Quốc gia · Tính điểm · URGENT
        dict(
            ten_hoi_thao="Hội thảo Khoa học Kinh tế số và Chuyển đổi Doanh nghiệp Việt Nam 2026",
            ten_tieng_anh="Conference on Digital Economy & Business Transformation Vietnam 2026",
            don_vi_to_chuc="Trường Đại học Hùng Vương TP.HCM",
            linh_vuc="Kinh tế",
            cap_hoi_thao="Cấp quốc gia",
            hinh_thuc="Trực tiếp",
            dia_diem="736 Nguyễn Trãi, Phường 11, Quận 5, TP. Hồ Chí Minh",
            ngon_ngu="Tiếng Việt",
            deadline_tom_tat=ds(10),
            deadline_bai_day_du=ds(13),
            ngay_to_chuc=ds(75),
            phi_tham_du="Miễn phí",
            co_tinh_diem_hdgsnn=1,
            ten_tap_chi_ky_yeu="Tạp chí Kinh tế và Phát triển (VCI, ISSN 1859-0012)",
            khung_diem="0.5 – 0.75 điểm",
            hoi_dong_nganh="Hội đồng ngành Kinh tế",
            chi_muc_quoc_te=json.dumps(["Google Scholar", "VCI"]),
            email_lien_he="khoahoc@hvu.edu.vn",
            so_dien_thoai_zalo="0909.123.456",
            link_zalo_nhom="https://zalo.me/g/kinhte2026hvuh",
            link_facebook="https://facebook.com/khoahoc.hvuh",
            website="https://hvu.edu.vn/hoi-thao/kinh-te-so-2026",
            mo_ta=(
                "Hội thảo tập trung vào kinh tế số, chuyển đổi số trong doanh nghiệp Việt Nam "
                "và các mô hình kinh doanh sáng tạo trong thời đại Cách mạng Công nghiệp 4.0. "
                "Được tổ chức bởi Trường ĐH Hùng Vương TP.HCM với sự tham gia của hơn 300 nhà "
                "khoa học và doanh nhân từ khắp cả nước. Kỷ yếu được xuất bản với mã ISBN và chỉ mục VCI."
            ),
            cfp_image_data="",
        ),
        # 3 — HCMUT · CNTT · Quốc tế · Tính điểm
        dict(
            ten_hoi_thao="Hội nghị Quốc tế về Điện toán Đám mây và An toàn Thông tin ICCS 2026",
            ten_tieng_anh="International Conference on Cloud Computing & Information Security (ICCS 2026)",
            don_vi_to_chuc="Trường Đại học Bách Khoa TP.HCM (HCMUT)",
            linh_vuc="Công nghệ thông tin",
            cap_hoi_thao="Quốc tế",
            hinh_thuc="Hybrid",
            dia_diem="268 Lý Thường Kiệt, Quận 10, TP. Hồ Chí Minh",
            ngon_ngu="Tiếng Anh",
            deadline_tom_tat=ds(20),
            deadline_bai_day_du=ds(35),
            ngay_to_chuc=ds(120),
            phi_tham_du="2.000.000đ",
            co_tinh_diem_hdgsnn=1,
            ten_tap_chi_ky_yeu="IEEE Transactions on Cloud Computing (Q1 Scopus, ISI)",
            khung_diem="0.75 – 1.0 điểm",
            hoi_dong_nganh="Hội đồng ngành Công nghệ thông tin",
            chi_muc_quoc_te=json.dumps(["Scopus", "ISI (WoS)", "Google Scholar"]),
            email_lien_he="iccs2026@hcmut.edu.vn",
            so_dien_thoai_zalo="028.3865.4321",
            link_zalo_nhom="https://zalo.me/g/iccs2026hcmut",
            link_facebook="https://facebook.com/iccs2026.hcmut",
            website="https://iccs2026.hcmut.edu.vn",
            mo_ta=(
                "Hội nghị quốc tế uy tín về điện toán đám mây, bảo mật hệ thống mạng, "
                "blockchain và an ninh dữ liệu trong môi trường số. Bài báo được đăng trên "
                "IEEE Transactions, chỉ mục Scopus Q1 và ISI/WoS — tính điểm HĐGSNN tối đa. "
                "Sự kiện quy tụ hơn 500 nhà khoa học từ 30 quốc gia trong khu vực và quốc tế."
            ),
            cfp_image_data="",
        ),
        # 4 — UEH · Kinh tế · Quốc gia · Tính điểm
        dict(
            ten_hoi_thao="Hội thảo Khoa học Quản trị Tài chính và Đầu tư Bền vững Việt Nam 2026",
            ten_tieng_anh="Conference on Financial Management & Sustainable Investment Vietnam 2026",
            don_vi_to_chuc="Trường Đại học Kinh tế TP.HCM (UEH)",
            linh_vuc="Kinh tế",
            cap_hoi_thao="Cấp quốc gia",
            hinh_thuc="Trực tiếp",
            dia_diem="59C Nguyễn Đình Chiểu, Quận 3, TP. Hồ Chí Minh",
            ngon_ngu="Song ngữ",
            deadline_tom_tat=ds(25),
            deadline_bai_day_du=ds(40),
            ngay_to_chuc=ds(110),
            phi_tham_du="500.000đ",
            co_tinh_diem_hdgsnn=1,
            ten_tap_chi_ky_yeu="Tạp chí Nghiên cứu Kinh tế và Kinh doanh Châu Á (JABES, Scopus)",
            khung_diem="0.5 – 0.75 điểm",
            hoi_dong_nganh="Hội đồng ngành Kinh tế",
            chi_muc_quoc_te=json.dumps(["Scopus", "ABS", "Google Scholar"]),
            email_lien_he="hoi-thao-taichinh@ueh.edu.vn",
            so_dien_thoai_zalo="028.3829.8989",
            link_zalo_nhom="https://zalo.me/g/taichinhbenvung2026ueh",
            link_facebook="https://facebook.com/nghiencuu.ueh",
            website="https://ueh.edu.vn/hoi-thao/tai-chinh-ben-vung-2026",
            mo_ta=(
                "Hội thảo khoa học về quản trị tài chính doanh nghiệp, tài chính xanh, ESG "
                "và đầu tư bền vững trong bối cảnh phát triển kinh tế Việt Nam hậu COVID-19. "
                "UEH phối hợp với các đối tác quốc tế tổ chức với bình duyệt kép mù. "
                "Bài viết đạt yêu cầu được đăng trên JABES — tạp chí Scopus của UEH."
            ),
            cfp_image_data="",
        ),
        # 5 — VNU-HCM · Giáo dục · Quốc gia
        dict(
            ten_hoi_thao="Hội thảo Đổi mới Phương pháp Giảng dạy Đại học theo Định hướng Năng lực 2026",
            ten_tieng_anh="Conference on Competency-Based Teaching Innovation in Higher Education 2026",
            don_vi_to_chuc="Đại học Quốc gia TP.HCM (VNU-HCM)",
            linh_vuc="Giáo dục",
            cap_hoi_thao="Cấp quốc gia",
            hinh_thuc="Trực tuyến",
            dia_diem="Linh Trung, TP. Thủ Đức, TP.HCM (Zoom/Meet)",
            ngon_ngu="Tiếng Việt",
            deadline_tom_tat=ds(22),
            deadline_bai_day_du=ds(25),
            ngay_to_chuc=ds(95),
            phi_tham_du="Miễn phí",
            co_tinh_diem_hdgsnn=0,
            ten_tap_chi_ky_yeu="",
            khung_diem="",
            hoi_dong_nganh="",
            chi_muc_quoc_te=json.dumps(["Google Scholar"]),
            email_lien_he="giaoduc2026@vnu.edu.vn",
            so_dien_thoai_zalo="028.3724.4270",
            link_zalo_nhom="https://zalo.me/g/giaoduc2026vnu",
            link_facebook="https://facebook.com/vnuhcm.official",
            website="https://vnuhcm.edu.vn/hoi-thao/gd-nang-luc-2026",
            mo_ta=(
                "Hội thảo quốc gia về đổi mới phương pháp giảng dạy đại học theo tiếp cận năng lực, "
                "ứng dụng công nghệ số trong đào tạo và kiểm tra đánh giá theo chuẩn quốc tế. "
                "Tổ chức trực tuyến thuận tiện, quy mô toàn quốc với hơn 200 giảng viên từ 50 trường. "
                "Kỷ yếu được xuất bản kèm mã ISBN, phân phối tới thư viện đại học toàn quốc."
            ),
            cfp_image_data="",
        ),
        # 6 — UMP · Y học · Quốc tế
        dict(
            ten_hoi_thao="Hội nghị Quốc tế Y học Nhiệt đới và Sức khỏe Cộng đồng ASEAN 2026",
            ten_tieng_anh="ASEAN International Conference on Tropical Medicine & Public Health 2026",
            don_vi_to_chuc="Đại học Y Dược TP.HCM (UMP)",
            linh_vuc="Y học",
            cap_hoi_thao="Quốc tế",
            hinh_thuc="Trực tiếp",
            dia_diem="217 Hồng Bàng, Quận 5, TP. Hồ Chí Minh",
            ngon_ngu="Tiếng Anh",
            deadline_tom_tat=ds(45),
            deadline_bai_day_du=ds(65),
            ngay_to_chuc=ds(150),
            phi_tham_du="2.500.000đ",
            co_tinh_diem_hdgsnn=0,
            ten_tap_chi_ky_yeu="",
            khung_diem="",
            hoi_dong_nganh="",
            chi_muc_quoc_te=json.dumps(["PubMed", "Scopus", "ISI (WoS)"]),
            email_lien_he="ictmph2026@ump.edu.vn",
            so_dien_thoai_zalo="028.3855.7601",
            link_zalo_nhom="https://zalo.me/g/ictmph2026ump",
            link_facebook="https://facebook.com/ump.international",
            website="https://ump.edu.vn/ictmph2026",
            mo_ta=(
                "Hội nghị quốc tế uy tín về y học nhiệt đới, dịch tễ học, phòng chống dịch bệnh "
                "và sức khỏe cộng đồng khu vực ASEAN. Quy tụ hơn 800 bác sĩ, nhà nghiên cứu "
                "và chuyên gia y tế từ 15 quốc gia Đông Nam Á và thế giới. "
                "Bài báo chọn đăng trên tạp chí chỉ mục PubMed, Scopus và ISI/WoS."
            ),
            cfp_image_data="",
        ),
        # 7 — HCMUT · Kỹ thuật · Cấp trường
        dict(
            ten_hoi_thao="Hội thảo Khoa học Kỹ thuật Cơ khí, Robot và Tự động hóa Công nghiệp 2026",
            ten_tieng_anh="Workshop on Mechanical Engineering, Robotics & Industrial Automation 2026",
            don_vi_to_chuc="Trường Đại học Bách Khoa TP.HCM (HCMUT)",
            linh_vuc="Kỹ thuật",
            cap_hoi_thao="Cấp trường",
            hinh_thuc="Trực tiếp",
            dia_diem="268 Lý Thường Kiệt, Quận 10, TP. Hồ Chí Minh",
            ngon_ngu="Tiếng Việt",
            deadline_tom_tat=ds(28),
            deadline_bai_day_du=ds(28),
            ngay_to_chuc=ds(100),
            phi_tham_du="Miễn phí",
            co_tinh_diem_hdgsnn=0,
            ten_tap_chi_ky_yeu="",
            khung_diem="",
            hoi_dong_nganh="",
            chi_muc_quoc_te=json.dumps(["Google Scholar"]),
            email_lien_he="htkh.ck@hcmut.edu.vn",
            so_dien_thoai_zalo="028.3865.5555",
            link_zalo_nhom="https://zalo.me/g/cokhihcmut2026",
            link_facebook="https://facebook.com/khoa.cokhihcmut",
            website="https://hcmut.edu.vn/hoi-thao/co-khi-2026",
            mo_ta=(
                "Hội thảo cấp trường về cơ khí chế tạo, robot công nghiệp, tự động hóa "
                "và các hệ thống CNC thế hệ mới. Khuyến khích giảng viên và nghiên cứu sinh "
                "trình bày kết quả nghiên cứu bước đầu trong môi trường học thuật thân thiện. "
                "Kết nối trực tiếp với doanh nghiệp đối tác công nghiệp trong khu vực TP.HCM."
            ),
            cfp_image_data="",
        ),
        # 8 — USSH · Khoa học xã hội · Quốc gia
        dict(
            ten_hoi_thao="Hội thảo Khoa học Xã hội và Nhân văn Việt Nam trong Bối cảnh Toàn cầu hóa 2026",
            ten_tieng_anh="Conference on Vietnamese Social Sciences & Humanities in Globalization 2026",
            don_vi_to_chuc="Trường Đại học KHXH&NV TP.HCM (USSH)",
            linh_vuc="Khoa học xã hội",
            cap_hoi_thao="Cấp quốc gia",
            hinh_thuc="Hybrid",
            dia_diem="10-12 Đinh Tiên Hoàng, Quận 1, TP. Hồ Chí Minh",
            ngon_ngu="Tiếng Việt",
            deadline_tom_tat=ds(40),
            deadline_bai_day_du=ds(60),
            ngay_to_chuc=ds(130),
            phi_tham_du="200.000đ",
            co_tinh_diem_hdgsnn=0,
            ten_tap_chi_ky_yeu="",
            khung_diem="",
            hoi_dong_nganh="",
            chi_muc_quoc_te=json.dumps(["Google Scholar", "VCI"]),
            email_lien_he="htkh.xhnv@ussh.edu.vn",
            so_dien_thoai_zalo="028.3829.7475",
            link_zalo_nhom="https://zalo.me/g/xhnv2026ussh",
            link_facebook="https://facebook.com/ussh.hcmcity",
            website="https://ussh.vnu.edu.vn/hoi-thao-xhnv-2026",
            mo_ta=(
                "Hội thảo khoa học xã hội và nhân văn thường niên quy mô toàn quốc, tập trung "
                "vào các vấn đề xã hội, văn hóa, ngôn ngữ học và lịch sử Việt Nam đương đại. "
                "Chào đón bài viết về dân tộc học, triết học, chính sách xã hội và giới. "
                "Kỷ yếu phân phối tới hệ thống thư viện đại học toàn quốc."
            ),
            cfp_image_data="",
        ),
        # 9 — HCMUE · Giáo dục · Cấp trường
        dict(
            ten_hoi_thao="Hội thảo Ứng dụng Công nghệ Thông tin trong Dạy học Ngoại ngữ 2026",
            ten_tieng_anh="Workshop on ICT Integration in Foreign Language Teaching & Learning 2026",
            don_vi_to_chuc="Trường Đại học Sư phạm TP.HCM (HCMUE)",
            linh_vuc="Giáo dục",
            cap_hoi_thao="Cấp trường",
            hinh_thuc="Trực tuyến",
            dia_diem="280 An Dương Vương, Quận 5, TP.HCM (Google Meet)",
            ngon_ngu="Song ngữ",
            deadline_tom_tat=ds(28),
            deadline_bai_day_du=ds(45),
            ngay_to_chuc=ds(85),
            phi_tham_du="Miễn phí",
            co_tinh_diem_hdgsnn=0,
            ten_tap_chi_ky_yeu="",
            khung_diem="",
            hoi_dong_nganh="",
            chi_muc_quoc_te=json.dumps(["Google Scholar"]),
            email_lien_he="ict-ngoaingu@hcmue.edu.vn",
            so_dien_thoai_zalo="028.3835.5812",
            link_zalo_nhom="https://zalo.me/g/ictngoaingu2026hcmue",
            link_facebook="https://facebook.com/hcmue.official",
            website="https://hcmue.edu.vn/hoi-thao/ict-ngoaingu-2026",
            mo_ta=(
                "Hội thảo về tích hợp công nghệ trong giảng dạy ngoại ngữ: ứng dụng AI, "
                "chatbot hội thoại, gamification và các nền tảng học trực tuyến. "
                "Dành cho giảng viên tiếng Anh, Pháp, Nhật, Hàn và các ngoại ngữ khác. "
                "Tổ chức trực tuyến, thuận tiện cho giảng viên từ mọi tỉnh thành tham gia."
            ),
            cfp_image_data="",
        ),
        # 10 — UIT · Toán học · Quốc tế
        dict(
            ten_hoi_thao="Hội nghị Quốc tế Khoa học Dữ liệu, Học sâu và Ứng dụng Thông minh IDSAI 2026",
            ten_tieng_anh="International Conference on Data Science, Deep Learning & Intelligent Applications (IDSAI 2026)",
            don_vi_to_chuc="Trường Đại học Công nghệ Thông tin TP.HCM (UIT)",
            linh_vuc="Toán học",
            cap_hoi_thao="Quốc tế",
            hinh_thuc="Hybrid",
            dia_diem="Khu phố 6, Linh Trung, TP. Thủ Đức, TP.HCM",
            ngon_ngu="Tiếng Anh",
            deadline_tom_tat=ds(55),
            deadline_bai_day_du=ds(80),
            ngay_to_chuc=ds(180),
            phi_tham_du="3.000.000đ",
            co_tinh_diem_hdgsnn=0,
            ten_tap_chi_ky_yeu="",
            khung_diem="",
            hoi_dong_nganh="",
            chi_muc_quoc_te=json.dumps(["Scopus", "MathSciNet", "Google Scholar"]),
            email_lien_he="idsai2026@uit.edu.vn",
            so_dien_thoai_zalo="028.3725.2002",
            link_zalo_nhom="https://zalo.me/g/idsai2026uit",
            link_facebook="https://facebook.com/uit.edu.vn",
            website="https://idsai2026.uit.edu.vn",
            mo_ta=(
                "Hội nghị quốc tế về khoa học dữ liệu, học sâu (deep learning), xử lý ngôn ngữ "
                "tự nhiên và các ứng dụng thông minh trong y tế, tài chính và giao thông thông minh. "
                "Được tổ chức lần thứ 6, thu hút hơn 400 nhà khoa học từ 35 quốc gia. "
                "Bài báo xuất sắc đăng trên tạp chí Scopus và MathSciNet."
            ),
            cfp_image_data="",
        ),
        # 11 — UEH · Kinh tế · Quốc gia
        dict(
            ten_hoi_thao="Hội thảo Phát triển Du lịch Bền vững, Kinh tế Xanh và Quản trị Môi trường 2026",
            ten_tieng_anh="Conference on Sustainable Tourism, Green Economy & Environmental Governance 2026",
            don_vi_to_chuc="Trường Đại học Kinh tế TP.HCM (UEH)",
            linh_vuc="Kinh tế",
            cap_hoi_thao="Cấp quốc gia",
            hinh_thuc="Trực tiếp",
            dia_diem="59C Nguyễn Đình Chiểu, Quận 3, TP. Hồ Chí Minh",
            ngon_ngu="Song ngữ",
            deadline_tom_tat=ds(42),
            deadline_bai_day_du=ds(62),
            ngay_to_chuc=ds(140),
            phi_tham_du="300.000đ",
            co_tinh_diem_hdgsnn=0,
            ten_tap_chi_ky_yeu="",
            khung_diem="",
            hoi_dong_nganh="",
            chi_muc_quoc_te=json.dumps(["Google Scholar", "VCI"]),
            email_lien_he="dulichbenvung2026@ueh.edu.vn",
            so_dien_thoai_zalo="028.3829.8080",
            link_zalo_nhom="https://zalo.me/g/dulichbenvung2026ueh",
            link_facebook="https://facebook.com/ueh.sustainability",
            website="https://ueh.edu.vn/hoi-thao/du-lich-ben-vung-2026",
            mo_ta=(
                "Hội thảo quốc gia về phát triển du lịch bền vững, kinh tế tuần hoàn, "
                "quản trị tài nguyên môi trường và tín chỉ carbon trong bối cảnh COP29. "
                "Phù hợp cho giảng viên chuyên ngành du lịch, môi trường, kinh tế tài nguyên. "
                "Tổ chức tại TP.HCM với nhiều workshop thực hành và tham quan thực địa."
            ),
            cfp_image_data="",
        ),
        # 12 — UIT · CNTT · Cấp trường
        dict(
            ten_hoi_thao="Hội thảo Kỹ thuật Phần mềm, Hệ thống Nhúng và Internet vạn vật 2026",
            ten_tieng_anh="Workshop on Software Engineering, Embedded Systems & IoT 2026",
            don_vi_to_chuc="Trường Đại học Công nghệ Thông tin TP.HCM (UIT)",
            linh_vuc="Công nghệ thông tin",
            cap_hoi_thao="Cấp trường",
            hinh_thuc="Trực tiếp",
            dia_diem="Khu phố 6, Linh Trung, TP. Thủ Đức, TP.HCM",
            ngon_ngu="Tiếng Việt",
            deadline_tom_tat=ds(32),
            deadline_bai_day_du=ds(52),
            ngay_to_chuc=ds(105),
            phi_tham_du="Miễn phí",
            co_tinh_diem_hdgsnn=0,
            ten_tap_chi_ky_yeu="",
            khung_diem="",
            hoi_dong_nganh="",
            chi_muc_quoc_te=json.dumps(["Google Scholar"]),
            email_lien_he="htkh.cnpm@uit.edu.vn",
            so_dien_thoai_zalo="028.3725.1111",
            link_zalo_nhom="https://zalo.me/g/cnpmiot2026uit",
            link_facebook="https://facebook.com/khoa.cnpm.uit",
            website="https://uit.edu.vn/hoi-thao/cnpm-iot-2026",
            mo_ta=(
                "Hội thảo nội bộ chất lượng cao về kỹ thuật phần mềm, kiểm thử hệ thống, "
                "hệ thống nhúng thời gian thực và ứng dụng IoT trong ngành công nghiệp. "
                "Diễn đàn học thuật thân thiện, đặc biệt phù hợp cho giảng viên và NCS "
                "muốn trình bày kết quả nghiên cứu bước đầu và nhận phản biện từ đồng nghiệp."
            ),
            cfp_image_data="",
        ),
    ]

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
