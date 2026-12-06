# Phép thử của App Sale Wintop

Chạy hết bằng một lệnh (từ gốc kho): `python tests/chay_het.py`

Cần Python 3, Node.js, và `pip install playwright` rồi `playwright install chromium`. Mỗi phép thử tự dựng máy chủ tĩnh tạm và **chặn mọi lời gọi tới `api.wintop.vn`** (trả giả): không ghi gì vào hệ thống thật. Quan trọng: App Sale gốc ghi THẬT vào máy chủ khi bấm "xong tư vấn" — đừng thử trên bản gốc.

| File | Kiểm gì |
|---|---|
| `test_cau_dong_y_va_tang_truong.py` | Câu xin đồng ý có lý do + chăm sóc, nhận định chỉ so chuẩn WHO, tìm bé theo SĐT |
| `test_hoi_dap.py` | Tab Hỏi-Đáp (bản biên tập 06/12): dữ liệu = biên tập từ chữ gốc tệp "Câu hỏi CSKH", KHÔNG mất chữ nào (so với `tools/cau_hoi_cskh_goc.json`); mở từng câu so kiểu + chữ từng dòng; thanh 5 bước, tích câu đã hỏi, nút Chép, Câu tiếp, nhóm, tìm + tô mọi chỗ khớp, trợ lý. `MUT=rut_gon\|bo_nguyen_tac\|to_dau\|cu\|bo_buoc\|khong_tick\|chep_sai\|lo_dau` phải SAI |
| `test_man_quet.py` | Màn quét BIO-SCAN chạy theo tiến độ (vạch quét đi xuống theo %, hoàn tất, chống bấm đúp, rời tab giữa chừng, giảm chuyển động) |

Ảnh chụp sinh ra ở `tests/_anh/` (không đưa lên Git).
