"""
app.py — HV Conference Portal (entry point)
Powered by Trường Đại học Hùng Vương TP.HCM
Stack: Python 3.11+ · Gradio 6.x · SQLite3
"""

import gradio as gr
import inspect

from database  import init_db, get_all_conferences
from data      import MONTH_NAMES, LINH_VUC_LIST, CAP_LIST, HINH_THUC_LIST, CHI_MUC_LIST, TRUONG_LIST
from styles    import CSS
from templates import get_hero_html, REGISTER_TITLE_HTML, FOOTER_HTML
from logic     import (
    render_cards, build_count_html,
    build_pagination_html,
    do_filter_first_page, do_prev_page, do_next_page, do_reset, do_register, do_add_conference,
    do_reset_add_form, do_autofill_add_form,
    show_detail, go_back, preload_detail_cache,
)

# ── Bootstrap database ────────────────────────────────────────
init_db()
preload_detail_cache()

# ── Static choices ─────────────────────────────────────────────
MONTH_CHOICES = ["Tất cả"] + MONTH_NAMES

# ── Gradio theme ──────────────────────────────────────────────
_THEME = gr.themes.Base(
    primary_hue=gr.themes.colors.red,
    secondary_hue=gr.themes.colors.yellow,
    neutral_hue=gr.themes.colors.slate,
    font=[gr.themes.GoogleFont("Be Vietnam Pro"), "Arial", "sans-serif"],
).set(
    body_background_fill="#0F0F1A",
    body_background_fill_dark="#0F0F1A",
    block_background_fill="#1A1A2E",
    block_background_fill_dark="#1A1A2E",
    input_background_fill="#0F0F1A",
    input_background_fill_dark="#0F0F1A",
    border_color_primary="rgba(255,215,0,0.2)",
    border_color_primary_dark="rgba(255,215,0,0.2)",
    button_primary_background_fill="#8B0000",
    button_primary_background_fill_hover="#CC0000",
    button_primary_text_color="#FFFFFF",
    checkbox_label_text_color="#B0B0C0",
    checkbox_label_text_color_dark="#B0B0C0",
)

# ── JS injected at page load ───────────────────────────────────
_INIT_JS = """
() => {
    var popupRoot = null;
    var HOME_SCROLL_KEY = 'hv-home-scroll-y';

    function isHomeView() {
        var url = new URL(window.location.href);
        return !url.searchParams.get('post_id');
    }

    function saveHomeScroll() {
        if (!isHomeView()) return;
        sessionStorage.setItem(HOME_SCROLL_KEY, String(window.scrollY || 0));
    }

    function restoreHomeScroll() {
        if (!isHomeView()) return;
        var saved = sessionStorage.getItem(HOME_SCROLL_KEY);
        if (saved == null) return;
        var y = parseInt(saved, 10);
        if (!Number.isFinite(y) || y < 0) return;
        window.scrollTo(0, y);
    }

    function ensurePopupRoot() {
        popupRoot = document.getElementById('quick-popup-root');
        if (!popupRoot) {
            popupRoot = document.createElement('div');
            popupRoot.id = 'quick-popup-root';
            document.body.appendChild(popupRoot);
        }
    }

    function escHtml(s) {
        return String(s || '')
            .replaceAll('&', '&amp;')
            .replaceAll('<', '&lt;')
            .replaceAll('>', '&gt;')
            .replaceAll('"', '&quot;')
            .replaceAll("'", '&#39;');
    }

    function setSignalValue(rootId, value, actionName) {
        var root = document.getElementById(rootId) || document.querySelector('[id$="' + rootId + '"]');
        var inp = null;

        if (root) {
            if (root.matches && root.matches('textarea, input')) {
                inp = root;
            } else {
                inp = root.querySelector('textarea, input');
            }
        }

        if (!inp) {
            inp = document.querySelector('#' + rootId + ' textarea, #' + rootId + ' input, [id$="' + rootId + '"] textarea, [id$="' + rootId + '"] input');
        }

        if (!inp) {
            console.warn(actionName + ': cannot find signal input', rootId);
            return;
        }

        var proto = inp.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
        var nativeSetter = Object.getOwnPropertyDescriptor(proto, 'value');
        if (nativeSetter && nativeSetter.set) {
            nativeSetter.set.call(inp, value);
        } else {
            inp.value = value;
        }

        inp.dispatchEvent(new Event('input', { bubbles: true }));
        inp.dispatchEvent(new Event('change', { bubbles: true }));
    }

    window.hvOpenPopupFromButton = function(btn) {
        if (!btn || !btn.dataset) return;
        ensurePopupRoot();

        var d = btn.dataset;
        var confId = Number(d.id || 0);
        if (!Number.isFinite(confId) || confId <= 0) return;

        var modalHtml =
            '<div class="conf-popup-backdrop" onclick="if(event.target===this) hvClosePopup();">' +
                '<div class="conf-popup-card">' +
                    '<button class="conf-popup-close" onclick="hvClosePopup()">×</button>' +
                    '<div class="conf-popup-head">' +
                        '<span class="lv-pill">' + escHtml(d.linhvuc) + '</span>' +
                        '<span class="contact-btn" style="background:#0A7CFF;">' + escHtml(d.cap) + '</span>' +
                        '<span class="contact-btn" style="background:#7B3F00;">' + escHtml(d.hinhthuc) + '</span>' +
                    '</div>' +
                    '<h3 class="conf-popup-title">' + escHtml(d.title) + '</h3>' +
                    '<p class="conf-popup-sub">' + escHtml(d.en) + '</p>' +
                    '<p class="conf-popup-org">🏛️ ' + escHtml(d.org) + '</p>' +
                    '<div class="conf-popup-main">' +
                        '<div class="conf-popup-item"><b>📅 Deadline tóm tắt:</b> ' + escHtml(d.tomtat) + '</div>' +
                        '<div class="conf-popup-item"><b>📄 Deadline bài đầy đủ:</b> ' + escHtml(d.full) + '</div>' +
                        '<div class="conf-popup-item"><b>🗓️ Ngày tổ chức:</b> ' + escHtml(d.ngay) + '</div>' +
                        '<div class="conf-popup-item"><b>🗣️ Ngôn ngữ:</b> ' + escHtml(d.ngonngu) + '</div>' +
                        '<div class="conf-popup-item"><b>📍 Địa điểm:</b> ' + escHtml(d.diadiem) + '</div>' +
                        '<div class="conf-popup-item"><b>💰 Phí:</b> ' + escHtml(d.phi) + '</div>' +
                    '</div>' +
                    '<p class="conf-popup-desc">' + escHtml(d.mota) + '</p>' +
                    '<div class="conf-popup-actions">' +
                        '<button class="conf-popup-btn conf-popup-btn-secondary" onclick="hvClosePopup()">Đóng</button>' +
                        '<button class="conf-popup-btn conf-popup-btn-primary" onclick="hvNavigate(' + confId + ')">Mở trang detail</button>' +
                    '</div>' +
                '</div>' +
            '</div>';

        popupRoot.innerHTML = modalHtml;
    };

    // hvClosePopup(): hide popup.
    window.hvClosePopup = function() {
        ensurePopupRoot();
        popupRoot.innerHTML = '';
    };

    // hvNavigate(confId): open detail page and sync URL post_id.
    window.hvNavigate = function(confId) {
        saveHomeScroll();
        window.hvClosePopup();
        var url = new URL(window.location.href);
        url.searchParams.set('post_id', String(confId));
        window.history.pushState({ post_id: confId }, '', url.toString());
        setSignalValue('conf-nav-input', confId + '_' + Date.now(), 'hvNavigate');
    };

    // hvGoBack(): called by floating back button inside detail view
    window.hvGoBack = function() {
        var url = new URL(window.location.href);
        url.searchParams.delete('post_id');
        window.history.pushState({}, '', url.toString());
        window.hvClosePopup();
        var btn = document.getElementById('btn-go-back');
        if (btn) btn.click();
        setTimeout(restoreHomeScroll, 120);
    };

    // Support opening direct URL like ?post_id=15.
    window.hvOpenDetailFromUrl = function() {
        var url = new URL(window.location.href);
        var postId = url.searchParams.get('post_id');
        if (!postId) return;
        var confId = parseInt(postId, 10);
        if (!Number.isFinite(confId) || confId <= 0) return;
        setSignalValue('conf-nav-input', confId + '_' + Date.now(), 'hvOpenDetailFromUrl');
    };

    setTimeout(window.hvOpenDetailFromUrl, 120);

    // Keep homepage scroll stable after Gradio mounts/re-renders.
    window.addEventListener('scroll', saveHomeScroll, { passive: true });
    window.addEventListener('beforeunload', saveHomeScroll);
    if (history && 'scrollRestoration' in history) {
        history.scrollRestoration = 'manual';
    }
    setTimeout(restoreHomeScroll, 40);
    setTimeout(restoreHomeScroll, 220);
    setTimeout(restoreHomeScroll, 600);

    // Ensure the fixed back button and native back button both clear post_id.
    setTimeout(function() {
        var nativeBack = document.getElementById('btn-go-back');
        if (nativeBack) {
            nativeBack.addEventListener('click', function() {
                var url = new URL(window.location.href);
                url.searchParams.delete('post_id');
                window.history.replaceState({}, '', url.toString());
            });
        }
    }, 200);
}
"""

# Gradio API compatibility: css/theme moved between Blocks() and launch() across versions.
_LAUNCH_PARAMS = inspect.signature(gr.Blocks.launch).parameters
_PASS_STYLE_TO_LAUNCH = "css" in _LAUNCH_PARAMS and "theme" in _LAUNCH_PARAMS

# ═══════════════════════════════════════════════════════════════
# Gradio app
# ═══════════════════════════════════════════════════════════════
_blocks_kwargs = {"title": "HV Conference Portal — Trường ĐH Hùng Vương TP.HCM"}
if not _PASS_STYLE_TO_LAUNCH:
    _blocks_kwargs.update({"css": CSS, "theme": _THEME})

with gr.Blocks(**_blocks_kwargs) as demo:

    # Hidden textbox for JS → Python navigation signal
    conf_nav = gr.Textbox(
        value="",
        visible=True,
        elem_id="conf-nav-input",
        elem_classes="conf-nav-hidden",
    )

    # ══════════════════════════════════════════════════════════
    # LIST VIEW (visible by default)
    # ══════════════════════════════════════════════════════════
    with gr.Column(visible=True) as list_col:

        # SECTION 1: Hero header
        gr.HTML(get_hero_html())

        # SECTION 2: Month nav bar
        month_nav = gr.Radio(
            choices=MONTH_CHOICES,
            value="Tất cả",
            label="",
            elem_classes="month-nav",
            show_label=False,
        )

        # SECTION 3: Filter bar
        with gr.Group(elem_classes="filter-wrap"):
            gr.HTML(
                '<p style="color:#FFD700;font-weight:700;font-size:0.95rem;margin:0 0 14px;">'
                "🔎 Bộ lọc tìm kiếm hội thảo</p>"
            )
            with gr.Row():
                search_input = gr.Textbox(
                    label="🔍 Tìm kiếm theo tên",
                    placeholder="Nhập từ khóa tìm hội thảo...",
                    elem_classes="dark-input",
                )
            with gr.Row():
                linh_vuc_dd = gr.Dropdown(
                    choices=["Tất cả"] + LINH_VUC_LIST,
                    value="Tất cả",
                    label="Lĩnh vực",
                    interactive=True,
                    elem_classes="dark-select",
                )
                cap_dd = gr.Dropdown(
                    choices=["Tất cả"] + CAP_LIST,
                    value="Tất cả",
                    label="Cấp hội thảo",
                    interactive=True,
                    elem_classes="dark-select",
                )
                hinh_thuc_dd = gr.Dropdown(
                    choices=["Tất cả"] + HINH_THUC_LIST,
                    value="Tất cả",
                    label="Hình thức",
                    interactive=True,
                    elem_classes="dark-select",
                )
            with gr.Row():
                chi_tinh_diem_cb = gr.Checkbox(
                    label="Chỉ hiện hội thảo có tính điểm HĐGSNN ✓",
                    value=False,
                    elem_classes="dark-check",
                )
                deadline_soon_cb = gr.Checkbox(
                    label="Deadline trong 30 ngày ⚠️",
                    value=False,
                    elem_classes="dark-check",
                )
            with gr.Row():
                search_btn = gr.Button("🔍 Tìm kiếm", elem_classes="btn-search")
                reset_btn  = gr.Button("↺ Đặt lại",   elem_classes="btn-reset")
                add_conf_btn = gr.Button("➕ Thêm hội thảo", elem_classes="btn-register")

        # SECTION 4: Results
        _all_data = get_all_conferences()
        _default_page_size = "10"
        _initial_total = len(_all_data)
        _initial_page_size = int(_default_page_size)
        _initial_total_pages = max(1, (_initial_total + _initial_page_size - 1) // _initial_page_size)
        with gr.Group(elem_classes="results-wrap"):
            results_count = gr.HTML(build_count_html(_all_data))
            with gr.Row():
                page_size_dd = gr.Dropdown(
                    choices=["10", "20", "50"],
                    value=_default_page_size,
                    label="Số card / trang",
                    allow_custom_value=True,
                    interactive=True,
                    elem_classes="dark-select",
                )
                prev_page_btn = gr.Button("← Trang trước", elem_classes="btn-reset", interactive=False)
                page_info_html = gr.HTML(
                    build_pagination_html(1, _initial_total_pages, _initial_total, _initial_page_size)
                )
                next_page_btn = gr.Button(
                    "Trang sau →",
                    elem_classes="btn-search",
                    interactive=(_initial_total_pages > 1),
                )
            cards_output = gr.HTML(render_cards(_all_data[:_initial_page_size]))
            current_page_state = gr.State(1)

        gr.HTML('<div id="quick-popup-root"></div>')

        # SECTION 5: Registration form
        with gr.Group(elem_classes="register-wrap"):
            gr.HTML(REGISTER_TITLE_HTML)
            with gr.Row():
                ho_ten_input = gr.Textbox(
                    label="👤 Họ và tên *",
                    placeholder="Nguyễn Văn An",
                    elem_classes="dark-input",
                )
                email_input = gr.Textbox(
                    label="📧 Email công tác *",
                    placeholder="gv.nguyen@university.edu.vn",
                    elem_classes="dark-input",
                )
            with gr.Row():
                sdt_input = gr.Textbox(
                    label="📱 Số điện thoại / Zalo",
                    placeholder="0909 xxx xxx",
                    elem_classes="dark-input",
                )
                truong_input = gr.Dropdown(
                    choices=TRUONG_LIST,
                    label="🏛️ Trường / Đơn vị công tác",
                    interactive=True,
                    elem_classes="dark-select",
                )
            linh_vuc_qt_input = gr.Dropdown(
                choices=LINH_VUC_LIST,
                label="📚 Lĩnh vực quan tâm (có thể chọn nhiều)",
                multiselect=True,
                interactive=True,
                elem_classes="dark-select",
            )
            with gr.Row():
                email_notif_cb = gr.Checkbox(
                    label="📧 Nhận thông báo qua Email",
                    value=True,
                    elem_classes="dark-check",
                )
                zalo_notif_cb = gr.Checkbox(
                    label="📱 Nhận thông báo qua Zalo",
                    value=False,
                    elem_classes="dark-check",
                )
            register_btn = gr.Button(
                "✅ Đăng ký nhận thông báo",
                elem_classes="btn-register",
            )
            register_result = gr.Textbox(
                label="",
                lines=8,
                interactive=False,
                visible=False,
                elem_classes="success-msg",
            )

        # SECTION 6: Footer
        gr.HTML(FOOTER_HTML)

    # ══════════════════════════════════════════════════════════
    # DETAIL VIEW (hidden by default)
    # ══════════════════════════════════════════════════════════
    with gr.Column(visible=False) as detail_col:
        back_btn     = gr.Button("← Quay lại danh sách", elem_id="btn-go-back",
                                 elem_classes="btn-reset")
        detail_output = gr.HTML("")

    # ══════════════════════════════════════════════════════════
    # ADD NEW CONFERENCE VIEW (hidden by default)
    # ══════════════════════════════════════════════════════════
    with gr.Column(visible=False) as add_col:
        add_back_btn = gr.Button("← Quay lại danh sách", elem_classes="btn-reset")
        with gr.Group(elem_classes="register-wrap"):
            gr.HTML(
                '<h2 style="margin:0 0 12px;color:#FFD700;">➕ Thêm mới hội thảo</h2>'
                '<p style="margin:0 0 18px;color:#A9B8DF;font-size:0.9rem;">'
                'Nhập thông tin hội thảo để thêm vào hệ thống.</p>'
            )

            with gr.Row():
                add_ten_hoi_thao = gr.Textbox(
                    label="📝 Tên hội thảo *",
                    placeholder="VD: Hội thảo Khoa học Công nghệ thông tin 2027",
                    elem_classes="dark-input",
                )
                add_ten_tieng_anh = gr.Textbox(
                    label="🌐 Tên tiếng Anh",
                    placeholder="Conference on ...",
                    elem_classes="dark-input",
                )

            with gr.Row():
                add_don_vi = gr.Dropdown(
                    choices=TRUONG_LIST,
                    label="🏛️ Đơn vị tổ chức",
                    allow_custom_value=True,
                    interactive=True,
                    elem_classes="dark-select",
                )
                add_linh_vuc = gr.Dropdown(
                    choices=LINH_VUC_LIST,
                    label="📚 Lĩnh vực",
                    interactive=True,
                    elem_classes="dark-select",
                )
                add_cap = gr.Dropdown(
                    choices=CAP_LIST,
                    label="🏆 Cấp hội thảo",
                    interactive=True,
                    elem_classes="dark-select",
                )
                add_hinh_thuc = gr.Dropdown(
                    choices=HINH_THUC_LIST,
                    label="🎭 Hình thức",
                    interactive=True,
                    elem_classes="dark-select",
                )

            with gr.Row():
                add_deadline_tom_tat = gr.Textbox(
                    label="📅 Deadline tóm tắt (dd/mm/yyyy)",
                    placeholder="25/06/2026",
                    elem_classes="dark-input",
                )
                add_deadline_day_du = gr.Textbox(
                    label="📄 Deadline bài đầy đủ (dd/mm/yyyy)",
                    placeholder="05/07/2026",
                    elem_classes="dark-input",
                )
                add_ngay_to_chuc = gr.Textbox(
                    label="🗓️ Ngày tổ chức (dd/mm/yyyy)",
                    placeholder="20/08/2026",
                    elem_classes="dark-input",
                )

            with gr.Row():
                add_dia_diem = gr.Textbox(
                    label="📍 Địa điểm",
                    placeholder="TP.HCM hoặc online",
                    elem_classes="dark-input",
                )
                add_ngon_ngu = gr.Dropdown(
                    choices=["Tiếng Việt", "Tiếng Anh", "Song ngữ"],
                    label="🗣️ Ngôn ngữ",
                    allow_custom_value=True,
                    interactive=True,
                    elem_classes="dark-select",
                )
                add_phi = gr.Textbox(
                    label="💰 Phí tham dự",
                    value="Miễn phí",
                    elem_classes="dark-input",
                )

            with gr.Row():
                add_tinh_diem = gr.Checkbox(
                    label="✅ Có tính điểm HĐGSNN",
                    value=False,
                    elem_classes="dark-check",
                )
                add_chi_muc = gr.Dropdown(
                    choices=CHI_MUC_LIST,
                    label="🔗 Chỉ mục quốc tế",
                    multiselect=True,
                    interactive=True,
                    elem_classes="dark-select",
                )

            with gr.Row():
                add_tap_chi = gr.Textbox(label="📊 Tạp chí / Kỷ yếu", elem_classes="dark-input")
                add_khung_diem = gr.Textbox(label="⭐ Khung điểm", elem_classes="dark-input")
                add_hoi_dong = gr.Textbox(label="🏛️ Hội đồng ngành", elem_classes="dark-input")

            with gr.Row():
                add_email = gr.Textbox(label="📧 Email liên hệ", elem_classes="dark-input")
                add_sdt = gr.Textbox(label="📱 SĐT / Zalo", elem_classes="dark-input")

            with gr.Row():
                add_link_zalo = gr.Textbox(label="👥 Link nhóm Zalo", elem_classes="dark-input")
                add_link_facebook = gr.Textbox(label="📘 Link Facebook", elem_classes="dark-input")
                add_website = gr.Textbox(label="🌐 Website", elem_classes="dark-input")

            add_mo_ta = gr.Textbox(
                label="🧾 Mô tả hội thảo",
                lines=5,
                placeholder="Giới thiệu ngắn về nội dung và mục tiêu hội thảo...",
                elem_classes="dark-input",
            )

            add_cfp_image = gr.Image(
                label="🖼️ Ảnh CFP (tuỳ chọn)",
                type="filepath",
                elem_classes="dark-input",
            )

            with gr.Row():
                add_submit_btn = gr.Button("💾 Lưu hội thảo", elem_classes="btn-register")
                add_new_conf_btn = gr.Button("➕ Thêm hội thảo mới", elem_classes="btn-search")
                add_autofill_btn = gr.Button("⚡ Auto fill test", elem_classes="btn-reset")
            add_result = gr.Textbox(
                label="",
                lines=4,
                interactive=False,
                visible=False,
                elem_classes="success-msg",
            )

    # ── Wire JS → Python navigation ──────────────────────────
    conf_nav.change(
        fn=show_detail,
        inputs=[conf_nav],
        outputs=[list_col, detail_col, detail_output],
        queue=False,
    )

    # ── Back button ───────────────────────────────────────────
    back_btn.click(
        fn=go_back,
        inputs=[],
        outputs=[list_col, detail_col],
    )

    add_conf_btn.click(
        fn=lambda: (gr.update(visible=False), gr.update(visible=False), gr.update(visible=True)),
        inputs=[],
        outputs=[list_col, detail_col, add_col],
    )
    add_back_btn.click(
        fn=lambda: (gr.update(visible=True), gr.update(visible=False), gr.update(visible=False)),
        inputs=[],
        outputs=[list_col, detail_col, add_col],
    )

    # ── Filter wiring ──────────────────────────────────────────
    _filter_inputs = [
        linh_vuc_dd, cap_dd, hinh_thuc_dd,
        chi_tinh_diem_cb, deadline_soon_cb,
        month_nav, search_input, page_size_dd,
    ]
    _paging_inputs = _filter_inputs + [current_page_state]
    _filter_outputs = [
        cards_output, results_count, page_info_html,
        current_page_state, prev_page_btn, next_page_btn,
    ]

    month_nav.change(fn=do_filter_first_page, inputs=_filter_inputs, outputs=_filter_outputs)
    linh_vuc_dd.change(fn=do_filter_first_page, inputs=_filter_inputs, outputs=_filter_outputs)
    cap_dd.change(fn=do_filter_first_page, inputs=_filter_inputs, outputs=_filter_outputs)
    hinh_thuc_dd.change(fn=do_filter_first_page, inputs=_filter_inputs, outputs=_filter_outputs)
    chi_tinh_diem_cb.change(fn=do_filter_first_page, inputs=_filter_inputs, outputs=_filter_outputs)
    deadline_soon_cb.change(fn=do_filter_first_page, inputs=_filter_inputs, outputs=_filter_outputs)
    search_input.change(fn=do_filter_first_page, inputs=_filter_inputs, outputs=_filter_outputs)
    page_size_dd.change(fn=do_filter_first_page, inputs=_filter_inputs, outputs=_filter_outputs)
    search_btn.click(fn=do_filter_first_page, inputs=_filter_inputs, outputs=_filter_outputs)
    prev_page_btn.click(fn=do_prev_page, inputs=_paging_inputs, outputs=_filter_outputs)
    next_page_btn.click(fn=do_next_page, inputs=_paging_inputs, outputs=_filter_outputs)

    reset_btn.click(
        fn=do_reset,
        inputs=[],
        outputs=[
            linh_vuc_dd, cap_dd, hinh_thuc_dd,
            chi_tinh_diem_cb, deadline_soon_cb,
            month_nav, search_input, page_size_dd,
            cards_output, results_count, page_info_html,
            current_page_state, prev_page_btn, next_page_btn,
        ],
    )

    # ── Registration wiring ────────────────────────────────────
    register_btn.click(
        fn=do_register,
        inputs=[ho_ten_input, email_input, sdt_input,
                linh_vuc_qt_input, truong_input,
                email_notif_cb, zalo_notif_cb],
        outputs=register_result,
    ).then(
        fn=lambda: gr.update(visible=True),
        inputs=[],
        outputs=register_result,
    )

    add_submit_btn.click(
        fn=do_add_conference,
        inputs=[
            add_ten_hoi_thao, add_ten_tieng_anh, add_don_vi,
            add_linh_vuc, add_cap, add_hinh_thuc,
            add_dia_diem, add_ngon_ngu,
            add_deadline_tom_tat, add_deadline_day_du, add_ngay_to_chuc,
            add_phi, add_tinh_diem,
            add_tap_chi, add_khung_diem, add_hoi_dong,
            add_chi_muc,
            add_email, add_sdt,
            add_link_zalo, add_link_facebook, add_website,
            add_mo_ta, add_cfp_image,
        ],
        outputs=add_result,
    ).then(
        fn=lambda: gr.update(visible=True),
        inputs=[],
        outputs=add_result,
    ).then(
        fn=do_filter_first_page,
        inputs=_filter_inputs,
        outputs=_filter_outputs,
    )

    add_new_conf_btn.click(
        fn=do_reset_add_form,
        inputs=[],
        outputs=[
            add_ten_hoi_thao, add_ten_tieng_anh,
            add_don_vi, add_linh_vuc, add_cap, add_hinh_thuc,
            add_dia_diem, add_ngon_ngu,
            add_deadline_tom_tat, add_deadline_day_du, add_ngay_to_chuc,
            add_phi, add_tinh_diem,
            add_tap_chi, add_khung_diem, add_hoi_dong,
            add_chi_muc,
            add_email, add_sdt,
            add_link_zalo, add_link_facebook, add_website,
            add_mo_ta,
            add_cfp_image,
            add_result,
        ],
    )

    add_autofill_btn.click(
        fn=do_autofill_add_form,
        inputs=[],
        outputs=[
            add_ten_hoi_thao, add_ten_tieng_anh,
            add_don_vi, add_linh_vuc, add_cap, add_hinh_thuc,
            add_dia_diem, add_ngon_ngu,
            add_deadline_tom_tat, add_deadline_day_du, add_ngay_to_chuc,
            add_phi, add_tinh_diem,
            add_tap_chi, add_khung_diem, add_hoi_dong,
            add_chi_muc,
            add_email, add_sdt,
            add_link_zalo, add_link_facebook, add_website,
            add_mo_ta,
            add_cfp_image,
            add_result,
        ],
    )

    # ── Inject JS at page load ─────────────────────────────────
    demo.load(fn=None, js=_INIT_JS)


# ═══════════════════════════════════════════════════════════════
# Launch
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    _launch_kwargs = dict(
        server_name="0.0.0.0",
        server_port=1111,
        share=True,
    )
    if _PASS_STYLE_TO_LAUNCH:
        _launch_kwargs.update({"css": CSS, "theme": _THEME})

    demo.launch(**_launch_kwargs)
