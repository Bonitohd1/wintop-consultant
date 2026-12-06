# -*- coding: utf-8 -*-
"""Phép thử Wintop — các lỗi tìm ra ở đợt RÀ SOÁT TOÀN APP 06/12/2026 (báo cáo isopharma-studio-/docs/app-tu-van/RA_SOAT_APP_WINTOP_0612.md).
Đi qua đường người dùng đi (startScan -> finishConsult, ô Trợ lý, nút Back của trình duyệt), máy chủ GIẢ ghi lại mọi lời gọi:
  N4  sửa nhu cầu / cân nặng SAU khi xem kết quả -> máy chủ nhận LẠI phiên: cùng mã phiên, rev tăng, nội dung mới; không đếm thêm lượt
  N2  hỏi giá trong Trợ lý: trả lời trên máy, KHÔNG gửi câu hỏi lên máy chủ
  N1  máy chủ trả câu chào Baby cho bé 4 tháng -> app tự thêm câu sữa mẹ + bú mẹ hoàn toàn, bỏ thẻ mua Baby
  N3  màn kết quả bé 8 tháng: không ảnh lon / công dụng Baby
  N6  biểu đồ BMI 10–17 tuổi: không toạ độ NaN
  Back lùi 1 bước tư vấn / đóng chi tiết SP; Trình khách: Back đóng ảnh phóng to trước, không còn nút "Lên đơn"
  Đơn gửi hỏng vì máy chủ lỗi: nói đúng "máy chủ đang gặp sự cố", không "Đã đẩy 0/1"; câu Quiz 1 giờ; tên CTKM theo thể lệ
    python tests/test_ra_soat_0612.py               -> phải ĐẠT
    MUT=<kiểu> python tests/test_ra_soat_0612.py    -> phải SAI: luu_1_lan, gia_len_may_chu, khong_chan_u24, anh_lon_u24,
       back_cu, zoom_cu, len_don_pres, dong_bo_cu, quiz_2_gio, be_nang_goi_y
Chặn mọi lời gọi ra ngoài: không ghi gì lên máy chủ thật."""
import functools, http.server, json, os, shutil, socketserver, sys, tempfile, threading
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUT = os.environ.get("MUT", "")
res = []


def check(n, ok, det=""):
    res.append(bool(ok)); print(("OK   " if ok else "FAIL ") + n + ("" if ok else "  " + str(det)[:300]))


d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in (".git", "tests", "node_modules", "test app") or it.startswith("index.backup"): continue
    sp = os.path.join(SRC, it); (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))
idx = os.path.join(d, "index.html"); h = open(idx, encoding="utf-8").read()


def mut(a, b):
    global h
    if a not in h: sys.exit("[DUNG] không cài được kiểu lỗi " + MUT)
    h = h.replace(a, b, 1)


if MUT == "luu_1_lan":
    mut("if(S._saved){ resaveConsult(); return; }", "if(S._saved){ return; }")
elif MUT == "gia_len_may_chu":
    mut("typeof wtHeaders==='function' && !asksPrice(deburr(t));", "typeof wtHeaders==='function';")
elif MUT == "khong_chan_u24":
    mut("function asstGuard(q,ans,sp){", "function asstGuard(q,ans,sp){ return {ans:ans,sp:sp};")
elif MUT == "anh_lon_u24":
    mut("u24=GUEST_HIDE.indexOf(id)>=0;", "u24=false;")
elif MUT == "back_cu":
    mut("function navTrack(){", "function navTrack(){ return;")
elif MUT == "zoom_cu":
    mut('var z=document.getElementById("presZoom"); if(z&&open){', 'var z=null; if(z&&open){')
elif MUT == "len_don_pres":
    mut('cursor:pointer">Tư vấn cho khách</button>', 'cursor:pointer">Tư vấn cho khách</button><button>Lên đơn</button>')
elif MUT == "dong_bo_cu":
    mut('o.err=srvErrText(e); lastErr=o.err; } }).catch', 'o.err=""; lastErr=""; } }).catch')
elif MUT == "be_nang_goi_y":
    mut("if(severe){ /* 06/12/2026: TuVan_2", "if(false){ /* 06/12/2026: TuVan_2")
elif MUT == "quiz_2_gio":
    mut('"Trong vòng 1 giờ."', '"Tối đa 2 giờ."')
elif MUT: sys.exit("[DUNG] MUT lạ: " + MUT)
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"
API = {"sessions": [], "asst": 0, "asst_answer": "Có nhé mẹ, Wintop Baby hỗ trợ miễn dịch, là lựa chọn phù hợp.", "asst_sp": ["baby"],
       "order_status": 500}
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}


def router(r):
    u = r.request.url
    if u.startswith(URL): return r.continue_()
    if "api.wintop.vn" in u:
        if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=CORS)
        if u.endswith("/sessions") and r.request.method == "POST":
            try: API["sessions"] += (json.loads(r.request.post_data or "{}").get("sessions") or [])
            except Exception: pass
            return r.fulfill(status=200, content_type="application/json", headers=CORS, body='{"ok":true}')
        if u.endswith("/assistant"):
            API["asst"] += 1
            return r.fulfill(status=200, content_type="application/json", headers=CORS,
                             body=json.dumps({"ok": True, "answer": API["asst_answer"], "products": API["asst_sp"]}))
        if u.endswith("/orders"):
            return r.fulfill(status=API["order_status"], content_type="application/json", headers=CORS, body='{"detail":"loi gia"}')
        return r.fulfill(status=200, content_type="application/json", headers=CORS, body="{}")
    return r.abort()


def fresh(ctx, errs):
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.route("**/*", router)
    pg.goto(URL); pg.evaluate("()=>{window.startTour=function(){};window.tourStep=function(){};}"); pg.wait_for_timeout(2200)
    pg.evaluate("""()=>{['splash','tourbd','tourpop'].forEach(i=>{var s=document.getElementById(i);if(s)s.remove()});
      S.tab='home';render();window.__t=[];var __o=toast;toast=function(m){__t.push(String(m));__o(m)};window.confirm=function(){return true}}""")
    return pg


RUN = """([obj,gender,m,needs,consent])=>{S.tab='tuvan';S.consent=consent;S.buyer=consent?{name:'Chi Lan',phone:'0912345678',addr:'',rel:'Mẹ'}:{name:'',phone:'',addr:'',rel:''};
 S.user={name:consent?'Bi':'',obj:obj,gender:gender,birth:'',deliv:'',hist:['Không có'],cur:''};S.m=m;S.cls=classify();S.needs=needs;S.step=3;S.scanState=null;S._scanRun=false;render();
 startScan();}"""


def run(pg, obj, gender, m, needs=None, consent=False, fresh_consult=True):
    if fresh_consult: pg.evaluate("newConsult()")
    pg.evaluate(RUN, [obj, gender, m, needs or [], consent])
    pg.wait_for_function("S.scanState==='done'&&S.step===4", timeout=10000); pg.wait_for_timeout(700)


def ask(pg, q):
    pg.evaluate("openAsst()"); pg.wait_for_timeout(250)
    n0 = pg.evaluate("document.getElementById('asstlog').children.length")
    pg.fill("#asstin", q); pg.press("#asstin", "Enter"); pg.wait_for_timeout(2200)
    a = pg.evaluate(f"[...document.getElementById('asstlog').children].slice({n0}).map(e=>e.textContent).join('|')")
    cards = pg.evaluate(f"[...document.getElementById('asstlog').children].slice({n0}).map(e=>e.querySelectorAll('.asst-prod').length).reduce((a,b)=>a+b,0)")
    pg.evaluate("try{closeAsst()}catch(e){}"); pg.wait_for_timeout(600); return a, cards


SME = "Sữa mẹ là thức ăn tốt nhất cho sức khỏe và sự phát triển toàn diện của trẻ nhỏ."

with sync_playwright() as p:
    for eng in ("chromium", "webkit"):
        b = getattr(p, eng).launch()
        ctx = b.new_context(viewport={"width": 390, "height": 800}, is_mobile=eng == "chromium", has_touch=True, timezone_id="Asia/Ho_Chi_Minh",
                            service_workers="block", reduced_motion="reduce")
        ctx.add_init_script("try{localStorage.setItem('wt_seen_guide','1')}catch(e){}")
        errs = []; T = lambda s: f"[{eng}] " + s
        pg = fresh(ctx, errs)

        # ---------- N4: lưu lại phiên sau khi sửa ----------
        API["sessions"].clear()
        tot0 = pg.evaluate("counters().total||0")
        run(pg, "adult", "Nữ", {"age": 40, "w": 45, "h": 160}, ["Tăng cân"], True)
        pg.wait_for_timeout(1200)
        s1 = list(API["sessions"])
        pg.evaluate("()=>{S.m.w=75;S.needs=['Kiểm soát đường huyết'];}")
        run(pg, "adult", "Nữ", {"age": 40, "w": 75, "h": 160}, ["Kiểm soát đường huyết"], True, fresh_consult=False)
        pg.wait_for_timeout(1500)
        s2 = API["sessions"][len(s1):]
        tot1 = pg.evaluate("counters().total||0")
        cid1 = s1[-1]["client_id"] if s1 else None
        last = s2[-1] if s2 else {}
        check(T("N4 lần đầu xem kết quả: gửi 1 phiên về máy chủ"), len(s1) == 1 and cid1, len(s1))
        check(T("N4 sửa xong xem lại: gửi LẠI cùng mã phiên, rev=1, nội dung mới (75 kg)"),
              last.get("client_id") == cid1 and (last.get("payload") or {}).get("rev") == 1 and "75" in json.dumps(last.get("payload")) and json.dumps(last) != json.dumps(s1[-1] if s1 else {}),
              (len(s2), last.get("client_id"), (last.get("payload") or {}).get("rev")))
        check(T("N4 sửa lại KHÔNG đếm thêm lượt tư vấn"), tot1 == tot0 + 1, (tot0, tot1))
        n_before = len(API["sessions"])
        pg.evaluate("()=>{S.step=3;S.scanState=null;S._scanRun=false;render();startScan();}")
        pg.wait_for_function("S.scanState==='done'&&S.step===4", timeout=10000); pg.wait_for_timeout(1200)
        check(T("N4 xem lại mà KHÔNG sửa gì: không gửi thêm"), len(API["sessions"]) == n_before, len(API["sessions"]) - n_before)

        # ---------- N2 / N1: Trợ lý ----------
        pg.evaluate("setTab('home')"); pg.wait_for_timeout(200)
        a0 = API["asst"]
        a, cards = ask(pg, "giá Kao IQ bao nhiêu")
        check(T("N2 hỏi giá: không gửi câu hỏi lên máy chủ"), API["asst"] == a0, API["asst"] - a0)
        check(T("N2 hỏi giá: trả lời 'app không báo giá'"), "không báo giá" in a, a[:200])
        a, cards = ask(pg, "bé 4 tháng uống Wintop Baby được không")
        check(T("N1 bé 4 tháng: máy chủ được hỏi (không phải câu giá)"), API["asst"] == a0 + 1, API["asst"] - a0)
        check(T("N1 bé 4 tháng: câu trả lời có câu 'Sữa mẹ là thức ăn tốt nhất…' + bú mẹ hoàn toàn"),
              SME in a and "bú mẹ hoàn toàn" in a, a[:300])
        check(T("N1 bé 4 tháng: KHÔNG có thẻ mua Wintop Baby"), cards == 0, cards)

        # ---------- N3: màn kết quả bé 8 tháng ----------
        run(pg, "tre_0_12", "Nam", {"months": 8, "w": 8.5, "h": 70, "ng": "do"})
        r = pg.evaluate("""()=>({img:document.querySelectorAll('#view img[src*="products/baby"],#view [style*="products/baby"]').length,
            u24:document.querySelectorAll('#view [data-u24img]').length, txt:document.getElementById('view').textContent})""")
        check(T("N3 bé 8 tháng: không ảnh lon Baby trên màn kết quả, có khung thay thế"), r["img"] == 0 and r["u24"] >= 1, (r["img"], r["u24"]))
        check(T("N3 bé 8 tháng: có câu khuyến cáo sữa mẹ + câu 'theo chỉ dẫn của bác sĩ', không 'trên 06 tháng'"),
              SME in r["txt"] and "theo chỉ dẫn của bác sĩ" in r["txt"] and "trên 06 tháng" not in r["txt"], r["txt"][-300:])

        # ---------- Bé 0–12 tháng suy dinh dưỡng nặng: chỉ khuyên đi khám (TuVan_2 mục C không có SP cho lứa này) ----------
        run(pg, "tre_0_12", "Nữ", {"months": 8, "w": 5.0, "h": 70, "ng": "do"})
        r = pg.evaluate("({sev:!!(S.rec&&S.rec.severe), prods:(S.rec&&S.rec.prods)||null, ord:[...document.querySelectorAll('#view button')].filter(b=>/Lên đơn/.test(b.textContent)).length})")
        check(T("Bé 8 tháng 5 kg (suy dinh dưỡng nặng): không gợi ý sữa, không nút Lên đơn"), r["sev"] and r["prods"] == [] and r["ord"] == 0, r)

        # ---------- N6: BMI 10–17 ----------
        for age in (10, 12.5, 16):
            run(pg, "tre_1_10", "Nam", {"age": age, "w": 40, "h": 150, "ng": "do"})
            bad = pg.evaluate("[...document.querySelectorAll('svg polygon,svg polyline,svg path')].filter(e=>/NaN|undefined/.test((e.getAttribute('points')||'')+(e.getAttribute('d')||''))).length")
            check(T(f"N6 {age} tuổi: biểu đồ không có toạ độ NaN"), bad == 0, bad)

        # ---------- Back ----------
        pg.evaluate("setTab('home')"); pg.wait_for_timeout(150)
        pg.evaluate("""()=>{newConsult();setTab('tuvan');S.consent=false;S.user={name:'',obj:'adult',gender:'Nữ',birth:'',deliv:'',hist:['Không có'],cur:''};next1();}""")
        pg.wait_for_timeout(300)
        st0 = pg.evaluate("[S.tab,S.step]")
        pg.go_back(); pg.wait_for_timeout(700)
        st1 = pg.evaluate("[S.tab,S.step]")
        check(T("Back ở bước 2 tư vấn: lùi về bước 1 (không về Trang chủ)"), st0 == ["tuvan", 2] and st1 == ["tuvan", 1], (st0, st1))
        pg.go_back(); pg.wait_for_timeout(700)
        check(T("Back tiếp ở bước 1: về Trang chủ"), pg.evaluate("S.tab") == "home", pg.evaluate("[S.tab,S.step]"))
        pg.evaluate("setTab('sanpham')"); pg.wait_for_timeout(200)
        pg.evaluate("()=>{S.openProd='suregold';render();}"); pg.wait_for_timeout(200)
        pg.go_back(); pg.wait_for_timeout(700)
        sp1 = pg.evaluate("[S.tab,S.openProd]")
        check(T("Back ở chi tiết SP: về danh mục SP"), sp1 == ["sanpham", None], sp1)
        pg.go_back(); pg.wait_for_timeout(700)
        check(T("Back tiếp ở danh mục: về Trang chủ"), pg.evaluate("S.tab") == "home", pg.evaluate("S.tab"))

        # ---------- Trình khách ----------
        pg.evaluate("openPresent()"); pg.wait_for_timeout(500)
        pg.evaluate("presProd('suregold')"); pg.wait_for_timeout(300)
        txt = pg.evaluate("document.getElementById('ovl').textContent")
        check(T("Trình khách chi tiết SP: không có nút 'Lên đơn'"), "Lên đơn" not in txt, txt[-200:])
        pg.evaluate("presImgZoom('assets/products/suregold.png')"); pg.wait_for_timeout(300)
        pg.go_back(); pg.wait_for_timeout(700)
        z = pg.evaluate("[!!document.getElementById('presZoom'), document.getElementById('ovl').innerHTML.length>0]")
        check(T("Trình khách: Back đóng ẢNH PHÓNG TO trước, Trình khách vẫn mở"), z == [False, True], z)
        pg.go_back(); pg.wait_for_timeout(700)
        z = pg.evaluate("[!!document.getElementById('presZoom'), document.getElementById('ovl').innerHTML.length>0]")
        check(T("Trình khách: Back lần 2 đóng Trình khách, không ảnh nào còn đè màn"), z == [False, False], z)

        # ---------- Đơn gửi hỏng vì máy chủ lỗi ----------
        pg.evaluate("""()=>{lsSet(OQ_KEY,[]);queueOrder({sku:'suregold',name:'Wintop Sure Gold',qty:1,at:Date.now()});window.__t=[];flushOrders(false);}""")
        pg.wait_for_timeout(1500)
        tt = pg.evaluate("__t.join(' | ')")
        check(T("Đơn gửi hỏng (máy chủ 500): nói 'máy chủ đang gặp sự cố', 'CHƯA gửi được', không 'Đã đẩy 0/1', không chữ máy chủ thô"),
              "máy chủ đang gặp sự cố" in tt and "CHƯA gửi được" in tt and "Đã đẩy 0" not in tt and "loi gia" not in tt, tt)

        # ---------- Câu chữ ----------
        q = pg.evaluate("JSON.stringify(QUIZ)")
        check(T("Quiz: sữa pha để nhiệt độ phòng — đáp án 1 giờ (khớp nhãn), không '2 giờ'"), "Trong vòng 1 giờ." in q and "Tối đa 2 giờ" not in q)
        pr = pg.evaluate("JSON.stringify(PROMO)")
        check(T("Tên CTKM theo thể lệ ('Mua sữa ngay – Nhận quà liền tay'), không còn 'Mua Wintop Trúng Vàng' / tên người trúng bịa"),
              "Mua sữa ngay – Nhận quà liền tay" in pr and "Trúng Vàng" not in pr and "winners" not in pr, pr[:200])
        check(T("không lỗi mã trang"), not errs, errs[:3])
        b.close()

srv.shutdown()
print(f"      TỔNG {sum(res)} / {len(res)}")
if not all(res):
    print(f"      KẾT QUẢ: SAI {len(res) - sum(res)} phép"); sys.exit(1)
print("      KẾT QUẢ: ĐẠT")
