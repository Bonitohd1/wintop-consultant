# -*- coding: utf-8 -*-
"""Phép thử Wintop — KHÁCH MỚI LÀ ĐƠN MỚI (27/12/2026, rà luồng 2 app). Bấm hàm thật của app, máy chủ GIẢ, không gọi ra ngoài.
  A bấm Lên đơn rồi bỏ dở, B vào tư vấn -> đơn của B không mang tên / SĐT / hàng của A (kể cả khi B không đồng ý lưu)
  cùng khách bấm Lên đơn 2 lần không cộng dồn; sửa SĐT ở bước 1 thì đơn theo SĐT mới; đổi ý không đồng ý thì đơn bỏ tên
    python tests/test_khach_moi_don_moi.py            -> phải ĐẠT
    MUT=<kiểu> python tests/test_khach_moi_don_moi.py -> phải SAI (danh sách ở MUTS)"""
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
    "giu_nguoi_cu": ('function donMoi(){ S.cart={}; S.orderBuyer={name:"",phone:""}; S._obSrc=""; }', "function donMoi(){}"),
    "khong_theo_sua": ('S.orderBuyer={name:S.buyer.name||"",phone:S.buyer.phone||""}; S._obSrc=k;', 'if(!S.orderBuyer.phone)S.orderBuyer={name:S.buyer.name||"",phone:S.buyer.phone||""}; S._obSrc=k;'),
    "rut_dong_y": ('S.user.name=""; S.orderBuyer={name:"",phone:""};', 'S.user.name="";'),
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


def router(r):
    u = r.request.url
    if u.startswith(URL): return r.continue_()
    if "api.wintop.vn" not in u: return r.abort()
    if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=CORS)
    if r.request.method == "POST":
        for duoi, k in (("order", "orders"), ("orders", "orders"), ("session", "sess")):
            if u.endswith(duoi): API[k].append(json.loads(r.request.post_data or "{}"))
    return r.fulfill(status=200, content_type="application/json", headers=CORS, body='{"ok":true,"ref":"X1"}')


TV = """([n,p,ok])=>{S.consent=ok;S.buyer=ok?{name:n,phone:p,addr:'',rel:''}:{name:'',phone:'',addr:'',rel:''};S.rec={prods:['ba'],title:'x',b:''};orderFromRec();return [S.orderBuyer,S.cart]}"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.route("**/*", router)
    pg.goto(URL); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('wt_seen_guide','1')}"); pg.goto(URL); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{window.startTour=function(){};['splash','tourbd','tourpop'].forEach(i=>{var s=document.getElementById(i);if(s)s.remove()});window.confirm=()=>true}")
    khac = pg.evaluate("()=>PRODUCTS.map(x=>x.id).filter(x=>x!=='ba')[0]")
    for ten, mo in (("nút +", "newConsult()"), ("Tư vấn khách khác", "resetTV()")):
        pg.evaluate("()=>{" + mo + "}")
        ng, gio = pg.evaluate(TV, ["Khach A", "0912000001", True])
        check(ten + ": khách A đồng ý -> đơn có sẵn tên, SĐT", ng == {"name": "Khach A", "phone": "0912000001"}, ng)
        sl = dict(gio); _, gio = pg.evaluate(TV, ["Khach A", "0912000001", True])
        check(ten + ": bấm Lên đơn lần hai không cộng dồn", gio == sl, (sl, gio))
        ng, _ = pg.evaluate(TV, ["Khach A", "0912000002", True])
        check(ten + ": A sửa SĐT -> đơn theo số mới", ng["phone"] == "0912000002", ng)
        pg.evaluate("k=>{S.cart[k]=2}", khac); pg.evaluate("()=>{" + mo + "}")
        x = pg.evaluate("()=>[Object.keys(S.cart).length,S.orderBuyer.name,S.orderBuyer.phone]")
        check(ten + ": sang khách B -> giỏ trống, không còn tên A", x == [0, "", ""], x)
        ng, gio = pg.evaluate(TV, ["", "", False])
        check(ten + ": B không đồng ý lưu -> đơn trống tên, SĐT; đúng hàng của B", ng == {"name": "", "phone": ""} and list(gio) == ["ba"], (ng, gio))
    pg.evaluate("()=>{newConsult()}"); pg.evaluate(TV, ["Khach C", "0912000003", True]); pg.evaluate("()=>{setConsent(false)}")
    check("khách đổi ý không cho lưu -> đơn bỏ tên, SĐT", pg.evaluate("()=>S.orderBuyer") == {"name": "", "phone": ""})
    check("không lỗi trang", not errs, errs)
    b.close()
srv.shutdown()
print(f"TỔNG {sum(res)} / {len(res)}"); sys.exit(0 if all(res) else 1)
