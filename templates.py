"""
templates.py — HTML templates for HV Conference Portal
"""

from database import get_all_conferences
from logic import get_stats


def get_hero_html() -> str:
    """Build the hero header HTML, reading live stats from the DB."""
    data = get_all_conferences()
    _t, _d, _u, _n = get_stats(data)
    return f"""
<div style="
    background:linear-gradient(160deg,#0F0F1A 0%,#1A1A2E 60%,#0F0F1A 100%);
    border-bottom:2px solid #8B0000;
    padding:0;
">
  <div style="
      background:#8B0000;color:#FFD700;
      text-align:center;padding:9px 16px;
      font-size:0.82rem;font-weight:500;letter-spacing:0.3px;
      font-family:'Be Vietnam Pro',sans-serif;
  ">
    🎓 Nền tảng thông báo hội thảo khoa học — Trường ĐH Hùng Vương TP.HCM
  </div>
  <div style="padding:40px 32px 36px;text-align:center;">
    <div style="font-size:2.6rem;margin-bottom:6px;">🏛️</div>
    <h1 style="
        font-size:2.6rem;font-weight:800;color:#FFFFFF;
        letter-spacing:-0.5px;margin:0 0 6px;
        font-family:'Be Vietnam Pro',sans-serif;
    ">
      HV <span style="color:#FFD700;">Conference</span> Portal
    </h1>
    <p style="
        font-size:0.85rem;color:#8B0000;font-weight:600;margin:0 0 10px;
        font-family:'Be Vietnam Pro',sans-serif;
    ">
        Powered by Trường Đại học Hùng Vương Thành phố Hồ Chí Minh
    </p>
    <p style="
        font-size:1rem;color:#B0B0C0;max-width:620px;
        margin:0 auto 28px;line-height:1.6;
        font-family:'Be Vietnam Pro',sans-serif;
    ">
        Khám phá hội thảo khoa học dành cho giảng viên &amp; nhà nghiên cứu Việt Nam
    </p>
    <div style="
        display:inline-flex;flex-wrap:wrap;justify-content:center;
        background:rgba(139,0,0,0.12);
        border:1px solid rgba(139,0,0,0.35);
        border-radius:14px;padding:13px 28px;
        max-width:700px;
        font-family:'Be Vietnam Pro',sans-serif;
    ">
      <span style="color:#FFD700;font-weight:700;font-size:0.88rem;padding:2px 14px;
                   border-right:1px solid rgba(255,255,255,0.1);">
        📋 {_t} Hội thảo
      </span>
      <span style="color:#00C48C;font-weight:700;font-size:0.88rem;padding:2px 14px;
                   border-right:1px solid rgba(255,255,255,0.1);">
        🎯 {_d} Có tính điểm HĐGSNN
      </span>
      <span style="color:#FF6B35;font-weight:700;font-size:0.88rem;padding:2px 14px;
                   border-right:1px solid rgba(255,255,255,0.1);">
        ⏰ {_u} Deadline sắp tới
      </span>
      <span style="color:#B0B0C0;font-weight:700;font-size:0.88rem;padding:2px 14px;">
        🏛️ {_n} Trường tham gia
      </span>
    </div>
  </div>
</div>
"""



REGISTER_TITLE_HTML = """
<div style="text-align:center;margin-bottom:28px;">
    <h2 style="
        font-size:1.6rem;font-weight:800;color:#FFD700;margin:0 0 8px;
        font-family:'Be Vietnam Pro',sans-serif;
    ">📬 Đăng ký nhận thông báo hội thảo</h2>
    <p style="
        color:#8090A8;font-size:0.88rem;
        font-family:'Be Vietnam Pro',sans-serif;
    ">
        Điền thông tin bên dưới để nhận thông báo hội thảo phù hợp với lĩnh vực của bạn.
    </p>
</div>
"""

# ── Footer ────────────────────────────────────────────────────────────────────
FOOTER_HTML = """
<div style="
    background:#080812;
    border-top:2px solid #8B0000;
    padding:36px 32px 28px;
    text-align:center;
    font-family:'Be Vietnam Pro',sans-serif;
">
  <div style="font-size:1.15rem;font-weight:700;color:#FFD700;margin-bottom:6px;">
    🏛️ HV Conference Portal
  </div>
  <div style="font-size:0.82rem;color:#8B0000;font-weight:600;margin-bottom:12px;">
    Powered by Trường Đại học Hùng Vương TP.HCM
  </div>
  <div style="font-size:0.8rem;color:#5060A0;margin-bottom:4px;">
    📍 736 Nguyễn Trãi, Phường 11, Quận 5, TP. Hồ Chí Minh
  </div>
  <div style="font-size:0.8rem;color:#5060A0;margin-bottom:16px;">
    📧 <a href="mailto:khoahoc@hvu.edu.vn"
          style="color:#5060A0;text-decoration:none;">khoahoc@hvu.edu.vn</a>
  </div>
  <div style="border-top:1px solid rgba(255,255,255,0.05);padding-top:14px;">
    <div style="font-size:0.76rem;color:#3A3A5C;">
      © 2025 Trường Đại học Hùng Vương TP.HCM. All rights reserved.
    </div>
    <div style="font-size:0.72rem;color:#2A2A3C;margin-top:4px;font-style:italic;">
      Nền tảng thử nghiệm — Demo Version 1.0
    </div>
  </div>
</div>
"""
