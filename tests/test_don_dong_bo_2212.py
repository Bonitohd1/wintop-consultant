# -*- coding: utf-8 -*-
"""Phép thử Wintop — KẾT NỐI NPP, HÀNG ĐỢI ĐƠN, ĐẶT HÀNG CÔNG TY (22/12/2026, sổ QA WT-04 / WT-05 / WT-06).
Bấm nút thật trên màn, máy chủ GIẢ ghi lại mọi lời gọi (không ghi gì lên máy chủ thật):
  K1  Tài khoản -> dán Mã NPP + mã kích hoạt -> bấm Kết nối: phải lưu ĐÚNG mã, không báo "Dán mã kích hoạt."
  K2  kiểm mã mà máy chủ lỗi tạm (500) -> KHÔNG xoá mã đang có; máy chủ từ chối (401) -> trả lại mã cũ, nói rõ
  D1  tạo đơn mới TRONG LÚC đang gửi đơn cũ -> đơn mới không được biến mất
  D2  hai lượt gửi chạy chồng nhau -> mỗi đơn chỉ gửi 1 lần
  D3  bộ nhớ máy đầy -> KHÔNG báo "Đã tạo đơn", giữ nguyên giỏ, không trừ tồn
  D4  máy chủ từ chối hẳn (422) -> dừng tự gửi sau 3 lần, đơn vẫn còn và gửi lại tay được; máy chủ lỗi 500 thì cứ thử tiếp
  R1  đặt hàng công ty: bấm Gửi 2 lần liền chỉ ra 1 đơn; gửi hỏng rồi gửi lại dùng CÙNG mã đơn (máy chủ chống trùng được)
  R2  đóng bảng đặt hàng mở từ Quản trị -> về lại Quản trị, không bị đăng xuất
  G1  màn Biểu đồ, Cảm nhận không vỡ khung · P1 chữ "hiện tại" của chương trình ưu đãi theo ngày thật
  S1  tên / mã có dấu nháy đơn không phá được nút bấm
    python tests/test_don_dong_bo_2212.py            -> phải ĐẠT
    MUT=<kiểu> python tests/test_don_dong_bo_2212.py -> phải SAI (danh sách kiểu ở MUTS)"""
import functools, http.server, json, os, shutil, socketserver, sys, tempfile, threading, time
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
MUTS = {
    "trung_ten": ("function activateNppStock(){", "function activateNpp(){"),
    "xoa_ma": ("if(e&&(e.status===401||e.status===403)){ lsSet(TOKEN_KEY,old);", "if(true){ lsSet(TOKEN_KEY,\"\");"),
    "ghi_de": [("function saveSentOrder(o){", "function saveSentOrder(o){ window.__sq.forEach(function(x){if(x.id===o.id){x.sent=o.sent;x.err=o.err}}); return lsSet(OQ_KEY,window.__sq); "),
               ("var q=orderQueue(), noId=false;", "var q=window.__sq=orderQueue(), noId=false;")],
    "gui_chong": ("if(_ordFlushing){", "if(false){"),
    "khong_kiem_luu": ("if(!queueOrders(rowsQ)){", "queueOrders(rowsQ); if(false){"),
    "thu_mai": ("o.tries4>=3", "o.tries4>=999999"),
    "nhap_2_lan": [("if(S._rsSending) return;", ""), ("if(sb){ sb.disabled=true;", "if(sb){")],
    "nhap_ma_moi": ("client_id:S._rsId", "client_id:\"restock_\"+Date.now()"),
    "dong_dang_xuat": ("function closeRestock(){", "function closeRestock(){ closeAdmin(); return; "),
    "thieu_css": (".sec-l{display:flex;", ".sec-lx{display:flex;"),
    "anh_cat": ("width:100%; height:auto; display:block; aspect-ratio:1/1;", "width:100%; display:block; aspect-ratio:1/1;"),
    "uu_dai_cung": ('return n<y?"soon":(n===y?"now":"done");', 'return y==="2026"?"now":"soon";'),
    "nhay_don": ("replace(/[&<>\"']/g", "replace(/[&<>\"]/g"),
}
if MUT:
    if MUT not in MUTS: sys.exit("[DUNG] MUT lạ: " + MUT)
    for a, b_ in (MUTS[MUT] if isinstance(MUTS[MUT], list) else [MUTS[MUT]]):
        if a not in h: sys.exit("[DUNG] không cài được kiểu lỗi " + MUT)
        h = h.replace(a, b_)
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"
API = {}


def reset(): API.update(orders=[], me=200, order=200, delay=0, held=[])


reset()
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}


def router(r):
    u = r.request.url
    if u.startswith(URL): return r.continue_()
    if "api.wintop.vn" in u:
        if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=CORS)
        J = lambda st, o: r.fulfill(status=st, content_type="application/json", headers=CORS, body=json.dumps(o))
        if u.endswith("/me"):
            return J(API["me"], {"ok": True, "tenant": "npp-moi", "name": "NPP Mới"} if API["me"] == 200 else {"detail": "loi"})
        if u.endswith("/orders") and r.request.method == "POST":
            API["orders"].append(json.loads(r.request.post_data or "{}"))
            if API["delay"]:                       # giữ lại, phép thử tự nhả
                API["held"].append(r); return
            return J(API["order"], {"ok": True} if API["order"] == 200 else {"detail": "loi"})
        return J(200, {})
    return r.abort()


def release(st=200):
    for r in API["held"]:
        try: r.fulfill(status=st, content_type="application/json", headers=CORS, body='{"ok":true}')
        except Exception: pass
    API["held"] = []


def fresh(ctx, errs, seed=None):
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.route("**/*", router)
    pg.goto(URL); pg.evaluate("s=>{localStorage.clear();localStorage.setItem('wt_seen_guide','1');for(var k in s)localStorage.setItem(k,JSON.stringify(s[k]))}", seed or {})
    pg.goto(URL); pg.evaluate("()=>{window.startTour=function(){};window.tourStep=function(){};}"); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{['splash','tourbd','tourpop'].forEach(i=>{var s=document.getElementById(i);if(s)s.remove()});
      S.tab='home';render();window.__t=[];var __o=toast;toast=function(m){__t.push(String(m));__o(m)};window.confirm=function(){return true}}""")
    return pg


LS = "k=>{try{return JSON.parse(localStorage.getItem(k))}catch(e){return localStorage.getItem(k)}}"
ORD = lambda i, **k: dict({"id": "o%s" % i, "sku": "ba", "name": "BA", "qty": 1, "at": 1700000000000 + i, "sent": False}, **k)

with sync_playwright() as p:
    for eng in ("chromium", "webkit"):
        T = lambda s: f"[{eng}] " + s
        b = getattr(p, eng).launch()
        ctx = b.new_context(viewport={"width": 390, "height": 800}, is_mobile=eng == "chromium", has_touch=True, timezone_id="Asia/Ho_Chi_Minh",
                            service_workers="block", reduced_motion="reduce")
        errs = []

        # ---------- K1: kết nối NPP từ Tài khoản ----------
        reset(); pg = fresh(ctx, errs)
        pg.evaluate("openAcc()"); pg.wait_for_timeout(250)
        pg.fill("#ac_tenant", "npp-thu"); pg.fill("#ac_token", "npp_ma_thu")
        pg.locator("#ovl button", has_text="Kết nối").first.click(); pg.wait_for_timeout(900)
        t = " | ".join(pg.evaluate("__t"))
        check(T("K1 Kết nối NPP ở Tài khoản: lưu đúng mã kích hoạt"), pg.evaluate(LS, "wt_npp_token") == "npp_ma_thu", (pg.evaluate(LS, "wt_npp_token"), t))
        check(T("K1 mã NPP lưu theo máy chủ xác nhận"), pg.evaluate(LS, "wt_tenant") == "npp-moi", pg.evaluate(LS, "wt_tenant"))
        check(T("K1 báo đã kết nối, không đòi dán mã lần nữa"), "Dán mã kích hoạt" not in t and "kết nối" in t.lower(), t)
        # mã sai -> không báo đã kết nối
        reset(); API["me"] = 401; pg.evaluate("__t.length=0;openAcc()"); pg.wait_for_timeout(250)
        pg.fill("#ac_tenant", "npp-thu"); pg.fill("#ac_token", "npp_sai")
        pg.locator("#ovl button", has_text="Kết nối").first.click(); pg.wait_for_timeout(900)
        t = " | ".join(pg.evaluate("__t"))
        check(T("K1 mã sai: nói mã không hợp lệ, giữ mã đang chạy"), pg.evaluate(LS, "wt_npp_token") == "npp_ma_thu" and "không hợp lệ" in t, (pg.evaluate(LS, "wt_npp_token"), t))

        # ---------- K2: kích hoạt ở màn Tồn kho, máy chủ lỗi tạm ----------
        for st, seed, keep, word in ((500, {"wt_npp_token": "npp_cu", "wt_tenant": "npp-cu"}, "npp_cu", "sự cố"), (500, {}, "npp_dan_lai", "sự cố"),
                                     (401, {"wt_npp_token": "npp_cu", "wt_tenant": "npp-cu"}, "npp_cu", "không hợp lệ")):
            reset(); API["me"] = st; pg.close(); pg = fresh(ctx, errs, seed)
            pg.evaluate("openStock()"); pg.wait_for_timeout(400)
            pg.fill("#stk_token", "npp_dan_lai"); pg.locator("#ovl button", has_text="Kích hoạt").first.click(); pg.wait_for_timeout(700)
            t = " | ".join(pg.evaluate("__t")); v = pg.evaluate(LS, "wt_npp_token")
            check(T(f"K2 máy chủ trả {st}: mã còn lại là {keep}"), v == keep, (v, t))
            check(T(f"K2 máy chủ trả {st}: lời báo có “{word}”"), word in t + pg.inner_text("#act_status"), t)

        # ---------- D1: đơn tạo trong lúc đang gửi ----------
        reset(); API["delay"] = 1; pg.close(); pg = fresh(ctx, errs, {"wt_tenant": "npp-cu", "wt_order_queue": [ORD(1)]})
        pg.evaluate("flushOrders(true)"); pg.wait_for_timeout(400)
        pg.evaluate("queueOrder({id:'moi',sku:'ba',name:'BA',qty:2,at:Date.now(),sent:false})")
        API["delay"] = 0; release(); pg.wait_for_timeout(900)
        q = pg.evaluate(LS, "wt_order_queue") or []
        check(T("D1 đơn mới tạo trong lúc gửi vẫn còn trong máy"), any(o["id"] == "moi" for o in q), [o["id"] for o in q])
        check(T("D1 đơn cũ được đánh dấu đã gửi"), any(o["id"] == "o1" and o.get("sent") for o in q), q)
        pg.evaluate("flushOrders(true)"); pg.wait_for_timeout(700)
        q = pg.evaluate(LS, "wt_order_queue") or []
        check(T("D1 lượt sau gửi nốt đơn mới"), all(o.get("sent") for o in q) and len([o for o in API["orders"] if o.get("client_id") == "moi"]) == 1, q)

        reset(); API["delay"] = 1; pg.close(); pg = fresh(ctx, errs, {"wt_tenant": "npp-cu", "wt_order_queue": [ORD(2)]})
        for _ in range(3): pg.evaluate("flushOrders(true)"); pg.wait_for_timeout(200)
        n2 = len(API["orders"]); API["delay"] = 0; release(); pg.wait_for_timeout(700)
        check(T("D2 ba lượt gửi chồng nhau: đơn chỉ gửi 1 lần"), n2 == 1 and len(API["orders"]) == 1, (n2, len(API["orders"])))

        # ---------- D3: bộ nhớ đầy ----------
        reset(); pg.close(); pg = fresh(ctx, errs, {"wt_tenant": "npp-cu", "wt_stock": {"items": {"ba": 10}, "at": 1}})
        sk = pg.evaluate("typeof STOCK_KEY==='string'?STOCK_KEY:''")
        pg.evaluate("k=>localStorage.setItem(k,JSON.stringify({items:{ba:10},at:Date.now()}))", sk)
        pg.evaluate("""()=>{S.cart={ba:2};S.orderBuyer={name:'Lan',phone:''};var o=Storage.prototype.setItem;
          Storage.prototype.setItem=function(k,v){if(k==='wt_order_queue')throw new DOMException('full','QuotaExceededError');return o.call(this,k,v)};window.__o=o;__t.length=0;setTab('makeorder');}""")
        pg.wait_for_timeout(300); pg.evaluate("submitOrder()"); pg.wait_for_timeout(300)
        pg.locator("#ovl button", has_text="Xác nhận đặt đơn").click(); pg.wait_for_timeout(700)
        t = " | ".join(pg.evaluate("__t"))
        check(T("D3 bộ nhớ đầy: KHÔNG báo đã tạo đơn"), "Đã tạo đơn" not in t and "CHƯA" in t, t)
        check(T("D3 giỏ hàng giữ nguyên"), pg.evaluate("S.cart.ba") == 2, pg.evaluate("S.cart"))
        check(T("D3 không trừ tồn"), pg.evaluate("stockLevel('ba')") == 10, pg.evaluate("stockLevel('ba')"))
        pg.evaluate("Storage.prototype.setItem=window.__o;S._submitting=false;__t.length=0")
        pg.evaluate("doSubmitOrder()"); pg.wait_for_timeout(900)
        check(T("D3 bộ nhớ trống lại: đặt được, trừ tồn đúng"), pg.evaluate("stockLevel('ba')") == 8 and "Đã tạo đơn" in " | ".join(pg.evaluate("__t")), pg.evaluate("__t"))

        # ---------- D4: từ chối hẳn / lỗi tạm ----------
        reset(); API["order"] = 422; pg.close(); pg = fresh(ctx, errs, {"wt_tenant": "npp-cu", "wt_order_queue": [ORD(5)]})
        for _ in range(6): pg.evaluate("flushOrders(true)"); pg.wait_for_timeout(250)
        check(T("D4 máy chủ từ chối (422): dừng tự gửi sau 3 lần"), len(API["orders"]) == 3, len(API["orders"]))
        pg.evaluate("setTab('orders')"); pg.wait_for_timeout(300); tx = pg.inner_text("#view")
        check(T("D4 đơn vẫn còn, ghi rõ bị từ chối"), "từ chối" in tx and "BA" in tx, tx[:300])
        API["order"] = 200; pg.locator("#ordpushbtn").click(); pg.wait_for_timeout(600)
        q = pg.evaluate(LS, "wt_order_queue")
        check(T("D4 bấm gửi lại tay thì gửi được"), q[0].get("sent") is True, q)
        reset(); API["order"] = 500; pg.close(); pg = fresh(ctx, errs, {"wt_tenant": "npp-cu", "wt_order_queue": [ORD(6)]}); n0 = len(API["orders"])
        for _ in range(6): pg.evaluate("flushOrders(true)"); pg.wait_for_timeout(250)
        check(T("D4 máy chủ sự cố (500): vẫn tự thử tiếp, không bỏ đơn"), len(API["orders"]) - n0 >= 6, len(API["orders"]) - n0)

        # ---------- R1: đặt hàng công ty ----------
        reset(); API["delay"] = 1; pg.close(); pg = fresh(ctx, errs, {"wt_tenant": "npp-cu"})
        pg.evaluate("S.rcart={'ba|900g':12};openRestock()"); pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('rsbtn').click();document.getElementById('rsbtn').click()"); pg.wait_for_timeout(500)
        rs = [o for o in API["orders"] if o.get("order_type") == "restock"]
        check(T("R1 bấm Gửi 2 lần liền: chỉ 1 đơn"), len(rs) == 1, len(rs))
        API["delay"] = 0; release(500); pg.wait_for_timeout(500)
        check(T("R1 gửi hỏng: giỏ nhập còn nguyên"), pg.evaluate("(S.rcart||{})['ba|900g']") == 12, pg.evaluate("S.rcart"))
        pg.locator("#rsbtn").click(); pg.wait_for_timeout(600)
        rs = [o for o in API["orders"] if o.get("order_type") == "restock"]
        check(T("R1 gửi lại dùng CÙNG mã đơn"), len(rs) == 2 and rs[0]["client_id"] == rs[1]["client_id"], [o.get("client_id") for o in rs])
        pg.evaluate("S.rcart={'ba|900g':6};openRestock()"); pg.wait_for_timeout(250); pg.locator("#rsbtn").click(); pg.wait_for_timeout(500)
        rs = [o for o in API["orders"] if o.get("order_type") == "restock"]
        check(T("R1 đơn nhập tiếp theo có mã khác"), len(rs) == 3 and rs[2]["client_id"] != rs[1]["client_id"], [o.get("client_id") for o in rs])

        # ---------- R2: đóng bảng không đăng xuất Quản trị ----------
        for fn in ("openRestock()", "openRestockOrders()"):
            pg.evaluate("S.adminOpen=true;S.adminAuthed=true;S.adminData=[];renderAdmin()"); pg.wait_for_timeout(250)
            pg.evaluate("S.rcart={};" + fn); pg.wait_for_timeout(350)
            pg.locator("#ovl .modal-c button.ghost").first.click(); pg.wait_for_timeout(350)
            check(T(f"R2 đóng {fn}: vẫn ở Quản trị"), pg.evaluate("S.adminAuthed===true") and "uản trị" in pg.inner_text("#ovl"), pg.inner_text("#ovl")[:120])
        pg.evaluate("closeAdmin();S.rcart={};openRestock()"); pg.wait_for_timeout(300)
        pg.locator("#ovl .modal-c button.ghost").first.click(); pg.wait_for_timeout(300)
        check(T("R2 mở ngoài Quản trị thì đóng là hết"), pg.evaluate("document.getElementById('ovl').innerHTML.length") == 0)

        # ---------- S1 + vùng chạm ----------
        check(T("S1 dấu nháy đơn được đổi mã"), "'" not in pg.evaluate("esc(\"a');alert(1);('\")"), pg.evaluate("esc(\"a'b\")"))
        pg.evaluate("S.rcart={};openRestock()"); pg.wait_for_timeout(250)
        w = pg.evaluate("[...document.querySelectorAll('#ovl .modal-c button')].filter(b=>/^[+−]$/.test(b.textContent.trim())).map(b=>{var r=b.getBoundingClientRect();return Math.min(r.width,r.height)})")
        check(T("Nút − / + ở bảng đặt hàng ≥ 44px"), w and min(w) >= 44, w[:4])
        pg.evaluate("closeAdmin()")

        # ---------- G1: màn phụ không vỡ (22/12: biểu đồ thiếu lớp CSS, ảnh cảm nhận bị cắt méo) ----------
        pg.evaluate("setTab('growth')"); pg.wait_for_timeout(400)
        v = pg.evaluate("()=>{var l=document.querySelector('#view .sec-l'),i=l.querySelector('.sec-ic').getBoundingClientRect(),h=l.querySelector('h3').getBoundingClientRect();var d=document.createElement('div');d.className='danger';document.getElementById('view').appendChild(d);var bg=getComputedStyle(d).backgroundColor;d.remove();return {ngang:h.left>i.right&&h.top<i.bottom,bg}}")
        check(T("G1 đầu mục Biểu đồ: biểu tượng + chữ cùng hàng"), v["ngang"], v)
        check(T("G1 cảnh báo “đưa bé đi khám” có khung nền"), v["bg"] not in ("rgba(0, 0, 0, 0)", "transparent"), v)
        pg.evaluate("setTab('feedback')"); pg.wait_for_timeout(700)
        r = pg.evaluate("[...document.querySelectorAll('.fb-card img')].slice(0,4).map(i=>{var r=i.getBoundingClientRect();return r.width/r.height})")
        check(T("G1 ảnh cảm nhận vuông, không cắt chữ"), r and all(abs(x - 1) < .03 for x in r), r)

        # ---------- P1: ưu đãi theo ngày ----------
        for day, now, over, bell in (("2026-12-31", True, False, True), ("2027-01-02", False, True, False), ("2027-02-01", False, True, False)):
            x = pg.evaluate("""d=>{var o=nowISO;nowISO=function(){return d};S.promoYear='2026';setTab('km');var t=document.getElementById('view').innerText,b=allNotifs().some(n=>n.t==='Ưu đãi 2026 đang chạy');nowISO=o;return [/Năm 2026 · hiện tại/.test(t),t.indexOf('đã kết thúc')>=0,b,t.indexOf('31/01/2027')>=0]}""", day)
            check(T(f"P1 ngày {day}: chữ ưu đãi 2026 đúng"), x[:3] == [now, over, bell] and x[3] == (day == "2027-01-02"), x)
        check(T("Không lỗi JavaScript"), not errs, errs[:3])
        b.close()
print(f"\nTỔNG {sum(res)} / {len(res)}")
sys.exit(0 if all(res) else 1)
