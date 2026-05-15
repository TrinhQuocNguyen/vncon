# 🏛️ HV Conference Portal

**Nền tảng thông báo hội thảo khoa học — Demo Version 1.0**
Powered by **Trường Đại học Hùng Vương TP.HCM**

---

## Giới thiệu

HV Conference Portal là ứng dụng web thử nghiệm giúp giảng viên và nhà nghiên cứu
Việt Nam khám phá, theo dõi và nhận thông báo về các hội thảo khoa học trong và ngoài nước.

Ứng dụng được xây dựng bằng Python và Gradio 4.x, không cần cơ sở dữ liệu ngoài.

---

## Tính năng nổi bật

- 📋 Hiển thị 12 hội thảo khoa học với đầy đủ thông tin
- 🎯 Đánh dấu hội thảo **có tính điểm HĐGSNN** với khung điểm cụ thể
- ⏰ Cảnh báo **deadline gấp** (< 14 ngày) bằng badge nhấp nháy đỏ
- 🔍 Bộ lọc theo: Lĩnh vực · Cấp hội thảo · Hình thức · Tính điểm · Deadline
- 📬 Form đăng ký nhận thông báo qua Email / Zalo
- 📱 Thiết kế responsive — đẹp trên mobile, tablet và desktop
- 🌐 Giao diện song ngữ Việt–Anh, font **Be Vietnam Pro**
- 🎨 Màu sắc thương hiệu Hùng Vương: đỏ `#8B0000` + vàng `#FFD700`

---

## Yêu cầu hệ thống

- Python **3.11+**
- pip (trình quản lý gói Python)
- Kết nối Internet (để tải Google Font "Be Vietnam Pro")

---

## Hướng dẫn cài đặt & chạy

### 1. Cài đặt thư viện

```bash
pip install -r requirements.txt
```

### 2. Khởi động ứng dụng

```bash
python app.py
```

### 3. Truy cập trình duyệt

Sau khi khởi động, mở trình duyệt và vào địa chỉ:

```
http://localhost:7860
```

Hoặc sử dụng đường dẫn **share link** được in ra terminal (nếu `share=True`).

---

## Cấu trúc dự án

```
VNCon/
├── app.py            # Toàn bộ ứng dụng (single-file)
├── requirements.txt  # Danh sách thư viện
└── README.md         # Tài liệu này
```

---

## Dữ liệu mẫu

Ứng dụng sử dụng **12 hội thảo khoa học giả lập** với dữ liệu thực tế, bao gồm:

| # | Đơn vị tổ chức | Lĩnh vực | Cấp | Tính điểm |
|---|----------------|----------|-----|-----------|
| 1 | Trường ĐH Hùng Vương TP.HCM | Công nghệ thông tin | Quốc tế | ✅ |
| 2 | Trường ĐH Hùng Vương TP.HCM | Kinh tế | Quốc gia | ✅ |
| 3 | ĐH Bách Khoa TP.HCM | Công nghệ thông tin | Quốc tế | ✅ |
| 4 | ĐH Kinh tế TP.HCM | Kinh tế | Quốc gia | ✅ |
| 5 | ĐH Quốc gia TP.HCM | Giáo dục | Quốc gia | ❌ |
| 6 | ĐH Y Dược TP.HCM | Y học | Quốc tế | ❌ |
| 7 | ĐH Bách Khoa TP.HCM | Kỹ thuật | Cấp trường | ❌ |
| 8 | ĐH KHXH&NV TP.HCM | Khoa học xã hội | Quốc gia | ❌ |
| 9 | ĐH Sư phạm TP.HCM | Giáo dục | Cấp trường | ❌ |
| 10 | ĐH Công nghệ TT TP.HCM | Toán học | Quốc tế | ❌ |
| 11 | ĐH Kinh tế TP.HCM | Kinh tế | Quốc gia | ❌ |
| 12 | ĐH Công nghệ TT TP.HCM | Công nghệ thông tin | Cấp trường | ❌ |

> Hội thảo 1 và 2 có **deadline trong vòng 14 ngày** (tính từ ngày tạo dữ liệu).

---

## Thông tin liên hệ

**Trường Đại học Hùng Vương TP.HCM**
- 📍 736 Nguyễn Trãi, Phường 11, Quận 5, TP. Hồ Chí Minh
- 📧 khoahoc@hvu.edu.vn
- 🌐 https://hvu.edu.vn

---

© 2025 Trường Đại học Hùng Vương TP.HCM. All rights reserved.
*Nền tảng thử nghiệm — Demo Version 1.0*
