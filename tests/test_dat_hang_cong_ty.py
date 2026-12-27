# -*- coding: utf-8 -*-
"""Phép thử Wintop — NPP ĐẶT HÀNG CÔNG TY + KHÁCH ĐỂ SALE GỌI (27/12/2026). Bấm nút thật trên màn điện thoại, máy chủ GIẢ.
  đặt được đúng cỡ (400g / 900g, 110ml / 180ml), Colostrum theo thùng = 12 vỉ, không gửi giá tạm; đơn đã đặt hiện lý do công ty báo lại
  phiên tư vấn mang cờ goi đúng theo khách đồng ý hay không; giá Colostrum bán lẻ tính theo vỉ
    python tests/test_dat_hang_cong_ty.py            -> phải ĐẠT
    MUT=<kiểu> python tests/test_dat_hang_cong_ty.py -> phải SAI (danh sách ở MUTS)"""
import functools, http.server, json, os, shutil, socketserver, sys, tempfile, threading
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MUT = os.environ.get("MUT", ""); res = []


def check(n, ok, det=""):
    res.append(bool(ok)); print(("OK   " if ok else "FAIL ") + n + ("" if ok else "  " + str(det)[:300]))


d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in (".git", "tests", "node_modules", "test app", "docs") or it.startswith("index.backup"): continue
    sp = os.path.join(SRC, it); (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))
idx = os.path.join(d, "index.html"); h = open(idx, encoding="utf-8").read()
MUTS = {
    "bo_co": ("if(r.v) it.variant=r.v;", ""),
    "sai_thung": ("qty:cart[r.k]*r.f", "qty:cart[r.k]"),
    "gui_gia": ("unitCount:cart[r.k]}; if", "unitCount:cart[r.k],price:520000}; if"),
    "mat_ly_do": ("(o.note?'<div", "(false?'<div"),
    "goi_ca_khong_dong_y": ("s.goi=s.consent;", "s.goi=true;"),
    "bang_trong": ("if(!r.ok)throw r.status; return r.json(); }).then(function(d){ var rows=(d&&d.items)||[]; var w=el('lbwrap')", "return r.json(); }).then(function(d){ var rows=(d&&d.items)||[]; var w=el('lbwrap')"),
    "gia_cu": ("colostrum:{price:21000,", "colostrum:{price:520000,"),
}
if MUT:
    if MUT not in MUTS or MUTS[MUT][0] not in h: sys.exit("[DUNG] không cài được kiểu lỗi " + MUT)
    h = h.replace(*MUTS[MUT])
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"; API = {"orders": [], "sess": []}
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}


BXH = [200]


def router(r):
    u = r.request.url
    if u.startswith(URL): return r.continue_()
    if "api.wintop.vn" not in u: return r.abort()
    if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=CORS)
    if r.request.method == "POST":
        for duoi, k in (("order", "orders"), ("orders", "orders"), ("session", "sess")):
            if u.endswith(duoi): API[k].append(json.loads(r.request.post_data or "{}"))
    if "/pg-xp/leaderboard" in u:
        return r.fulfill(status=BXH[0], content_type="application/json", headers=CORS, body='{"items":[]}')
    if "/admin/orders" in u:
        return r.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"items": [
            {"id": "x1", "status": "cancelled", "total_qty": 6, "created_at": "2026-12-27T01:00:00Z", "note": "Công ty không nhận đơn: thiếu cỡ hộp", "items": [{"sku": "ba", "name": "Wintop BA", "qty": 6}]},
            {"id": "x2", "status": "confirmed", "total_qty": 36, "created_at": "2026-12-27T01:00:00Z", "items": [{"sku": "colostrum", "name": "TPBS Wintop Colostrum Gain 110ml", "qty": 36, "unitCount": 3, "unitLabel": "Thùng"}]}]}))
    return r.fulfill(status=200, content_type="application/json", headers=CORS, body='{"ok":true,"ref":"X1"}')


with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.route("**/*", router)
    pg.goto(URL); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('wt_seen_guide','1')}"); pg.goto(URL); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{window.startTour=function(){};['splash','tourbd','tourpop'].forEach(i=>{var s=document.getElementById(i);if(s)s.remove()});window.confirm=()=>true}")
    pg.evaluate("()=>{localStorage.setItem('wt_tenant',JSON.stringify('npp-thu'));}"); pg.reload(); pg.wait_for_timeout(1200)
    pg.evaluate("()=>{window.startTour=function(){};['splash','tourbd','tourpop'].forEach(i=>{var s=document.getElementById(i);if(s)s.remove()});window.confirm=()=>true;window.prompt=()=>null}")
    pg.evaluate("()=>{if(!wtTenant()){window.wtTenant=function(){return 'npp-thu'}} S.rcart={};openRestock()}"); pg.wait_for_timeout(300)
    chu = pg.inner_text("#ovl")
    check("bảng đặt hàng có đủ cỡ", all(x in chu for x in ("BA 400g", "BA 900g", "Baby 400g", "Baby 900g", "Colostrum Gain 110ml", "Colostrum Gain 180ml")), chu[:400])
    check("chưa chọn gì thì chưa gửi được", pg.is_disabled("#rsbtn"))
    pg.fill("[id='rq_ba|400g']", "24"); pg.click("[aria-label='Thêm Wintop Colostrum Gain 180ml']"); pg.click("[aria-label='Thêm Wintop Colostrum Gain 180ml']")
    check("nút gửi đếm đúng lon + thùng", "24 lon" in pg.inner_text("#rsbtn") and "2 thùng" in pg.inner_text("#rsbtn"), pg.inner_text("#rsbtn"))
    w = pg.evaluate("()=>{var m=document.querySelector('#ovl .modal-c');return [m.scrollWidth-m.clientWidth,Math.min(...[...document.querySelectorAll('#ovl .modal-c .card button,#ovl .modal-c .card input')].map(b=>b.getBoundingClientRect().height))]}")
    check("không tràn ngang, vùng chạm từ 44px", w[0] <= 0 and w[1] >= 44, w)
    if os.environ.get("ANH"): pg.screenshot(path=os.environ["ANH"])
    pg.click("#rsbtn"); pg.wait_for_timeout(500)
    don = next((x for x in API["orders"] if x.get("order_type") == "restock"), {})
    check("đơn gửi đúng cỡ, đúng số vỉ", [(i["sku"], i.get("variant"), i["qty"], i["unitCount"], i["unitLabel"]) for i in don.get("items", [])] == [("colostrum", "180ml", 24, 2, "thùng"), ("ba", "400g", 24, 24, "lon")], don)
    check("đơn không mang giá tạm", don and not any("price" in i or "amount" in i for i in don["items"]), don)
    pg.evaluate("()=>openRestockOrders()"); pg.wait_for_timeout(500); chu = pg.inner_text("#ovl")
    check("đơn đã đặt: hiện lý do công ty báo", "thiếu cỡ hộp" in chu, chu[:400])
    check("đơn đã đặt: hiện số thùng", "3 Thùng" in chu and "36" not in chu, chu[:400])
    pg.evaluate("()=>closeRestock()")
    for dy, muon in ((True, True), (False, False)):
        g = pg.evaluate("ok=>{newConsult();S.consent=ok;S.buyer=ok?{name:'A',phone:'0912000001',addr:'',rel:''}:{name:'',phone:'',addr:'',rel:''};S.user.obj='adult';S.rec={prods:['suregold']};return wtMapSession(buildSession()).payload}", dy)
        check(f"khách {'đồng ý' if dy else 'không đồng ý'} -> cờ cho Sale gọi = {muon}", g.get("goi") is muon and (g.get("consentV") or "").startswith("v5"), {k: g.get(k) for k in ("goi", "consentV", "phone")})
    gia = pg.evaluate("()=>{S.orderVar={};var a=giaTam('colostrum');S.orderVar={colostrum:'180ml'};return [a,giaTam('colostrum'),giaTam('ba')]}")
    check("Colostrum tính theo vỉ: 110ml 21.000, 180ml 30.000", gia[:2] == [21000, 30000] and gia[2] > 0, gia)
    for ma, muon in ((401, "chưa nhập mã NPP"), (500, "máy chủ đang lỗi"), (200, "Chưa có ai trên bảng")):
        BXH[0] = ma; pg.evaluate("()=>openLeaderboard()"); pg.wait_for_timeout(700); t = pg.inner_text("#lbwrap")
        check(f"bảng xếp hạng, máy chủ trả {ma}: nói đúng chuyện", muon in t, t)
    check("không lỗi trang", not errs, errs)
    b.close()
srv.shutdown()
print(f"TỔNG {sum(res)} / {len(res)}"); sys.exit(0 if all(res) else 1)
