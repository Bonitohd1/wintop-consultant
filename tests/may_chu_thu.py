# -*- coding: utf-8 -*-
"""Máy chủ THỬ cho App Sale Wintop — bấm tay trên trình duyệt mà KHÔNG ghi vào api.wintop.vn thật.

    python tests/may_chu_thu.py            -> http://127.0.0.1:5511
    python tests/may_chu_thu.py 5600       -> cổng khác

Vì sao cần: index.html ghi cứng WINTOP_API = api.wintop.vn + khoá chung -> mở bản gốc rồi bấm "xong tư vấn" là tạo phiên GIẢ
trong hệ thống đang chạy (CLAUDE.md Studio 3.8). Máy chủ này phục vụ đúng thư mục kho, nhưng trang chính đổi WINTOP_API về cổng
chết 127.0.0.1:9 (mọi lời gọi máy chủ hỏng ngay -> app tự xếp hàng chờ, không gửi đi đâu) và bỏ đăng ký service worker (không giữ
bản cũ). Không thay được 2 chỗ đó (index.html đổi cách viết) -> DỪNG, không phục vụ bản có thể ghi thật.
Chỉ nghe 127.0.0.1: điện thoại thật KHÔNG vào được máy chủ này — thử điện thoại thật chỉ sau khi bản đã đẩy lên tuvan.wintop.vn."""
import http.server, os, sys

sys.stdout.reconfigure(encoding="utf-8")   # cửa sổ lệnh Windows (cp1252) từng làm máy chủ thử chết ngay lúc in dòng chào

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 5511
API_REAL = 'WINTOP_API="https://api.wintop.vn/api/wintop"'
API_DEAD = 'WINTOP_API="http://127.0.0.1:9/api/wintop"'
SW_REG = 'serviceWorker.register("sw.js")'


def page():
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    if html.count(API_REAL) != 1 or html.count(SW_REG) != 1:
        raise SystemExit("[DUNG] index.html không còn đúng chỗ WINTOP_API / đăng ký service worker như máy chủ thử biết "
                         "-> KHÔNG phục vụ (bấm thử có thể ghi vào api.wintop.vn thật). Sửa tests/may_chu_thu.py trước.")
    html = html.replace(API_REAL, API_DEAD).replace(SW_REG, "serviceWorker.getRegistrations()")
    if "api.wintop.vn" in html:
        raise SystemExit("[DUNG] index.html còn nhắc api.wintop.vn ngoài WINTOP_API -> kiểm lại trước khi thử.")
    return html.encode("utf-8")


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path.split("?")[0] in ("/", "/index.html"):
            b = page()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
            return
        return super().do_GET()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    page()   # kiểm ngay lúc khởi động, không đợi lần mở trang đầu
    print(f"App Sale THỬ (không ghi máy chủ thật): http://127.0.0.1:{PORT}/  — Ctrl+C để dừng")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
