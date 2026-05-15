"""
logic.py — Filtering, rendering, and event handler functions
"""

import gradio as gr
import html
import base64
import mimetypes
import os
from datetime import datetime, timedelta
from database import get_all_conferences, get_conference_by_id, add_conference


_CONF_BY_ID_CACHE: dict[int, dict] = {}
_DETAIL_HTML_CACHE: dict[int, str] = {}
_POPUP_HTML_CACHE: dict[int, str] = {}


def _warm_conference_caches() -> None:
    """Load and pre-render conference views once to keep UI interactions snappy."""
    if _CONF_BY_ID_CACHE:
        return

    data = get_all_conferences()
    _CONF_BY_ID_CACHE.update({int(c["id"]): c for c in data})

    for conf in data:
        conf_id = int(conf["id"])
        _DETAIL_HTML_CACHE[conf_id] = render_detail_html(conf)
        _POPUP_HTML_CACHE[conf_id] = render_popup_html(conf)


def preload_detail_cache() -> None:
    """Public hook for app startup to pre-render detail content."""
    _warm_conference_caches()


def _get_conf_cached(conf_id: int) -> dict | None:
    _warm_conference_caches()
    conf = _CONF_BY_ID_CACHE.get(conf_id)
    if conf:
        return conf

    # Fallback for newly inserted rows while app is running.
    conf = get_conference_by_id(conf_id)
    if conf:
        _CONF_BY_ID_CACHE[conf_id] = conf
        _DETAIL_HTML_CACHE[conf_id] = render_detail_html(conf)
        _POPUP_HTML_CACHE[conf_id] = render_popup_html(conf)
    return conf


# ═══════════════════════════════════════════════════════════════
# Date helpers
# ═══════════════════════════════════════════════════════════════

def days_until(date_str: str) -> int:
    """Parse dd/mm/yyyy → days until that date (negative = past)."""
    try:
        d = datetime.strptime(date_str, "%d/%m/%Y")
        return (d - datetime.now()).days
    except Exception:
        return 9999


def parse_month(date_str: str) -> int:
    try:
        return datetime.strptime(date_str, "%d/%m/%Y").month
    except Exception:
        return 0


# ═══════════════════════════════════════════════════════════════
# Badge / color helpers
# ═══════════════════════════════════════════════════════════════

def _cap_color(cap: str) -> str:
    return {"Quốc tế": "#5B3FF0", "Cấp quốc gia": "#0A7CFF",
            "Cấp trường": "#2E7D32"}.get(cap, "#555")


def _hinh_thuc_color(ht: str) -> str:
    return {"Trực tiếp": "#B8860B", "Trực tuyến": "#006064",
            "Hybrid": "#7B3F00"}.get(ht, "#555")


def _linh_vuc_color(lv: str) -> str:
    return {
        "Công nghệ thông tin": "#1565C0", "Kinh tế": "#4A148C",
        "Giáo dục": "#1B5E20", "Y học": "#B71C1C",
        "Kỹ thuật": "#E65100", "Khoa học xã hội": "#880E4F",
        "Toán học": "#006064",
    }.get(lv, "#37474F")


def _chi_muc_color(cm: str) -> str:
    return {
        "Scopus": "#FF6F00", "ISI (WoS)": "#6A1B9A",
        "PubMed": "#0277BD", "MathSciNet": "#00695C",
        "ABS": "#558B2F", "VCI": "#AD1457",
        "zbMATH": "#4E342E", "Google Scholar": "#1565C0",
    }.get(cm, "#455A64")


def _badge(text: str, bg: str, fg: str = "#FFFFFF") -> str:
    return (
        f'<span style="display:inline-flex;align-items:center;gap:4px;'
        f'background:{bg};color:{fg};padding:3px 10px;border-radius:20px;'
        f'font-size:0.71rem;font-weight:700;white-space:nowrap;'
        f'letter-spacing:0.1px;">{text}</span>'
    )


def _dl_class(days: int) -> str:
    if days < 7:  return "dl-urgent"
    if days < 30: return "dl-warning"
    return "dl-ok"


def _dl_label(days: int) -> str:
    if days < 0:   return f"(đã hết hạn {abs(days)} ngày trước)"
    if days == 0:  return "(hôm nay là hạn!)"
    return f"({days} ngày nữa)"


# ═══════════════════════════════════════════════════════════════
# Card grid renderer  (list page)
# ═══════════════════════════════════════════════════════════════

def render_cards(data: list) -> str:
    if not data:
        return (
            '<div class="empty-state">'
            '<div style="font-size:3.5rem;margin-bottom:16px;">😔</div>'
            '<div style="font-size:1.2rem;font-weight:800;color:#FFD700;">'
            'Không tìm thấy hội thảo phù hợp</div>'
            '<div style="font-size:0.88rem;color:#3A4870;margin-top:8px;">'
            'Thử thay đổi bộ lọc để xem thêm kết quả nhé!</div>'
            '</div>'
        )

    cards = []
    for idx, c in enumerate(data):
        days_full = days_until(c["deadline_bai_day_du"])
        days_tom  = days_until(c["deadline_tom_tat"])
        is_urgent = 0 <= days_full <= 14

        badges = _badge(c["cap_hoi_thao"], _cap_color(c["cap_hoi_thao"]))
        badges += " " + _badge(c["hinh_thuc"], _hinh_thuc_color(c["hinh_thuc"]))
        if c["co_tinh_diem_hdgsnn"]:
            badges += (
                ' <span class="contact-btn badge-diem"'
                ' style="font-size:0.71rem;">✓ Tính điểm HĐGSNN</span>'
            )
        if is_urgent:
            badges += (
                ' <span class="contact-btn badge-urgent"'
                ' style="font-size:0.71rem;">🔴 Deadline gấp!</span>'
            )

        scoring_html = ""
        if c["co_tinh_diem_hdgsnn"]:
            cm_badges = " ".join(_badge(cm, _chi_muc_color(cm)) for cm in c["chi_muc_quoc_te"])
            scoring_html = (
                '<div class="scoring-box">'
                '<div class="di-section-title">🏆 Thông tin tính điểm HĐGSNN</div>'
                f'<div class="sc-row">📊 <b>Tạp chí:</b> {c["ten_tap_chi_ky_yeu"]}</div>'
                f'<div class="sc-row">⭐ <b>Khung điểm:</b> {c["khung_diem"]}</div>'
                f'<div class="sc-row">🏛️ <b>Hội đồng:</b> {c["hoi_dong_nganh"]}</div>'
                f'<div class="sc-row">{cm_badges}</div>'
                '</div>'
            )
        elif c["chi_muc_quoc_te"]:
            cm_badges = " ".join(_badge(cm, _chi_muc_color(cm)) for cm in c["chi_muc_quoc_te"])
            scoring_html = f'<div style="display:flex;gap:6px;flex-wrap:wrap;">{cm_badges}</div>'

        phi_cls  = "phi-free" if c["phi_tham_du"] == "Miễn phí" else "phi-paid"
        phi_icon = "🎁" if c["phi_tham_du"] == "Miễn phí" else "💰"
        contact = (
            f'<a href="mailto:{c["email_lien_he"]}" class="contact-btn" style="background:#1A237E;">📧 Email</a>'
            f'<a href="tel:{c["so_dien_thoai_zalo"]}" class="contact-btn" style="background:#0068FF;">📱 Zalo</a>'
            f'<a href="{c["link_zalo_nhom"]}" target="_blank" class="contact-btn" style="background:#005AD9;">👥 Nhóm</a>'
            f'<a href="{c["link_facebook"]}" target="_blank" class="contact-btn" style="background:#1877F2;">📘 Facebook</a>'
            f'<a href="{c["website"]}" target="_blank" class="contact-btn" style="background:#2E7D32;">🌐 Website</a>'
            f'<span class="{phi_cls}">{phi_icon} {c["phi_tham_du"]}</span>'
        )

        lv_color = _linh_vuc_color(c["linh_vuc"])
        conf_id  = c["id"]
        dl_class_full = _dl_class(days_full)
        dl_class_tom  = _dl_class(days_tom)
        dl_label_full = _dl_label(days_full)
        dl_label_tom  = _dl_label(days_tom)
        def _attr(v: str) -> str:
            return html.escape(str(v or ""), quote=True)

        card = (
            f'<div class="conf-card" style="--i:{idx};">'
            f'<div class="badge-row">{badges}</div>'
            f'<div><h3 class="card-title">{c["ten_hoi_thao"]}</h3>'
            f'<p class="card-en">{c["ten_tieng_anh"]}</p></div>'
            f'<p class="card-uni">🏛️ {c["don_vi_to_chuc"]}</p>'
            f'<div><span class="lv-pill" style="background:{lv_color}22;color:{lv_color};border:1px solid {lv_color}44;">{c["linh_vuc"]}</span></div>'
            f'<p class="card-desc">{c["mo_ta"]}</p>'
            f'<div class="deadline-box">'
            f'<div class="dl-row">📅 Hạn tóm tắt: <b>{c["deadline_tom_tat"]}</b> <span class="{dl_class_tom}" style="font-size:0.73rem;">{dl_label_tom}</span></div>'
            f'<div class="dl-row">📄 Hạn bài đầy đủ: <b>{c["deadline_bai_day_du"]}</b> <span class="{dl_class_full}" style="font-size:0.73rem;">{dl_label_full}</span></div>'
            f'<div class="dl-row">🗓️ Ngày tổ chức: <b>{c["ngay_to_chuc"]}</b></div>'
            f'</div>{scoring_html}'
            f'<div class="contact-row">{contact}</div>'
            f'<div class="card-footer-row"><span>🗣️ {c["ngon_ngu"]}</span><span>📍 {c["dia_diem"]}</span></div>'
            f'<button class="btn-view-detail" '
            f'data-id="{conf_id}" '
            f'data-title="{_attr(c["ten_hoi_thao"])}" '
            f'data-en="{_attr(c["ten_tieng_anh"])}" '
            f'data-org="{_attr(c["don_vi_to_chuc"])}" '
            f'data-linhvuc="{_attr(c["linh_vuc"])}" '
            f'data-cap="{_attr(c["cap_hoi_thao"])}" '
            f'data-hinhthuc="{_attr(c["hinh_thuc"])}" '
            f'data-tomtat="{_attr(c["deadline_tom_tat"])}" '
            f'data-full="{_attr(c["deadline_bai_day_du"])}" '
            f'data-ngay="{_attr(c["ngay_to_chuc"])}" '
            f'data-ngonngu="{_attr(c["ngon_ngu"])}" '
            f'data-diadiem="{_attr(c["dia_diem"])}" '
            f'data-phi="{_attr(c["phi_tham_du"])}" '
            f'data-mota="{_attr(c["mo_ta"])}" '
            f'onclick="hvOpenPopupFromButton(this)">🔍 Xem nhanh & chi tiết →</button>'
            f'</div>'
        )
        cards.append(card)

    return f'<div class="conf-grid">{"".join(cards)}</div>'


# ═══════════════════════════════════════════════════════════════
# Detail page renderer
# ═══════════════════════════════════════════════════════════════

def _detail_hero_body(conf: dict, lv_color: str) -> str:
    badges = _badge(conf["cap_hoi_thao"], _cap_color(conf["cap_hoi_thao"]))
    badges += " " + _badge(conf["hinh_thuc"], _hinh_thuc_color(conf["hinh_thuc"]))
    if conf["co_tinh_diem_hdgsnn"]:
        badges += (
            ' <span class="contact-btn badge-diem" style="font-size:0.72rem;padding:4px 12px;">'
            '✓ Tính điểm HĐGSNN</span>'
        )
    if 0 <= days_until(conf["deadline_bai_day_du"]) <= 14:
        badges += (
            ' <span class="contact-btn badge-urgent" style="font-size:0.72rem;padding:4px 12px;">'
            '🔴 Deadline gấp!</span>'
        )
    return (
        f'<div class="dp-hero-badges">{badges}</div>'
        f'<h1 class="dp-hero-title">{conf["ten_hoi_thao"]}</h1>'
        f'<p class="dp-hero-en">{conf["ten_tieng_anh"]}</p>'
        f'<p class="dp-hero-org">🏛️ {conf["don_vi_to_chuc"]}</p>'
        f'<div style="margin-top:14px;">'
        f'<span class="lv-pill" style="background:{lv_color}33;color:{lv_color};border:1px solid {lv_color}55;font-size:0.8rem;padding:5px 16px;">{conf["linh_vuc"]}</span>'
        f'</div>'
    )


def render_detail_html(conf: dict) -> str:
    if not conf:
        return '<div style="text-align:center;padding:80px;color:#3A4870;">Không tìm thấy hội thảo.</div>'

    days_full = days_until(conf["deadline_bai_day_du"])
    days_tom  = days_until(conf["deadline_tom_tat"])
    days_conf = days_until(conf["ngay_to_chuc"])
    lv_color  = _linh_vuc_color(conf["linh_vuc"])

    if conf.get("cfp_image_data"):
        cfp_src = conf["cfp_image_data"]
        if not str(cfp_src).startswith("data:image"):
            cfp_src = f"data:image/jpeg;base64,{cfp_src}"
        hero = (
            '<div class="dp-hero dp-hero-has-img">'
            f'<img class="dp-hero-cfp-img" src="{cfp_src}" alt="Call For Papers poster"/>'
            '<div class="dp-hero-overlay"></div>'
            f'<div class="dp-hero-inner" style="--lv:{lv_color};">{_detail_hero_body(conf, lv_color)}</div>'
            '</div>'
        )
    else:
        hero = (
            f'<div class="dp-hero" style="--lv:{lv_color};">'
            '<div class="dp-hero-grid"></div>'
            '<div class="dp-orb dp-orb-1"></div>'
            '<div class="dp-orb dp-orb-2"></div>'
            '<div class="dp-orb dp-orb-3"></div>'
            '<div class="dp-cfp-watermark">CALL FOR PAPERS</div>'
            f'<div class="dp-hero-inner">{_detail_hero_body(conf, lv_color)}</div>'
            '</div>'
        )

    # scoring section
    scoring_section = ""
    if conf["co_tinh_diem_hdgsnn"]:
        cm_b = " ".join(_badge(cm, _chi_muc_color(cm)) for cm in conf["chi_muc_quoc_te"])
        scoring_section = (
            '<div class="dp-scoring-section">'
            '<div class="dp-scoring-glow"></div>'
            '<div class="dp-scoring-header">'
            '<span class="dp-scoring-crown">🏆</span>'
            '<h3 class="dp-section-title dp-scoring-title">Thông tin tính điểm HĐGSNN</h3>'
            '</div><div class="dp-scoring-grid">'
            f'<div class="dp-scoring-item"><div class="dp-scoring-label">📊 Tạp chí / Kỷ yếu</div><div class="dp-scoring-value">{conf["ten_tap_chi_ky_yeu"]}</div></div>'
            f'<div class="dp-scoring-item"><div class="dp-scoring-label">⭐ Khung điểm</div><div class="dp-scoring-value dp-scoring-pts">{conf["khung_diem"]}</div></div>'
            f'<div class="dp-scoring-item"><div class="dp-scoring-label">🏛️ Hội đồng ngành</div><div class="dp-scoring-value">{conf["hoi_dong_nganh"]}</div></div>'
            f'<div class="dp-scoring-item"><div class="dp-scoring-label">🔗 Chỉ mục quốc tế</div><div class="dp-scoring-value">{cm_b}</div></div>'
            '</div></div>'
        )
    elif conf["chi_muc_quoc_te"]:
        cm_b = " ".join(_badge(cm, _chi_muc_color(cm)) for cm in conf["chi_muc_quoc_te"])
        scoring_section = (
            f'<div class="dp-index-row"><span style="color:#7080A8;font-size:0.82rem;font-weight:600;">🔗 Chỉ mục quốc tế:</span> {cm_b}</div>'
        )

    def _dl_item(icon, label, date_str, days_n):
        cls = _dl_class(days_n)
        lbl = _dl_label(days_n)
        dimmed = ' dp-dl-past' if days_n < 0 else ''
        return (
            f'<div class="dp-dl-item{dimmed}">'
            f'<div class="dp-dl-dot dp-dl-dot-{cls}"></div>'
            f'<div class="dp-dl-body"><div class="dp-dl-icon-label">{icon} {label}</div>'
            f'<div class="dp-dl-date-row"><span class="dp-dl-date">{date_str}</span><span class="dp-dl-tag {cls}">{lbl}</span></div>'
            f'</div></div>'
        )

    deadlines = (
        _dl_item("📅", "Hạn nộp tóm tắt",  conf["deadline_tom_tat"],    days_tom)  +
        _dl_item("📄", "Hạn bài đầy đủ",   conf["deadline_bai_day_du"], days_full) +
        _dl_item("🗓️", "Ngày tổ chức",      conf["ngay_to_chuc"],        days_conf)
    )

    phi_color = "#00C48C" if conf["phi_tham_du"] == "Miễn phí" else "#FFA040"
    phi_icon  = "🎁" if conf["phi_tham_du"] == "Miễn phí" else "💰"
    quick_info = (
        '<div class="dp-qi-grid">'
        f'<div class="dp-qi-item"><span class="dp-qi-icon">💰</span><div><div class="dp-qi-label">Phí tham dự</div><div class="dp-qi-val" style="color:{phi_color};font-weight:800;">{phi_icon} {conf["phi_tham_du"]}</div></div></div>'
        f'<div class="dp-qi-item"><span class="dp-qi-icon">🎭</span><div><div class="dp-qi-label">Hình thức</div><div class="dp-qi-val">{conf["hinh_thuc"]}</div></div></div>'
        f'<div class="dp-qi-item"><span class="dp-qi-icon">🗣️</span><div><div class="dp-qi-label">Ngôn ngữ</div><div class="dp-qi-val">{conf["ngon_ngu"]}</div></div></div>'
        f'<div class="dp-qi-item"><span class="dp-qi-icon">📍</span><div><div class="dp-qi-label">Địa điểm</div><div class="dp-qi-val">{conf["dia_diem"]}</div></div></div>'
        '</div>'
    )

    day_badges = (
        f'<span class="dp-meta-pill">📄 Bài đầy đủ: {abs(days_full)} ngày {"còn lại" if days_full >= 0 else "đã qua"}</span>'
        f'<span class="dp-meta-pill">📅 Tóm tắt: {abs(days_tom)} ngày {"còn lại" if days_tom >= 0 else "đã qua"}</span>'
        f'<span class="dp-meta-pill">🗓️ Diễn ra sau: {abs(days_conf)} ngày {"nữa" if days_conf >= 0 else "(đã diễn ra)"}</span>'
    )

    facts = [
        ("🏷️ Mã hội nghị", f"HVCONF-{conf['id']:04d}"),
        ("🏛️ Cấp hội thảo", conf["cap_hoi_thao"]),
        ("📚 Lĩnh vực", conf["linh_vuc"]),
        ("🎭 Hình thức", conf["hinh_thuc"]),
        ("🗣️ Ngôn ngữ", conf["ngon_ngu"]),
        ("📍 Địa điểm", conf["dia_diem"]),
        ("📅 Hạn tóm tắt", conf["deadline_tom_tat"]),
        ("📄 Hạn bài đầy đủ", conf["deadline_bai_day_du"]),
        ("🗓️ Ngày tổ chức", conf["ngay_to_chuc"]),
        ("💰 Phí tham dự", f"{phi_icon} {conf['phi_tham_du']}"),
        ("📧 Email", conf["email_lien_he"]),
        ("📱 Zalo/SĐT", conf["so_dien_thoai_zalo"]),
    ]
    facts_html = "".join(
        f'<div class="dp-fact-item"><div class="dp-fact-label">{label}</div><div class="dp-fact-value">{value}</div></div>'
        for label, value in facts
    )

    index_badges = "".join(_badge(cm, _chi_muc_color(cm)) + " " for cm in conf["chi_muc_quoc_te"])
    publication_html = (
        '<div class="dp-pub-grid">'
        f'<div class="dp-pub-item"><div class="dp-pub-label">📊 Tạp chí / Kỷ yếu</div><div class="dp-pub-value">{conf["ten_tap_chi_ky_yeu"] or "Chưa công bố"}</div></div>'
        f'<div class="dp-pub-item"><div class="dp-pub-label">⭐ Khung điểm HĐGSNN</div><div class="dp-pub-value">{conf["khung_diem"] or "Không áp dụng"}</div></div>'
        f'<div class="dp-pub-item"><div class="dp-pub-label">🏛️ Hội đồng ngành</div><div class="dp-pub-value">{conf["hoi_dong_nganh"] or "Không áp dụng"}</div></div>'
        f'<div class="dp-pub-item"><div class="dp-pub-label">🔗 Chỉ mục quốc tế</div><div class="dp-pub-value">{index_badges.strip() or "Không có"}</div></div>'
        '</div>'
    )

    contacts = [
        ("📧", "Email Ban TC",      f'mailto:{conf["email_lien_he"]}',    "#1A237E", conf["email_lien_he"]),
        ("📱", "Zalo / Điện thoại", f'tel:{conf["so_dien_thoai_zalo"]}',   "#0068FF", conf["so_dien_thoai_zalo"]),
        ("👥", "Nhóm Zalo",         conf["link_zalo_nhom"],                 "#005AD9", "Tham gia nhóm →"),
        ("📘", "Facebook",          conf["link_facebook"],                   "#1877F2", "Trang Fanpage →"),
        ("🌐", "Website hội thảo",  conf["website"],                         "#1B5E20", "Truy cập →"),
    ]
    contact_cards = "".join(
        f'<a href="{url}" target="_blank" class="dp-contact-card" style="--accent:{color};">'
        f'<div class="dp-cc-icon">{icon}</div>'
        f'<div class="dp-cc-body"><div class="dp-cc-name">{name}</div><div class="dp-cc-detail">{detail}</div></div>'
        f'<div class="dp-cc-arrow">→</div></a>'
        for icon, name, url, color, detail in contacts
    )

    steps = [
        ("1", "Chuẩn bị tóm tắt",
         f'Soạn abstract (1 trang A4) theo template của Ban TC. Hạn nộp: <b>{conf["deadline_tom_tat"]}</b>'),
        ("2", "Nhận phản hồi",
         "Ban TC phản hồi chấp thuận hoặc yêu cầu chỉnh sửa trong vòng <b>7–10 ngày làm việc</b>."),
        ("3", "Gửi bài đầy đủ",
         f'Bài viết 5–10 trang (theo template), gửi về <b>{conf["email_lien_he"]}</b> trước <b>{conf["deadline_bai_day_du"]}</b>.'),
        ("4", "Bình duyệt & thông báo",
         "Quy trình bình duyệt kép mù. Kết quả chấp nhận/từ chối được thông báo ít nhất <b>14 ngày</b> trước hội thảo."),
    ]
    steps_html = "".join(
        f'<div class="dp-step"><div class="dp-step-num">{n}</div>'
        f'<div class="dp-step-body"><div class="dp-step-title">{t}</div><div class="dp-step-desc">{d}</div></div></div>'
        for n, t, d in steps
    )

    return (
        '<div class="detail-page">'
        + hero
        + '<div class="dp-content-grid">'
        + '<div class="dp-main-col">'
        + '<div class="dp-section-card"><h3 class="dp-section-title">📝 Giới thiệu hội thảo</h3>'
        + f'<p class="dp-desc-text">{conf["mo_ta"]}</p>'
        + f'<div class="dp-meta-pills">{day_badges}</div></div>'
        + '<div class="dp-section-card"><h3 class="dp-section-title">🧾 Thông tin chi tiết đầy đủ</h3>'
        + f'<div class="dp-facts-grid">{facts_html}</div></div>'
        + '<div class="dp-section-card"><h3 class="dp-section-title">📚 Công bố và chỉ mục</h3>'
        + f'{publication_html}</div>'
        + scoring_section
        + '<div class="dp-section-card"><h3 class="dp-section-title">📌 Quy trình nộp bài</h3>'
        + f'<div class="dp-steps">{steps_html}</div></div>'
        + '</div>'
        + '<div class="dp-side-col">'
        + '<div class="dp-section-card dp-card-deadlines"><h3 class="dp-section-title">⏱️ Mốc thời gian quan trọng</h3>'
        + f'<div class="dp-dl-timeline">{deadlines}</div></div>'
        + '<div class="dp-section-card"><h3 class="dp-section-title">ℹ️ Thông tin chung</h3>'
        + f'{quick_info}</div>'
        + '<div class="dp-section-card"><h3 class="dp-section-title">📞 Liên hệ Ban Tổ chức</h3>'
        + f'<div class="dp-contacts">{contact_cards}</div></div>'
        + '</div></div>'
        + '<div class="dp-float-back" onclick="hvGoBack()">← Quay lại danh sách</div>'
        + '</div>'
    )


# ═══════════════════════════════════════════════════════════════
# Filter logic
# ═══════════════════════════════════════════════════════════════

def filter_conferences(data, linh_vuc, cap, hinh_thuc, chi_tinh_diem, deadline_soon, month="Tất cả", keyword=""):
    selected_month = 0
    if month and month != "Tất cả":
        try:
            selected_month = int(month.replace("Tháng ", "").strip())
        except ValueError:
            selected_month = 0

    keyword_lower = (keyword or "").strip().lower()

    result = []
    for c in data:
        if linh_vuc  != "Tất cả" and c["linh_vuc"]    != linh_vuc:  continue
        if cap       != "Tất cả" and c["cap_hoi_thao"] != cap:       continue
        if hinh_thuc != "Tất cả" and c["hinh_thuc"]   != hinh_thuc: continue
        if chi_tinh_diem and not c["co_tinh_diem_hdgsnn"]:           continue
        if deadline_soon:
            d = days_until(c["deadline_bai_day_du"])
            if not (0 <= d <= 30): continue
        if selected_month and parse_month(c["ngay_to_chuc"]) != selected_month:
            continue
        if keyword_lower and not (keyword_lower in (c["ten_hoi_thao"] or "").lower() or keyword_lower in (c["ten_tieng_anh"] or "").lower()):
            continue
        result.append(c)
    return result


# ═══════════════════════════════════════════════════════════════
# Stats helpers
# ═══════════════════════════════════════════════════════════════

def get_stats(data: list) -> tuple:
    total   = len(data)
    co_diem = sum(1 for c in data if c["co_tinh_diem_hdgsnn"])
    urgent  = sum(1 for c in data if 0 <= days_until(c["deadline_bai_day_du"]) <= 14)
    unis    = len(set(c["don_vi_to_chuc"] for c in data))
    return total, co_diem, urgent, unis


def build_count_html(data: list) -> str:
    total, co_diem, urgent, _ = get_stats(data)
    diem_part   = f'&nbsp;·&nbsp;<b style="color:#00C48C">{co_diem} tính điểm HĐGSNN</b>' if co_diem else ""
    urgent_part = f'&nbsp;·&nbsp;<b style="color:#FF4444">{urgent} deadline gấp</b>' if urgent else ""
    return (
        f'<p style="color:#3A4870;font-size:0.85rem;margin:0 0 4px;">'
        f'Hiển thị <b style="color:#FFD700">{total}</b> hội thảo{diem_part}{urgent_part}</p>'
    )


def _normalize_page_size(page_size) -> int:
    try:
        size = int(page_size)
    except (TypeError, ValueError):
        size = 10
    return size if size in (10, 20, 50) else 10


def _paginate(data: list, page, page_size) -> tuple[list, int, int, int]:
    size = _normalize_page_size(page_size)
    total = len(data)
    total_pages = max(1, (total + size - 1) // size)
    try:
        page_num = int(page)
    except (TypeError, ValueError):
        page_num = 1
    page_num = max(1, min(page_num, total_pages))

    start = (page_num - 1) * size
    end = start + size
    return data[start:end], page_num, total_pages, total


def build_pagination_html(page: int, total_pages: int, total: int, page_size: int) -> str:
    if total <= 0:
        return (
            '<p style="color:#3A4870;font-size:0.82rem;margin:0;">'
            'Trang <b style="color:#FFD700">1/1</b> · 0 kết quả'
            '</p>'
        )

    start_idx = (page - 1) * page_size + 1
    end_idx = min(page * page_size, total)
    return (
        f'<p style="color:#3A4870;font-size:0.82rem;margin:0;">'
        f'Trang <b style="color:#FFD700">{page}/{total_pages}</b>'
        f' · Hiển thị <b style="color:#FFD700">{start_idx}-{end_idx}</b>/{total}'
        f' · {page_size} card/trang</p>'
    )


def _build_list_view(filtered: list, page, page_size):
    size = _normalize_page_size(page_size)
    page_data, page_num, total_pages, total = _paginate(filtered, page, size)

    cards_html = render_cards(page_data)
    count_html = build_count_html(filtered)
    page_html = build_pagination_html(page_num, total_pages, total, size)

    prev_btn = gr.update(interactive=page_num > 1)
    next_btn = gr.update(interactive=page_num < total_pages)
    return cards_html, count_html, page_html, page_num, prev_btn, next_btn


# ═══════════════════════════════════════════════════════════════
# Gradio event handlers
# ═══════════════════════════════════════════════════════════════

def do_filter(linh_vuc, cap, hinh_thuc, chi_tinh_diem, deadline_soon, month, keyword, page_size, current_page):
    data = get_all_conferences()
    filtered = filter_conferences(data, linh_vuc, cap, hinh_thuc, chi_tinh_diem, deadline_soon, month, keyword)
    return _build_list_view(filtered, current_page, page_size)


def do_filter_first_page(linh_vuc, cap, hinh_thuc, chi_tinh_diem, deadline_soon, month, keyword, page_size):
    return do_filter(linh_vuc, cap, hinh_thuc, chi_tinh_diem, deadline_soon, month, keyword, page_size, 1)


def do_prev_page(linh_vuc, cap, hinh_thuc, chi_tinh_diem, deadline_soon, month, keyword, page_size, current_page):
    return do_filter(
        linh_vuc, cap, hinh_thuc, chi_tinh_diem, deadline_soon, month, keyword,
        page_size, (int(current_page) if current_page else 1) - 1,
    )


def do_next_page(linh_vuc, cap, hinh_thuc, chi_tinh_diem, deadline_soon, month, keyword, page_size, current_page):
    return do_filter(
        linh_vuc, cap, hinh_thuc, chi_tinh_diem, deadline_soon, month, keyword,
        page_size, (int(current_page) if current_page else 1) + 1,
    )


def do_reset():
    data = get_all_conferences()
    page_size = "10"
    cards_html, count_html, page_html, page_num, prev_btn, next_btn = _build_list_view(data, 1, page_size)
    return (
        "Tất cả", "Tất cả", "Tất cả", False, False, "Tất cả", "", page_size,
        cards_html, count_html, page_html, page_num, prev_btn, next_btn,
    )


def _is_valid_date(date_str: str) -> bool:
    if not date_str:
        return True
    try:
        datetime.strptime(date_str, "%d/%m/%Y")
        return True
    except ValueError:
        return False


def do_add_conference(
    ten_hoi_thao,
    ten_tieng_anh,
    don_vi_to_chuc,
    linh_vuc,
    cap_hoi_thao,
    hinh_thuc,
    dia_diem,
    ngon_ngu,
    deadline_tom_tat,
    deadline_bai_day_du,
    ngay_to_chuc,
    phi_tham_du,
    co_tinh_diem_hdgsnn,
    ten_tap_chi_ky_yeu,
    khung_diem,
    hoi_dong_nganh,
    chi_muc_quoc_te,
    email_lien_he,
    so_dien_thoai_zalo,
    link_zalo_nhom,
    link_facebook,
    website,
    mo_ta,
    cfp_image_path,
):
    ten_hoi_thao = (ten_hoi_thao or "").strip()
    if not ten_hoi_thao:
        return "⚠️ Vui lòng nhập tên hội thảo."

    for field_name, value in (
        ("Deadline tóm tắt", deadline_tom_tat),
        ("Deadline bài đầy đủ", deadline_bai_day_du),
        ("Ngày tổ chức", ngay_to_chuc),
    ):
        if value and not _is_valid_date(value.strip()):
            return f"⚠️ {field_name} không đúng định dạng dd/mm/yyyy."

    cfp_image_data = ""
    if cfp_image_path:
        try:
            with open(cfp_image_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            mime_type = mimetypes.guess_type(cfp_image_path)[0] or "image/jpeg"
            cfp_image_data = f"data:{mime_type};base64,{b64}"
        except OSError:
            return "⚠️ Không thể đọc file ảnh CFP. Vui lòng thử lại."

    payload = {
        "ten_hoi_thao": ten_hoi_thao,
        "ten_tieng_anh": (ten_tieng_anh or "").strip(),
        "don_vi_to_chuc": (don_vi_to_chuc or "").strip(),
        "linh_vuc": (linh_vuc or "").strip(),
        "cap_hoi_thao": (cap_hoi_thao or "").strip(),
        "hinh_thuc": (hinh_thuc or "").strip(),
        "dia_diem": (dia_diem or "").strip(),
        "ngon_ngu": (ngon_ngu or "").strip(),
        "deadline_tom_tat": (deadline_tom_tat or "").strip(),
        "deadline_bai_day_du": (deadline_bai_day_du or "").strip(),
        "ngay_to_chuc": (ngay_to_chuc or "").strip(),
        "phi_tham_du": (phi_tham_du or "Miễn phí").strip(),
        "co_tinh_diem_hdgsnn": bool(co_tinh_diem_hdgsnn),
        "ten_tap_chi_ky_yeu": (ten_tap_chi_ky_yeu or "").strip(),
        "khung_diem": (khung_diem or "").strip(),
        "hoi_dong_nganh": (hoi_dong_nganh or "").strip(),
        "chi_muc_quoc_te": chi_muc_quoc_te or [],
        "email_lien_he": (email_lien_he or "").strip(),
        "so_dien_thoai_zalo": (so_dien_thoai_zalo or "").strip(),
        "link_zalo_nhom": (link_zalo_nhom or "").strip(),
        "link_facebook": (link_facebook or "").strip(),
        "website": (website or "").strip(),
        "mo_ta": (mo_ta or "").strip(),
        "cfp_image_data": cfp_image_data,
    }

    new_id = add_conference(payload)

    # Keep caches in sync so newly added records are available immediately.
    _CONF_BY_ID_CACHE.pop(new_id, None)
    _DETAIL_HTML_CACHE.pop(new_id, None)
    _POPUP_HTML_CACHE.pop(new_id, None)

    return (
        f"✅ Đã thêm hội thảo thành công (ID: {new_id}).\n"
        "Bạn có thể quay lại danh sách để kiểm tra kết quả."
    )


def do_reset_add_form():
    """Clear add-conference form so users can quickly add another record."""
    return (
        "", "",
        None, None, None, None,
        "", None,
        "", "", "",
        "Miễn phí", False,
        "", "", "",
        [],
        "", "",
        "", "", "",
        "",
        None,
        gr.update(value="", visible=False),
    )


def do_autofill_add_form():
    """Fill add-conference form with sample data for quick manual testing."""
    now = datetime.now()
    deadline_tom_tat = (now + timedelta(days=20)).strftime("%d/%m/%Y")
    deadline_day_du = (now + timedelta(days=35)).strftime("%d/%m/%Y")
    ngay_to_chuc = (now + timedelta(days=80)).strftime("%d/%m/%Y")

    return (
        "Hội thảo kiểm thử nhanh về AI trong giáo dục đại học",
        "Quick Test Conference on AI in Higher Education",
        "Trường Đại học Hùng Vương TP.HCM",
        "Công nghệ thông tin",
        "Cấp quốc gia",
        "Hybrid",
        "736 Nguyễn Trãi, Quận 5, TP.HCM",
        "Song ngữ",
        deadline_tom_tat,
        deadline_day_du,
        ngay_to_chuc,
        "500.000đ",
        True,
        "Proceedings Indexed by Scopus/ISI",
        "0.5 – 1.0 điểm",
        "Hội đồng ngành Công nghệ thông tin",
        ["Scopus", "Google Scholar"],
        "test-conference@hvu.edu.vn",
        "0909123456",
        "https://zalo.me/g/hvcon-test",
        "https://facebook.com/hvcon.test",
        "https://hvu.edu.vn/hoi-thao/test-ai-education",
        "Bản ghi auto fill phục vụ kiểm thử nhanh luồng thêm hội thảo trong hệ thống.",
        None,
        gr.update(value="⚡ Đã auto fill dữ liệu mẫu để test nhanh.", visible=True),
    )


def do_register(ho_ten, email, sdt, linh_vuc_qt, truong, email_notif, zalo_notif):
    if not ho_ten or not email:
        return "⚠️ Vui lòng điền đầy đủ Họ tên và Email trước khi đăng ký."
    channels = []
    if email_notif: channels.append("Email")
    if zalo_notif:  channels.append("Zalo")
    ch_str = " & ".join(channels) if channels else "hệ thống"
    lv_str = ", ".join(linh_vuc_qt) if linh_vuc_qt else "chưa chỉ định"
    return (
        f"✅  Đăng ký thành công!\n\n"
        f"Xin chào {ho_ten} 👋\n"
        f"Chúng tôi đã ghi nhận thông tin đăng ký của bạn.\n"
        f"Bạn sẽ nhận thông báo hội thảo qua: {ch_str}\n"
        f"Lĩnh vực quan tâm: {lv_str}\n"
        f"Đơn vị: {truong if truong else 'chưa cung cấp'}\n\n"
        f"Cảm ơn bạn đã tin tưởng HV Conference Portal! 🏛️\n"
        f"Trân trọng — Trường Đại học Hùng Vương TP.HCM"
    )


def render_popup_html(conf: dict) -> str:
    if not conf:
        return ""

    days_full = days_until(conf["deadline_bai_day_du"])
    days_tom = days_until(conf["deadline_tom_tat"])
    lv_color = _linh_vuc_color(conf["linh_vuc"])
    cm_badges = " ".join(_badge(cm, _chi_muc_color(cm)) for cm in conf["chi_muc_quoc_te"])

    return (
        '<div class="conf-popup-backdrop" onclick="if(event.target === this) hvClosePopup();">'
        '<div class="conf-popup-card">'
        '<button class="conf-popup-close" onclick="hvClosePopup()">×</button>'
        '<div class="conf-popup-head">'
        f'<span class="lv-pill" style="background:{lv_color}22;color:{lv_color};border:1px solid {lv_color}44;">{conf["linh_vuc"]}</span>'
        f'{_badge(conf["cap_hoi_thao"], _cap_color(conf["cap_hoi_thao"]))} '
        f'{_badge(conf["hinh_thuc"], _hinh_thuc_color(conf["hinh_thuc"]))}'
        '</div>'
        f'<h3 class="conf-popup-title">{conf["ten_hoi_thao"]}</h3>'
        f'<p class="conf-popup-sub">{conf["ten_tieng_anh"]}</p>'
        f'<p class="conf-popup-org">🏛️ {conf["don_vi_to_chuc"]}</p>'
        '<div class="conf-popup-main">'
        f'<div class="conf-popup-item"><b>📅 Deadline tóm tắt:</b> {conf["deadline_tom_tat"]} {_dl_label(days_tom)}</div>'
        f'<div class="conf-popup-item"><b>📄 Deadline bài đầy đủ:</b> {conf["deadline_bai_day_du"]} {_dl_label(days_full)}</div>'
        f'<div class="conf-popup-item"><b>🗓️ Ngày tổ chức:</b> {conf["ngay_to_chuc"]}</div>'
        f'<div class="conf-popup-item"><b>🗣️ Ngôn ngữ:</b> {conf["ngon_ngu"]}</div>'
        f'<div class="conf-popup-item"><b>📍 Địa điểm:</b> {conf["dia_diem"]}</div>'
        f'<div class="conf-popup-item"><b>💰 Phí:</b> {conf["phi_tham_du"]}</div>'
        '</div>'
        f'<p class="conf-popup-desc">{conf["mo_ta"]}</p>'
        f'<div class="conf-popup-index">{cm_badges}</div>'
        '<div class="conf-popup-actions">'
        '<button class="conf-popup-btn conf-popup-btn-secondary" onclick="hvClosePopup()">Đóng</button>'
        f'<button class="conf-popup-btn conf-popup-btn-primary" onclick="hvNavigate({conf["id"]})">Mở trang detail</button>'
        '</div>'
        '</div>'
        '</div>'
    )


def show_popup(nav_val: str):
    if not nav_val or not nav_val.strip() or nav_val.startswith("__close__"):
        return gr.update(value="", visible=False)

    try:
        conf_id = int(nav_val.split("_")[0])
    except (ValueError, IndexError):
        return gr.update(value="", visible=False)

    conf = _get_conf_cached(conf_id)
    if not conf:
        return gr.update(value="", visible=False)

    html = _POPUP_HTML_CACHE.get(conf_id)
    if not html:
        html = render_popup_html(conf)
        _POPUP_HTML_CACHE[conf_id] = html
    return gr.update(value=html, visible=True)


def show_detail(nav_val: str):
    if not nav_val or not nav_val.strip():
        return gr.update(), gr.update(), ""
    try:
        conf_id = int(nav_val.split("_")[0])
    except (ValueError, IndexError):
        return gr.update(), gr.update(), ""
    conf = _get_conf_cached(conf_id)
    if not conf:
        return gr.update(), gr.update(), ""

    html = _DETAIL_HTML_CACHE.get(conf_id)
    if not html:
        html = render_detail_html(conf)
        _DETAIL_HTML_CACHE[conf_id] = html

    return gr.update(visible=False), gr.update(visible=True), html


def go_back():
    return gr.update(visible=True), gr.update(visible=False)
