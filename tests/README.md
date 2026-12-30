# Phép thử của App Sale Wintop

Chạy hết bằng một lệnh (từ gốc kho): `python tests/chay_het.py`

Cần Python 3, Node.js, và `pip install playwright` rồi `playwright install chromium`. Mỗi phép thử tự dựng máy chủ tĩnh tạm và **chặn mọi lời gọi tới `api.wintop.vn`** (trả giả): không ghi gì vào hệ thống thật. Quan trọng: App Sale gốc ghi THẬT vào máy chủ khi bấm "xong tư vấn" — đừng thử trên bản gốc.

| File | Kiểm gì |
|---|---|
| `test_cau_dong_y_va_tang_truong.py` | Câu xin đồng ý có lý do + chăm sóc, nhận định chỉ so chuẩn WHO, tìm bé theo SĐT |
| `test_hoi_dap.py` | Tab Hỏi-Đáp (bản biên tập 06/12): dữ liệu = biên tập từ chữ gốc tệp "Câu hỏi CSKH", KHÔNG mất chữ nào (so với `tools/cau_hoi_cskh_goc.json`); mở từng câu so kiểu + chữ từng dòng; thanh 5 bước, tích câu đã hỏi, nút Chép, Câu tiếp, nhóm, tìm + tô mọi chỗ khớp, trợ lý. `MUT=rut_gon\|bo_nguyen_tac\|to_dau\|cu\|bo_buoc\|khong_tick\|chep_sai\|lo_dau` phải SAI |
| `test_gop_y_nghiem_thu.py` | Nhóm 1 góp ý nghiệm thu 12/2026 (F01 linh vật nổi ẩn ở màn tư vấn / đơn, F04 hai nút lên đơn cùng số lượng + mang người mua, F05 chuông chào 1 lần / ngày, F14 tiền sử theo đối tượng, F15 cân sát ngưỡng, F17 câu bảo mật, F18 câu đồng bộ đơn theo trạng thái thật, F20 ảnh nhỏ WebP, F21 ẩn mục chưa có link / bài nghe trống, F22 câu SĐT sai). Chromium + WebKit, service worker chặn. Kiểm ngược: `MUT=fab_hien\|don_le\|chao_day\|bong_tv\|hist_chung\|so_trung\|so_hai\|bao_mat_cu\|dong_bo_cu\|anh_goc\|link_cho|sdt_cu|gia_cu|hoi_gia` đều SAI; F02 Trợ lý không nêu giá, hỏi giá -> giá theo NPP |\|sdt_cu` đều SAI |
| `test_trang_chu.py` | Trang chủ (30/12/2026): "Cần gọi hôm nay" chỉ khách đã đồng ý câu có "nhắc lịch", ngày hẹn theo bảng `CAN_DO_LAI`, đổi ý thì hết nhắc, Đã gọi / Hẹn lại còn sau khi tải lại, trống khác hỏng, đo cỡ chữ / bo góc / vùng chạm. `ENG=chromium` chạy 1 trình duyệt. `MUT=lo_dong_y\|nhan_v3\|sai_bang\|lech_ngay\|gio_utc\|quen_tu_choi\|van_gui\|khong_luu\|giu_ghi_chu\|loi_la_trong\|nuot_loi\|fab_noi\|chu_nho\|nut_nho\|nhac_sp` phải SAI |
| `test_man_quet.py` | Màn quét BIO-SCAN chạy theo tiến độ (vạch quét đi xuống theo %, hoàn tất, chống bấm đúp, rời tab giữa chừng, giảm chuyển động) |

Ảnh chụp sinh ra ở `tests/_anh/` (không đưa lên Git).
