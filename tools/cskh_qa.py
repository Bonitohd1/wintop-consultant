# -*- coding: utf-8 -*-
"""Sinh dữ liệu Hỏi-Đáp (biến QA trong index.html) từ tệp "Câu hỏi CSKH.xlsx" của Isopharma (Drive, pm01@isopharma.vn, sửa 05/12/2026).

Vì sao có script này: góp ý Bên A (Sheet "Nội dung sản phẩm", tab 16/7): "Phần hỏi đáp >> nội dung chưa đúng với file mẫu, AI tự rút
gọn nội dung không đầy đủ". Nên Hỏi-Đáp phải là NGUYÊN VĂN tệp mẫu, sinh bằng máy — không ai gõ / tóm tắt lại bằng tay.
Chỉ làm sạch kỹ thuật, không sửa câu chữ:
  - bỏ dấu ' đứng đầu dòng (Excel thêm khi ô bắt đầu bằng dấu -), bỏ khoảng trắng thừa cuối dòng, \\r;
  - nếu dòng ĐẦU của 1 phần trùng đúng tên cột (vd "Hướng xử lý") thì bỏ dòng đó (giao diện đã in tên cột làm tiêu đề phần).
Nhóm: lấy cột "Nhóm phân loại" ở trang "Danh sách câu hỏi" (khớp theo câu hỏi). Câu tệp chưa gắn nhóm -> để trống, giao diện xếp vào
"Chưa phân nhóm" (KHÔNG tự đoán nhóm thay Bên A).

    python tools/cskh_qa.py "<đường dẫn Câu hỏi CSKH.xlsx>"          -> ghi tools/cau_hoi_cskh.json + thay khối QA trong index.html
    python tools/cskh_qa.py "<…xlsx>" --check                          -> chỉ so, khác thì thoát 1 (dùng trong phép thử)
"""
import json, os, re, sys, unicodedata
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(ROOT, "index.html")
OUT = os.path.join(ROOT, "tools", "cau_hoi_cskh.json")
NL, CR = chr(10), chr(13)
COLS = ["k", "n", "x", "e", "r"]   # khai thác · nguyên nhân · xử lý · kết thúc · nguyên tắc (đúng thứ tự cột tệp)
START, END = "/* QA-CSKH: BAT DAU (sinh bang tools/cskh_qa.py — dung sua tay) */", "/* QA-CSKH: KET THUC */"


def norm_key(s):
    return " ".join(str(s or "").split()).lower()


def clean(s, label):
    # NFC: ô tìm kiếm của app so chữ đã bỏ dấu theo VỊ TRÍ ký tự — chữ dạng tổ hợp (NFD) làm tô sáng lệch chỗ. Không đổi chữ nhìn thấy.
    s = unicodedata.normalize("NFC", str(s or ""))
    lines = [re.sub(r"^(\s*)'", r"\1", ln).rstrip() for ln in s.replace("\r", "").split("\n")]
    while lines and not lines[0].strip(): lines.pop(0)
    while lines and not lines[-1].strip(): lines.pop()
    if lines and norm_key(lines[0]).rstrip(":") == norm_key(label): lines.pop(0)
    while lines and not lines[0].strip(): lines.pop(0)
    return "\n".join(lines)


def read(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    by = {ws.title.strip(): ws for ws in wb.worksheets}
    ds, tl = by.get("Danh sách câu hỏi"), by.get("Trả lời")
    if not ds or not tl: sys.exit("[DUNG] tệp thiếu trang 'Danh sách câu hỏi' / 'Trả lời': " + repr(list(by)))
    group = {}
    for r in ds.iter_rows(min_row=2, values_only=True):
        if r and len(r) > 2 and r[1] and r[2]: group[norm_key(r[1])] = str(r[2]).strip()
    rows = list(tl.iter_rows(values_only=True))
    # hàng tiêu đề không nhất thiết là hàng 1 (tệp 05/12 có hàng trống phía trên) -> tìm hàng có ô đầu "Stt"
    hi = next((i for i, r in enumerate(rows) if r and str(r[0] or "").strip() == "Stt"), None)
    if hi is None: sys.exit("[DUNG] trang 'Trả lời' không có hàng tiêu đề 'Stt'")
    rows = rows[hi:]
    head = [str(c or "").strip() for c in rows[0]]
    want = ["Stt", "Câu hỏi", "Câu hỏi khai thác thông tin ban đầu", "Giải thích nguyên nhân thường gặp", "Hướng xử lý",
            "Kết thúc cuộc tư vấn", "Nguyên tắc cần giữ"]
    if head[:7] != want: sys.exit("[DUNG] trang 'Trả lời' đổi cột — xem lại trước khi sinh: " + repr(head[:7]))
    labels = want[2:]
    out = []
    for r in rows[1:]:
        r = list(r) + [None] * 7
        # giữ xuống dòng: ô câu 1 của tệp là 2 câu hỏi trên 2 dòng — nối bằng dấu cách thành 1 câu dài vô nghĩa
        q = unicodedata.normalize("NFC", NL.join(" ".join(ln.split()) for ln in str(r[1] or "").replace(CR, "").split(NL) if ln.strip()))
        if not q: continue
        it = {"stt": int(float(r[0])) if r[0] not in (None, "") else len(out) + 1, "q": q, "g": group.get(norm_key(r[1]), "")}
        for key, lab, val in zip(COLS, labels, r[2:7]): it[key] = clean(val, lab)
        out.append(it)
    if len(out) < 10: sys.exit(f"[DUNG] chỉ đọc được {len(out)} câu — tệp lạ")
    return out


def js(items):
    body = json.dumps(items, ensure_ascii=False, indent=0, separators=(",", ":"))
    # </script> trong chữ sẽ cắt khối script -> thoát dấu /
    return START + "\nvar QA = " + body.replace("</", "<\\/") + ";\n" + END


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    items = read(sys.argv[1])
    t = open(IDX, encoding="utf-8").read()
    i, j = t.find(START), t.find(END)
    if i < 0 or j < 0: sys.exit("[DUNG] index.html chưa có cặp dấu QA-CSKH")
    new = t[:i] + js(items) + t[j + len(END):]
    if "--check" in sys.argv:
        same = new == t
        print("KHOP tệp mẫu" if same else "LECH tệp mẫu — chạy lại không có --check"); sys.exit(0 if same else 1)
    open(IDX, "w", encoding="utf-8", newline="\n").write(new)
    json.dump(items, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"XONG: {len(items)} câu; nhóm: " + ", ".join(f"{g or '(trống)'}={sum(1 for x in items if x['g'] == g)}" for g in sorted({x['g'] for x in items})))


if __name__ == "__main__":
    main()
