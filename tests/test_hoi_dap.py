# -*- coding: utf-8 -*-
"""Phép thử Wintop 06/12/2026: tab Hỏi-Đáp = NGUYÊN VĂN tệp "Câu hỏi CSKH" của Isopharma (28 câu × 5 phần).
Góp ý Bên A (Sheet "Nội dung sản phẩm", tab 16/7): "Phần hỏi đáp >> nội dung chưa đúng với file mẫu, AI tự rút gọn nội dung không đầy đủ".
Kiểm bằng trình duyệt thật (Chromium + WebKit, 390 px và 320 px), so chữ HIỂN THỊ với tools/cau_hoi_cskh.json (sinh từ tệp bằng
tools/cskh_qa.py — script đó tự so với tệp Excel bằng --check):
  - đủ 28 câu, mở từng câu: 5 phần đúng thứ tự, đúng tên cột của tệp, chữ trùng TỪNG KÝ TỰ; phần trống không vẽ khung rỗng
  - nhóm lọc đúng số (theo tệp), tìm "nắp phồng" ra đúng câu, tô MỌI chỗ khớp, khớp ở thân thì báo "Có trong: …"
  - không còn "Diabet"; nút / chip ≥ 44 px; không tràn ngang; trợ lý trả "Hướng xử lý" nguyên văn; không lỗi mã trang
    python tests/test_hoi_dap.py              -> phải ĐẠT
    MUT=<kiểu> python tests/test_hoi_dap.py   -> phải SAI: rut_gon (cắt nửa phần Hướng xử lý), bo_nguyen_tac (không vẽ phần 5),
                                                  to_dau (chỉ tô chỗ khớp đầu), cu (khôi phục 13 câu AI rút gọn có Diabet)
Chặn mọi lời gọi ra ngoài: không ghi gì lên máy chủ thật."""
import functools, http.server, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUT = os.environ.get("MUT", "")
DATA = json.load(open(os.path.join(SRC, "tools", "cau_hoi_cskh.json"), encoding="utf-8"))
SEC = [("k", "Câu hỏi khai thác thông tin ban đầu"), ("n", "Giải thích nguyên nhân thường gặp"), ("x", "Hướng xử lý"),
       ("e", "Kết thúc cuộc tư vấn"), ("r", "Nguyên tắc cần giữ")]
GRP = {"FAQ-QLT": "Chất lượng và hiện tượng bất thường", "FAQ-NUT": "Tư vấn dinh dưỡng và bệnh lý", "": "Chưa phân nhóm"}

d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in (".git", "tests", "node_modules", "test app") or it.startswith("index.backup"): continue
    sp = os.path.join(SRC, it); (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))
idx = os.path.join(d, "index.html"); h = open(idx, encoding="utf-8").read()


def mut(a, b):
    global h
    if a not in h: sys.exit("[DUNG] không cài được kiểu lỗi " + MUT)
    h = h.replace(a, b, 1)


if MUT == "rut_gon":
    mut('<div class="qa-t">\'+hl(x[s[0]])+\'</div>', '<div class="qa-t">\'+hl(s[0]==="x"?x[s[0]].slice(0,Math.ceil(x[s[0]].length/2)):x[s[0]])+\'</div>')
elif MUT == "bo_nguyen_tac":
    mut('return x[s[0]]?\'<div class="qa-sec', 'return x[s[0]]&&s[0]!=="r"?\'<div class="qa-sec')
elif MUT == "to_dau":
    mut('while((i=d.indexOf(t,p))>=0){', 'if((i=d.indexOf(t,p))>=0){')
elif MUT == "cu":
    old = subprocess.run(["git", "show", "bb572b3:index.html"], cwd=SRC, capture_output=True, text=True, encoding="utf-8").stdout
    h = old
elif MUT: sys.exit("[DUNG] MUT lạ: " + MUT)
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"
res = []


def check(n, ok, det=""):
    res.append(bool(ok)); print(("OK   " if ok else "FAIL ") + n + ("" if ok else "  " + str(det)[:300]))


def open_qa(pg):
    pg.evaluate("S.qaTerm='';S.qaGrp='all';S.qaOpen=-1;setTab('hoidap')"); pg.wait_for_timeout(400)


with sync_playwright() as p:
    for eng, w in (("chromium", 390), ("webkit", 390), ("chromium", 320)):
        b = getattr(p, eng).launch()
        ctx = b.new_context(viewport={"width": w, "height": 760}, is_mobile=eng == "chromium", has_touch=True)
        errs = []; pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(URL) else r.abort())
        pg.goto(URL); pg.wait_for_timeout(2500)
        T = lambda s: f"[{eng} {w}] " + s
        open_qa(pg)
        qs = pg.evaluate("[...document.querySelectorAll('#qalist .qa-q > span')].map(b=>b.textContent.replace(/^\\d+/,''))")
        check(T(f"đủ {len(DATA)} câu, đúng thứ tự tệp"), qs == [x["q"] for x in DATA], (len(qs), qs[:2]))
        check(T('không còn "Diabet" trong Hỏi-Đáp'), "diabet" not in pg.evaluate("document.getElementById('view').textContent").lower())
        if eng == "chromium" and w == 390:
            # mở TỪNG câu, so 5 phần với nguyên văn
            bad = []
            for i, x in enumerate(DATA):
                pg.evaluate(f"S.qaOpen={i};qaOnly()")
                got = pg.evaluate("[...document.querySelectorAll('.qa-item.on .qa-sec')].map(s=>[s.querySelector('.qa-h').textContent,s.querySelector('.qa-t').textContent,s.classList.contains('rule')])")
                want = [[f"{k + 1}. {lab}", x[key], key == "r"] for k, (key, lab) in enumerate(SEC) if x[key]]
                if got != want: bad.append((x["stt"], [g[0] for g in got], next(((g[1][:60], wv[1][:60]) for g, wv in zip(got, want) if g != wv), None)))
            check(T("mở từng câu: 5 phần đúng thứ tự, đúng tên cột, chữ trùng từng ký tự (phần trống không vẽ)"), not bad, bad[:3])
            tot = sum(len(x[k]) for x in DATA for k, _ in SEC)
            check(T(f"tổng chữ hiển thị = tổng chữ tệp ({tot} ký tự)"), not bad and tot > 60000, tot)
            # nhóm
            chips = pg.evaluate("[...document.querySelectorAll('.qa-chip')].map(c=>c.textContent.trim())")
            wantc = [f"Tất cả {len(DATA)}"] + [f"{GRP[g]} {sum(1 for x in DATA if x['g'] == g)}" for g in GRP if any(x["g"] == g for x in DATA)]
            check(T("chip nhóm đúng tên + số theo tệp"), chips == wantc, chips)
            # bản cũ không có chip -> báo SAI rõ ràng thay vì đứng chờ 30 giây rồi văng lỗi
            if pg.locator(".qa-chip", has_text="Chất lượng").count(): pg.locator(".qa-chip", has_text="Chất lượng").click(); pg.wait_for_timeout(200)
            n = pg.evaluate("document.querySelectorAll('#qalist .qa-q').length")
            check(T("bấm chip 'Chất lượng…' chỉ còn câu nhóm đó"), n == sum(1 for x in DATA if x["g"] == "FAQ-QLT"), n)
            # tìm
            open_qa(pg); pg.fill("#qa", "nắp phồng"); pg.wait_for_timeout(300)
            qs2 = pg.evaluate("[...document.querySelectorAll('#qalist .qa-q')].map(b=>b.textContent)")
            check(T("tìm 'nắp phồng' ra câu 'Tại sao nắp hộp sữa bột bị phồng'"), any("nắp hộp sữa bột bị phồng" in s for s in qs2), qs2[:3])
            check(T("ô tìm giữ con trỏ khi gõ"), pg.evaluate("document.activeElement&&document.activeElement.id==='qa'"))
            pg.fill("#qa", "seal"); pg.wait_for_timeout(300)
            hit = pg.evaluate("[...document.querySelectorAll('.qa-hit')].map(e=>e.textContent)")
            check(T("khớp ở thân câu trả lời -> báo 'Có trong: <phần>'"), hit and all(h.startswith("Có trong: ") for h in hit), hit[:2])
            pg.fill("#qa", "bác sĩ"); pg.wait_for_timeout(300)
            k = next(i for i, x in enumerate(DATA) if sum(x[s].lower().count("bác sĩ") for s, _ in SEC) >= 3)
            pg.evaluate(f"S.qaOpen={k};qaOnly()"); pg.wait_for_timeout(200)
            marks = pg.evaluate("document.querySelectorAll('.qa-item.on .qa-a mark').length")
            want_m = sum(x.lower().count("bác sĩ") for x in [DATA[k][s] for s, _ in SEC])
            check(T(f"tô MỌI chỗ khớp 'bác sĩ' trong câu {DATA[k]['stt']} ({want_m} chỗ)"), marks == want_m, marks)
            pg.fill("#qa", "zzkhongcocauzz"); pg.wait_for_timeout(300)
            check(T("không khớp -> câu báo 'Không tìm thấy' (không phải danh sách rỗng câm)"), "Không tìm thấy" in pg.evaluate("document.getElementById('qalist').textContent"))
            # trợ lý
            a = pg.evaluate("asstAnswer('tại sao nắp hộp sữa bột bị phồng')")
            x3 = next(x for x in DATA if "nắp hộp sữa bột bị phồng" in x["q"])
            check(T("trợ lý: trả 'Hướng xử lý' nguyên văn + mời mở Hỏi-Đáp"), x3["x"] in a and "Hỏi-Đáp" in a, a[:120])
        # vùng chạm + tràn ngang (mở 1 câu dài)
        open_qa(pg); pg.evaluate("S.qaOpen=12;qaOnly()"); pg.wait_for_timeout(300)
        small = pg.evaluate("[...document.querySelectorAll('.qa-chip,#qalist .qa-q')].filter(e=>e.getBoundingClientRect().height<44).length")
        check(T("chip nhóm + dòng câu hỏi cao ≥ 44 px"), small == 0, small)
        check(T("chip nhóm nằm 1 hàng (cuộn ngang trong khung, không đẩy danh sách xuống 4 dòng)"),
              pg.evaluate("new Set([...document.querySelectorAll('.qa-chip')].map(c=>Math.round(c.getBoundingClientRect().top))).size") == 1)
        check(T("không tràn ngang"), pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), pg.evaluate("document.documentElement.scrollWidth"))
        check(T("bàn phím: dòng câu hỏi là nút (aria-expanded)"), pg.evaluate("document.querySelector('.qa-item.on .qa-q').getAttribute('aria-expanded')") == "true")
        errs[:] = [e for e in errs if 'Response served by service worker is an error' not in e]   # harness chặn mạng ngoài -> SW trả lỗi (như các phép thử khác)
        check(T("không lỗi mã trang"), not errs, errs[:2])
        if eng == "chromium" and w == 390:
            os.makedirs(os.path.join(SRC, "tests", "_anh"), exist_ok=True)
            pg.evaluate("S.qaOpen=2;qaOnly()"); pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(SRC, "tests", "_anh", f"hoi_dap{'_' + MUT if MUT else ''}.png"), full_page=False)
        b.close()

srv.shutdown(); shutil.rmtree(d, ignore_errors=True)
n = res.count(False)
print(f"TỔNG {len(res) - n} / {len(res)}")   # quy ước của tests/chay_het.py
print("KẾT QUẢ:", "ĐẠT HẾT" if not n else f"SAI {n} phép")
sys.exit(1 if n else 0)
