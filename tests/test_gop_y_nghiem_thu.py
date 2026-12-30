# -*- coding: utf-8 -*-
"""Phép thử Wintop — nhóm 1 việc nhỏ từ tệp góp ý nghiệm thu "gop-y-nang-cap-app-wintop-ban-tong-quan.docx" (12/2026).
Đi qua GIAO DIỆN thật (bấm nút, gõ ô, mở tab), đọc kết quả trên màn / trong giỏ / trong chuông:
  F01 linh vật nổi ẩn ở màn tư vấn + đơn hàng; linh vật trên thanh đầu là nút ≥ 44 px mở trợ lý; trang chủ (30/12/2026) linh vật ở khối đầu, không nổi
  F04 "Lên đơn ngay" (kết quả) và "Lên đơn" (thẻ SP) cùng số lượng; mang tên + SĐT khách sang đơn; bấm lại không nhân đôi
  F05 lời chào vào chuông tối đa 1 lần / ngày; bong bóng không hiện ở màn tư vấn / đơn; tối đa 1 lần / 5 phút
  F14 tiền sử lọc theo đối tượng; đổi đối tượng thì bỏ mục không hợp (không trôi "Tiền sản giật" sang hồ sơ bé)
  F15 cân bé sát ngưỡng: số cân và ngưỡng không còn hiện trùng nhau khi kết quả báo ngoài ngưỡng
  F17 câu bảo mật ở Tài khoản nói đúng phần nào mã hoá
  F18 hộp xác nhận đơn nói theo trạng thái thật: mất mạng / chưa gắn NPP / đã gắn NPP
  F20 lưới Cảm nhận khách hàng dùng ảnh nhỏ WebP (tổng < 0,4 MB), chạm vẫn mở ảnh gốc
  F21 tài liệu chưa có link không hiện; bài nghe trống thật thì ẩn khối, LỖI tải vẫn báo lỗi
  F22 SĐT sai nói đúng chỗ sai (đầu số 03/05/07/08/09), hiện ngay dưới ô
  F02 (anh Đức chốt 06/12) app KHÔNG công khai giá: Trợ lý không nêu giá, hỏi giá -> 'giá theo NPP / điểm bán'; các màn chính không lộ số giá
    python tests/test_gop_y_nghiem_thu.py              -> phải ĐẠT
    MUT=<kiểu> python tests/test_gop_y_nghiem_thu.py   -> phải SAI: fab_hien, don_le (luồng đơn cũ), chao_day (chuông 9 phút),
       bong_tv (bong bóng ở màn tư vấn), hist_chung (1 danh sách tiền sử), so_trung (ngưỡng 1 chữ số), bao_mat_cu, dong_bo_cu,
       anh_goc (lưới ảnh 800px), link_cho, sdt_cu (câu SĐT cũ), gia_cu (Trợ lý nêu giá), hoi_gia (hỏi giá không được trả lời)
Chặn mọi lời gọi ra ngoài (bài nghe trả bằng máy chủ giả): không ghi gì lên máy chủ thật."""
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


B = chr(92)
if MUT == "fab_hien":
    mut(" body.fab-an #fab{ display:none; }", "")
elif MUT == "don_le":   # luồng cũ: mỗi SP 1 hộp, không mang người mua
    mut("cartEnsure(id,recQty(id,i===0)); n++;", "cartAdd(id,1); n++;"); mut("n++; } }); buyerToOrder();", "n++; } });")
elif MUT == "chao_day":
    mut("if(lsGet('wt_greet_day','')===day)return;", "if(Date.now()-lsGet('wt_greet_at',0)<9*60000)return;")
elif MUT == "bong_tv":
    mut("var FAB_QUIET=['tuvan','makeorder','hoidap']", "var FAB_QUIET=['hoidap']")
elif MUT == "hist_chung":
    mut("function histFor(o){ return HISTS.filter(", "function histFor(o){ return HISTS; return HISTS.filter(")
elif MUT == "so_trung":
    mut(' for(var d=1;d<=3;d++){', ' return 1; for(var d=1;d<=3;d++){')
elif MUT == "so_hai":   # bản vá đầu (chỉ tăng lên 2 chữ số) — WebKit bắt được ca 7.74 / 7.742
    mut(' for(var d=1;d<=3;d++){', ' for(var d=1;d<=2;d++){'); mut('return d; } return 3; }', 'return d; } return 2; }')
elif MUT == "bao_mat_cu":
    mut("Phiên tư vấn lưu trên máy được <b>mã hoá</b>, chỉ quản trị mở được. Hồ sơ bé và đơn chờ gửi lưu dạng thường trên máy này — không cho người khác dùng chung máy.",
        "Thông tin khách được <b>mã hoá &amp; bảo mật</b> an toàn trên máy.")
elif MUT == "dong_bo_cu":
    mut("'+esc(orderSyncNote())+'", "Đơn được ghi nhận & trừ tồn tại điểm bán, đang đồng bộ về hệ thống khi có mạng.")
elif MUT == "anh_goc":
    mut("src=\"assets/feedback/nho/fb'+i+'.webp\"", "src=\"assets/feedback/fb'+i+'.jpg\"")
elif MUT == "link_cho":
    mut("var shown=g.items.filter(function(it){ return (it.url&&it.url!==\"\")||it.sum; });", "var shown=g.items;")
    mut(": '';\n      var _hd=", ": '<span class=\"pill\">Chờ cập nhật link</span>';\n      var _hd=")
elif MUT == "sdt_cu":
    mut('w="đầu số phải là 03, 05, 07, 08 hoặc 09 (số di động).";', 'w="cần 10 số, bắt đầu bằng 0.";')
elif MUT == "gia_cu":   # Trợ lý đáp "Giá tham khảo …/lon" như trước 06/12
    mut("+'"+chr(92)+"n👉 Mở tab Sản phẩm để xem thành phần", "+(EXTRA[prod.id]&&EXTRA[prod.id].price?('"+chr(92)+"n💰 Giá tham khảo: '+fmtk(EXTRA[prod.id].price)+'/lon'):'')+'"+chr(92)+"n👉 Mở tab Sản phẩm để xem thành phần")
elif MUT == "hoi_gia":   # bỏ câu trả lời "app không báo giá"
    mut("  if(asksPrice(d))", "  if(false)")
elif MUT: sys.exit("[DUNG] MUT lạ: " + MUT)
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"
TRAIN = {"mode": "empty"}
IMG_BYTES = {}


def router(r):
    u = r.request.url
    if u.startswith(URL):
        return r.continue_()
    if "/training-audio" in u:   # máy chủ giả cho bài nghe đào tạo
        if TRAIN["mode"] == "err": return r.fulfill(status=500, body="loi")
        return r.fulfill(status=200, content_type="application/json", body=json.dumps({"items": []}))
    return r.abort()


def fresh(ctx, errs, w=390):
    pg = ctx.new_page(); pg.set_viewport_size({"width": w, "height": 800})
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.on("response", lambda resp: IMG_BYTES.__setitem__(resp.url, len(resp.body() or b"")) if "/assets/feedback/" in resp.url else None)
    pg.route("**/*", router)
    pg.goto(URL); pg.evaluate("()=>{window.startTour=function(){};window.tourStep=function(){};}"); pg.wait_for_timeout(2200)
    pg.evaluate("['splash','tourbd','tourpop'].forEach(i=>{var s=document.getElementById(i);if(s)s.remove()})")
    return pg


def shown(pg, sel):
    return pg.evaluate(f"(()=>{{var e=document.querySelector('{sel}');if(!e)return false;var s=getComputedStyle(e);var r=e.getBoundingClientRect();return s.display!=='none'&&s.visibility!=='hidden'&&r.width>0&&r.height>0}})()")


with sync_playwright() as p:
    for eng in ("chromium", "webkit"):
        b = getattr(p, eng).launch()
        ctx = b.new_context(viewport={"width": 390, "height": 800}, is_mobile=eng == "chromium", has_touch=True, timezone_id="Asia/Ho_Chi_Minh",
                            service_workers="block")   # SW tự gọi mạng NGOÀI page.route -> chặn để mọi lời gọi qua máy chủ giả
        ctx.add_init_script("try{localStorage.setItem('wt_seen_guide','1')}catch(e){}")
        errs = []; T = lambda s: f"[{eng}] " + s
        pg = fresh(ctx, errs)

        # ---------- F01 ----------
        pg.evaluate("setTab('home')"); pg.wait_for_timeout(200)
        check(T("F01 trang chủ (từ 30/12/2026): linh vật nằm trong khối đầu, bản nổi ẩn để không che lối tắt"), shown(pg, ".home-av") and not shown(pg, "#fab"))
        pg.evaluate("setTab('sanpham')"); pg.wait_for_timeout(200); check(T("F01 màn Sản phẩm: vẫn có linh vật nổi"), shown(pg, "#fab"))
        for tab in ("tuvan", "makeorder"):
            pg.evaluate(f"setTab('{tab}')"); pg.wait_for_timeout(200)
            check(T(f"F01 màn {tab}: linh vật nổi ẩn (không che nút / ô nhập)"), not shown(pg, "#fab"))
        tm = pg.evaluate("(()=>{var e=document.getElementById('topmascot');var r=e.getBoundingClientRect();return [e.tagName,Math.round(r.width),Math.round(r.height),e.getAttribute('aria-label')]})()")
        check(T("F01 linh vật thanh đầu là NÚT ≥ 44 px có nhãn"), tm[0] == "BUTTON" and tm[1] >= 44 and tm[2] >= 44 and tm[3], tm)
        pg.click("#topmascot"); pg.wait_for_timeout(400)
        check(T("F01 bấm linh vật thanh đầu -> mở trợ lý"), pg.evaluate("typeof asstOpen!=='undefined'&&!!asstOpen"))
        pg.evaluate("try{closeAsst()}catch(e){}"); pg.wait_for_timeout(450)

        # ---------- F05 ----------
        pg.evaluate("()=>{lsSet('wt_greet_day','');lsSet('wt_greet_at',0);localStorage.removeItem(NOTIF_KEY)}")
        n0 = pg.evaluate("dynNotifs().length")
        pg.evaluate("greetNotif()"); n1 = pg.evaluate("dynNotifs().length")
        pg.evaluate("lsSet('wt_greet_at',Date.now()-10*60000);greetNotif()"); n2 = pg.evaluate("dynNotifs().length")
        check(T("F05 lời chào vào chuông 1 lần / ngày (gọi lại sau 10 phút không thêm)"), n1 == n0 + 1 and n2 == n1, (n0, n1, n2))
        for tab in ("tuvan", "makeorder"):
            pg.evaluate(f"setTab('{tab}');fabHiAt=0;fabHi()"); pg.wait_for_timeout(150)
            check(T(f"F05 màn {tab}: không bật bong bóng chào"), not pg.evaluate("document.getElementById('fabhi').classList.contains('show')"))
        pg.evaluate("setTab('home');fabHiAt=0;fabHi()"); pg.wait_for_timeout(150)
        s1 = pg.evaluate("document.getElementById('fabhi').classList.contains('show')")
        pg.evaluate("document.getElementById('fabhi').classList.remove('show');fabHi()"); pg.wait_for_timeout(150)
        s2 = pg.evaluate("document.getElementById('fabhi').classList.contains('show')")
        check(T("F05 trang chủ: bong bóng hiện, gọi lại ngay thì KHÔNG hiện lần 2 (≤ 1 lần / 5 phút)"), s1 and not s2, (s1, s2))

        # ---------- F04 ----------
        pg.evaluate("""()=>{S.cart={};S.orderBuyer=null;S.user={name:'',obj:'adult',gender:'Nam',birth:'',deliv:'',hist:['Không có'],cur:''};
          S.buyer={name:'Chi Lan',phone:'0912345678',addr:'',rel:''};S.consent=true;S.m={w:42,h:165};S.needs=['Phục hồi sau ốm/phẫu thuật'];
          S.cls=classify();S.rec=buildRec();S.step=4;S.tab='tuvan';S.scanState='done';render()}""")
        pg.wait_for_timeout(300)
        prods = pg.evaluate("S.rec.prods")
        want = pg.evaluate("S.rec.prods.map(function(id,i){return i===0?((EXTRA[id]||{}).pm||1):1})")
        if len(prods) >= 2:
            pg.click("button[onclick='orderFromRec()']"); pg.wait_for_timeout(300)
            got = pg.evaluate("S.rec.prods.map(function(id){return (S.cart||{})[id]||0})")
            check(T("F04 'Lên đơn ngay': SP chính = số dùng 1 tháng, SP kèm = 1"), got == want, (prods, got, want))
            ob = pg.evaluate("S.orderBuyer||{}")
            check(T("F04 'Lên đơn ngay': mang tên + SĐT khách sang đơn"), ob.get("name") == "Chi Lan" and ob.get("phone") == "0912345678", ob)
            pg.evaluate("setTab('tuvan')"); pg.wait_for_timeout(200); pg.click("button[onclick='orderFromRec()']"); pg.wait_for_timeout(300)
            got2 = pg.evaluate("S.rec.prods.map(function(id){return (S.cart||{})[id]||0})")
            check(T("F04 bấm 'Lên đơn ngay' lần 2: KHÔNG nhân đôi số lượng"), got2 == want, got2)
            pg.evaluate("S.cart={};S.orderBuyer=null;setTab('tuvan')"); pg.wait_for_timeout(200)
            pg.click(f"button[onclick=\"orderProduct('{prods[0]}')\"]"); pg.wait_for_timeout(300)
            got3 = pg.evaluate(f"(S.cart||{{}})['{prods[0]}']||0")
            ob3 = pg.evaluate("S.orderBuyer||{}")
            check(T("F04 'Lên đơn' trên thẻ SP chính = CÙNG số lượng với 'Lên đơn ngay' + mang người mua"), got3 == want[0] and ob3.get("phone") == "0912345678", (got3, want[0], ob3))
        else:
            check(T("F04 cần ca có ≥ 2 SP gợi ý để thử"), False, prods)

        # ---------- F14 ----------
        pg.evaluate("newConsult();S.consent=false;S.user.obj='tre_0_12';S.user.gender='Nam';setTab('tuvan');render()"); pg.wait_for_timeout(250)
        labs = pg.evaluate("[...document.querySelectorAll('.chk')].map(e=>e.textContent.trim())")
        bad = [x for x in ("Tiền sản giật", "Loãng xương", "Đang dùng thuốc kháng đông") if x in labs]
        check(T("F14 trẻ 0–12 tháng: không hiện Tiền sản giật / Loãng xương / thuốc kháng đông"), labs and not bad, (bad, labs[:4]))
        pg.evaluate("S.user.obj='pregnant';render()"); pg.wait_for_timeout(200)
        check(T("F14 mẹ bầu: có 'Tiền sản giật'"), "Tiền sản giật" in pg.evaluate("[...document.querySelectorAll('.chk')].map(e=>e.textContent.trim())"))
        pg.evaluate("toggleHist('Tiền sản giật')"); pg.wait_for_timeout(150)
        pg.evaluate("S.user.obj='tre_1_10';render()"); pg.wait_for_timeout(200)
        check(T("F14 đổi mẹ bầu -> bé: 'Tiền sản giật' đã chọn bị bỏ khỏi hồ sơ"), "Tiền sản giật" not in pg.evaluate("S.user.hist"), pg.evaluate("S.user.hist"))

        # ---------- F15 ----------
        case = pg.evaluate("""()=>{S.user.gender='Nam';for(var m=12;m<60;m++){ var lo=childWCls(m,10).lo; var w=Math.floor(lo*100)/100;
            if(w<lo&&w.toFixed(1)===lo.toFixed(1)){ return {m:m,w:w,lo:lo}; } } return null;}""")
        if case:
            pg.evaluate(f"""()=>{{S.user={{name:'Bo',obj:'tre_1_10',gender:'Nam',birth:'',deliv:'',hist:['Không có'],cur:''}};S.consent=false;
                S.cls=childWCls({case['m']},{case['w']});S.rec=buildRec();S.step=4;S.tab='tuvan';S.scanState='done';render()}}""")
            pg.wait_for_timeout(300)
            card = pg.evaluate("(()=>{var c=[...document.querySelectorAll('#view .card')].find(e=>/Ngưỡng chuẩn/.test(e.textContent));if(!c)return null;var big=c.querySelector('div[style*=\"font-size:26px\"]');return [big?big.textContent:'',(c.textContent.match(/Ngưỡng chuẩn: ([0-9.]+)/)||[])[1]||'',S.cls.status]})()")
            check(T(f"F15 cân {case['w']} kg sát ngưỡng {case['lo']:.3f}: số cân KHÁC số mép ngưỡng trên màn (không 'trong ngưỡng mà báo thấp')"),
                  card and card[0] and card[1] and card[0] != card[1] and card[2] == "low", card)
        else:
            check(T("F15 tìm được ca sát ngưỡng để thử"), False)
        # quét MỌI tháng 0–59 × 2 giới × cân sát mép dưới / trên (1 g, 10 g): số cân hiện ra không được trùng số mép ngưỡng
        clash = pg.evaluate("""()=>{var bad=[];['Nam','Nữ'].forEach(function(g){S.user.gender=g;for(var m=0;m<60;m++){var c0=childWCls(m,10);
            [c0.lo-0.001,c0.lo-0.01,c0.lo-0.004,c0.hi+0.001,c0.hi+0.01,c0.hi+0.004].forEach(function(w){w=Math.round(w*1000)/1000;var c=childWCls(m,w);
              if(c.val===c.lo||c.val===c.hi)return;var d=kgDigits(c),v=c.val.toFixed(d);if(v===c.lo.toFixed(d)||v===c.hi.toFixed(d))bad.push([g,m,w]);});}});return bad;}""")
        check(T("F15 quét 0–59 tháng × 2 giới × cân sát mép: không ca nào số cân trùng số ngưỡng"), not clash, clash[:3])

        # đóng hộp rồi mở hộp khác NGAY (0 ms) thì WebKit xử lý "quay lại" chậm, đóng nhầm hộp mới -> mọi lần đóng đều chờ 450 ms
        # ---------- F17 ----------
        pg.evaluate("setTab('home');openAcc()"); pg.wait_for_timeout(300)
        acc = pg.evaluate("document.getElementById('ovl').textContent")
        check(T("F17 Tài khoản: nói rõ phiên tư vấn mã hoá, hồ sơ bé + đơn chờ gửi lưu dạng thường"),
              "Phiên tư vấn lưu trên máy được mã hoá" in acc and "lưu dạng thường" in acc and "an toàn trên máy" not in acc, acc[-260:])
        check(T("F18 Tài khoản chưa gắn NPP: không còn 'chạy độc lập, chưa đồng bộ' (đơn vẫn gửi về công ty)"),
              "chạy độc lập" not in acc and "chưa thuộc NPP nào" in acc)
        pg.evaluate("closeOvl()"); pg.wait_for_timeout(450)

        # ---------- F18 ----------
        def confirm_note():
            pg.evaluate("S.cart={};S.cart[PRODUCTS[0].id]=2;setTab('makeorder');submitOrder()"); pg.wait_for_timeout(300)
            t = pg.evaluate("(document.getElementById('ordsyncnote')||{}).textContent||document.getElementById('ovl').textContent")
            pg.evaluate("closeOvl()"); pg.wait_for_timeout(450); return t
        pg.evaluate("localStorage.removeItem('wt_tenant')")
        t1 = confirm_note()
        ctx.set_offline(True); pg.wait_for_timeout(200); t2 = confirm_note(); ctx.set_offline(False); pg.wait_for_timeout(200)
        pg.evaluate("lsSet('wt_tenant','NPP-THU')"); t3 = confirm_note(); pg.evaluate("localStorage.removeItem('wt_tenant')")
        check(T("F18 xác nhận đơn, chưa gắn NPP: nói rõ NPP chưa thấy đơn"), "chưa gắn NPP" in t1, t1)
        check(T("F18 xác nhận đơn, mất mạng: nói đơn nằm chờ trên máy"), "mất mạng" in t2 and "chờ" in t2, t2)
        check(T("F18 xác nhận đơn, đã gắn NPP: nêu đúng mã NPP nhận đơn"), "NPP-THU" in t3, t3)

        # ---------- F20 ----------
        IMG_BYTES.clear()
        pg.evaluate("setTab('feedback')"); pg.wait_for_timeout(300)
        pg.evaluate("[...document.querySelectorAll('.fb-card img')].forEach(i=>{i.loading='eager'})"); pg.wait_for_timeout(1500)
        info = pg.evaluate("[...document.querySelectorAll('.fb-card img')].map(i=>[i.currentSrc||i.src,i.complete&&i.naturalWidth])")
        tot = sum(v for k, v in IMG_BYTES.items() if "/assets/feedback/" in k)
        check(T("F20 lưới dùng ảnh nhỏ WebP và ảnh hiện được"), info and all("/nho/" in s and s.endswith(".webp") and w for s, w in info), info[:2])
        check(T(f"F20 cả lưới tải < 400 KB (đo được {tot // 1024} KB)"), 0 < tot < 400 * 1024, tot)
        pg.click(".fb-card"); pg.wait_for_timeout(300)
        check(T("F20 chạm ô -> mở ảnh GỐC"), (pg.evaluate("(document.querySelector('#ovl img.fb-lb')||{}).src||''") or "").endswith("assets/feedback/fb1.jpg"))
        pg.keyboard.press("Escape"); pg.evaluate("try{closeOvl()}catch(e){}"); pg.wait_for_timeout(450)

        # ---------- F21 ----------
        TRAIN["mode"] = "empty"
        pg.evaluate("setTab('docs')"); pg.wait_for_timeout(900)
        dt = pg.evaluate("document.getElementById('view').textContent")
        check(T("F21 tài liệu: không còn nhãn 'Chờ cập nhật link' / mục chưa có link"), "Chờ cập nhật link" not in dt and "Cơ bản — Buổi 1, 2, 3" not in dt)
        check(T("F21 bài nghe TRỐNG THẬT: ẩn cả khối (không câu 'Chưa có bài nghe nào')"), not shown(pg, "#wt-train-wrap") and "Chưa có bài nghe" not in dt)
        TRAIN["mode"] = "err"; pg.evaluate("localStorage.removeItem(TRAIN_KEY);setTab('home');setTab('docs')"); pg.wait_for_timeout(900)
        check(T("F21 bài nghe LỖI tải: vẫn báo lỗi + Thử lại (lỗi ≠ trống)"), shown(pg, "#wt-train-wrap") and "Thử lại" in pg.evaluate("document.getElementById('wt-train-audio').textContent"))
        TRAIN["mode"] = "empty"

        # ---------- F22 ----------
        pg.evaluate("newConsult();S.consent=true;S.user.obj='adult';S.user.gender='Nam';setTab('tuvan');render()"); pg.wait_for_timeout(300)
        for val, key in (("0212345678", "đầu số phải là 03, 05, 07, 08 hoặc 09"), ("09123", "đang có 5 số")):
            pg.fill("#buyerphone", val); pg.locator("#buyerphone").dispatch_event("change"); pg.wait_for_timeout(150)
            msg = pg.evaluate("document.getElementById('buyerphoneerr').textContent")
            check(T(f"F22 gõ '{val}': báo NGAY DƯỚI Ô đúng chỗ sai"), shown(pg, "#buyerphoneerr") and key in msg, msg)
        pg.evaluate("S.buyer.name='Lan'"); pg.evaluate("next1()"); pg.wait_for_timeout(200)
        check(T("F22 bấm Tiếp với SĐT sai: ở lại bước 1, con trỏ về ô SĐT"), pg.evaluate("S.step===1&&document.activeElement&&document.activeElement.id==='buyerphone'"))
        pg.fill("#buyerphone", "0912345678"); pg.locator("#buyerphone").dispatch_event("change"); pg.wait_for_timeout(150)
        check(T("F22 SĐT đúng: hết báo lỗi"), not shown(pg, "#buyerphoneerr"))

        # ---------- F02 (anh Đức 06/12: app KHÔNG tư vấn / công khai giá — mỗi NPP giá riêng, qua DMS) ----------
        def ask(q):
            pg.evaluate("openAsst()"); pg.wait_for_timeout(250)
            n0 = pg.evaluate("document.getElementById('asstlog').children.length")
            pg.fill("#asstin", q); pg.press("#asstin", "Enter"); pg.wait_for_timeout(2000)  # câu hỏi giá trả lời TRÊN MÁY có hiệu ứng gõ tới 1,65 giây
            a = pg.evaluate(f"[...document.getElementById('asstlog').children].slice({n0}).map(e=>e.textContent).join('|')")
            pg.evaluate("try{closeAsst()}catch(e){}"); pg.wait_for_timeout(450); return a
        prices = pg.evaluate("Object.keys(EXTRA).filter(k=>EXTRA[k].price).map(k=>fmtk(EXTRA[k].price))")
        a1 = ask("Wintop BA")
        check(T("F02 Trợ lý hỏi về 1 SP: không còn 'Giá tham khảo' / con số giá"), a1 and "Giá tham khảo" not in a1 and not any(x in a1 for x in prices), a1[:200])
        a2 = ask("giá BA bao nhiêu")
        check(T("F02 Trợ lý hỏi giá: nói rõ app không báo giá, giá theo NPP / điểm bán, không nêu số"), "không báo giá" in a2 and not any(x in a2 for x in prices), a2[:200])
        a3 = ask("gia đình em uống BA được không")
        check(T("F02 câu có chữ 'gia đình' KHÔNG bị hiểu nhầm là hỏi giá"), "không báo giá" not in a3, a3[:160])
        a4 = ask("có cần đổi sữa để bé tăng cân nhanh hơn")   # câu Hỏi-Đáp 16 có "thời gian" — từng khớp nhầm cụm "hoi gia"
        check(T("F02 câu Hỏi-Đáp (có chữ 'thời gian') vẫn ra Hướng xử lý, không bị chặn thành câu hỏi giá"), "Hướng xử lý" in a4 and "không báo giá" not in a4, a4[:160])
        leak = []
        for js in ("setTab('home')", "setTab('sanpham')", "setTab('makeorder')", "setTab('orders')", "setTab('km')",
                   "S.cart={};S.cart[PRODUCTS[0].id]=2;setTab('makeorder');submitOrder()"):
            pg.evaluate(js); pg.wait_for_timeout(300)
            txt = pg.evaluate("document.body.innerText")
            leak += [(js, x) for x in prices if x in txt]
            pg.evaluate("closeOvl()"); pg.wait_for_timeout(450)
        check(T("F02 các màn chính + hộp xác nhận đơn: không lộ con số giá nào"), not leak, leak[:3])

        check(T("không tràn ngang (màn tư vấn)"), pg.evaluate("document.documentElement.scrollWidth<=innerWidth"))
        errs[:] = [e for e in errs if "Response served by service worker is an error" not in e]
        check(T("không lỗi mã trang"), not errs, errs[:2])
        b.close()

srv.shutdown(); shutil.rmtree(d, ignore_errors=True)
n = res.count(False)
print(f"TỔNG {len(res) - n} / {len(res)}")
print("KẾT QUẢ:", "ĐẠT HẾT" if not n else f"SAI {n} phép")
sys.exit(1 if n else 0)
