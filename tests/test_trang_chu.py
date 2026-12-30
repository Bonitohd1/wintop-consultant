# -*- coding: utf-8 -*-
"""Phép thử Trang chủ mới (30/12/2026): khối đầu + dải 7 ngày + "Cần gọi hôm nay" (khách tới hẹn cân đo lại).
  G1 CHỈ khách đã đồng ý câu có "nhắc lịch" (v1, v2, v4, v5). v3 (câu không xin nhắc lịch), không có mã, mã lạ, khách từ chối: không bao giờ hiện
  G2 ngày hẹn = ngày đo gần nhất + bảng CAN_DO_LAI theo tuổi LÚC ĐO; theo giờ máy, không lệch vì giờ quốc tế; trùng "Lần cân tới" ở tab Tăng trưởng
  G3 đi đường thật: bấm quét xong -> có hồ sơ -> tới hẹn thì hiện; khách đổi ý / bé cũ mà hôm nay từ chối -> mất khỏi danh sách, không gửi số đo nữa
  G4 Đã gọi / Hoàn tác / Hẹn lại: còn nguyên sau khi TẢI LẠI app; có lần đo mới thì ghi chú cũ hết hiệu lực; máy không lưu được thì báo
  G5 không có ai khác "không đọc được dữ liệu"; dữ liệu rác không làm vỡ màn
  G6 đo màn 390 / 360: cỡ chữ ≤ 5 kiểu và ≥ 12 px, bo góc ≤ 3 kiểu, vùng chạm ≥ 44 px, không tràn ngang, linh vật nổi ẩn, đủ lối tắt
    python tests/test_trang_chu.py              -> phải ĐẠT (ENG=chromium: chỉ 1 trình duyệt)
    MUT=<kiểu> python tests/test_trang_chu.py   -> phải SAI: lo_dong_y, nhan_v3, sai_bang, lech_ngay, gio_utc, quen_tu_choi, van_gui, khong_luu,
       giu_ghi_chu, loi_la_trong, nuot_loi, fab_noi, chu_nho, nut_nho, nhac_sp
Chặn mọi lời gọi ra ngoài (máy chủ giả): không ghi gì lên máy chủ thật."""
import datetime, functools, http.server, json, os, re, shutil, socketserver, sys, tempfile, threading
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MUT = os.environ.get("MUT", ""); res = []


def check(n, ok, det=""):
    res.append(bool(ok)); print(("OK   " if ok else "FAIL ") + n + ("" if ok else "  " + str(det)[:300]))
    if MUT and not ok: print(f"[MUT={MUT}] đã bắt được lỗi cài vào, dừng sớm. TỔNG {sum(res)} / {len(res)}", flush=True); sys.exit(1)


d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in (".git", "tests", "node_modules", "test app") or it.startswith("index.backup"): continue
    sp = os.path.join(SRC, it); (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))
idx = os.path.join(d, "index.html"); h = open(idx, encoding="utf-8").read()
MUTS = {
    "lo_dong_y": ("&&NHAC_CV.indexOf(b.cv)>=0", ""),
    "nhan_v3": ('"v4-2026-10-10","v5-2026-12-27"], NGAY_RE', '"v3-2026-10-09","v4-2026-10-10","v5-2026-12-27"], NGAY_RE'),
    "sai_bang": ("{duoiThang:24,ngay:30}", "{duoiThang:12,ngay:30}"),
    "lech_ngay": ("new Date(+p[0],+p[1]-1,+p[2]+n)", "new Date(+p[0],+p[1]-1,+p[2]+n+1)"),
    "gio_utc": ("function nowISO(){", "function nowISO(){return new Date().toISOString().slice(0,10);"),
    "quen_tu_choi": ("function nhacTuChoi(sid){", "function nhacTuChoi(sid){ return;"),
    "van_gui": ("if(!b.phone||!b.cv||b.tc) return false;", "if(!b.phone||!b.cv) return false;"),
    "khong_luu": ("if(!lsSet(NHAC_KEY,con))", "if(false)"),
    "giu_ghi_chu": ('if(!g||g["do"]!==l||', "if(!g||"),
    "loi_la_trong": ("function nhacHong(){", "function nhacHong(){ return false;"),
    "nuot_loi": ("if(!lsSet(NHAC_KEY,con)){ toast(LS_FAIL); return null; }", "lsSet(NHAC_KEY,con);"),
    "fab_noi": ('classList.toggle("fab-an",S.tab==="home"||', 'classList.toggle("fab-an",'),
    "chu_nho": (".hm .qg-l{ display:block; font-size:12px;", ".hm .qg-l{ display:block; font-size:11.5px;"),
    "nut_nho": (".hm-nut button,.hm-them{ flex:1; min-width:0; min-height:44px;", ".hm-nut button,.hm-them{ flex:1; min-width:0; min-height:36px;"),
    "nhac_sp": ("'Tới hẹn cân đo')", "'Tới hẹn cân đo, mời dùng Wintop Baby')"),
}
if MUT:
    if MUT not in MUTS: sys.exit("[DUNG] MUT lạ: " + MUT)
    a, b_ = MUTS[MUT]
    if a not in h: sys.exit("[DUNG] không cài được kiểu lỗi " + MUT)
    h = h.replace(a, b_, 1)
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"; CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}
SYNC = []


def router(r):
    u = r.request.url
    if u.startswith(URL): return r.continue_()
    if "api.wintop.vn" in u:
        if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=CORS)
        if u.endswith("/growth/sync"): SYNC.append(r.request.post_data or ""); return r.fulfill(status=500, content_type="application/json", headers=CORS, body='{"detail":"loi gia"}')
        return r.fulfill(status=200, content_type="application/json", headers=CORS, body="{}")
    return r.abort()


def mo(pg):
    pg.goto(URL); pg.evaluate("()=>{window.startTour=function(){};window.tourStep=function(){}}"); pg.wait_for_timeout(1800)
    pg.evaluate("""()=>{['splash','tourbd','tourpop'].forEach(i=>{var s=document.getElementById(i);if(s)s.remove()});
      window.__t=[];var o=toast;toast=function(m){__t.push(String(m));o(m)};window.confirm=function(){return true};setTab('home')}""")


VN = datetime.timezone(datetime.timedelta(hours=7)); NAY = datetime.datetime.now(VN).date()
iso = lambda n: (NAY + datetime.timedelta(days=n)).isoformat()
KHOA = ("nt_babies", "nt_measures", "wt_nhac_v1", "wt_daily_v1")


def nap(pg, bs, ms, nhac=None):
    """Ghi dữ liệu vào bộ nhớ máy rồi TẢI LẠI app: đọc như người dùng mở app, không phải đọc biến trong bộ nhớ."""
    pg.evaluate("([k,b,m,n])=>{k.forEach(x=>localStorage.removeItem(x));localStorage.setItem('nt_babies',b);localStorage.setItem('nt_measures',m);if(n)localStorage.setItem('wt_nhac_v1',n)}",
                [KHOA, bs if isinstance(bs, str) else json.dumps(bs), ms if isinstance(ms, str) else json.dumps(ms), json.dumps(nhac) if nhac else ""])
    mo(pg)


def be(i, ten, do_ngay, tuoi_ngay_luc_do, cv="v5-2026-12-27", **k):
    """Bé đo lần cuối `do_ngay` ngày trước, lúc đó được `tuoi_ngay_luc_do` ngày tuổi."""
    b = dict(id=i, ten=ten, ngaySinh=iso(-do_ngay - tuoi_ngay_luc_do), gioiTinh="Gái", phone="09123456%02d" % (abs(hash(i)) % 90 + 10), cv=cv); b.update(k)
    return b, dict(id="M" + i, babyId=i, ngayDo=iso(-do_ngay), canNang=9, chieuCao=75, sv=1)


def tach(xs): return [x[0] for x in xs], [x[1] for x in xs]
def ten(pg): return pg.evaluate("[...document.querySelectorAll('#hmgoi .hm-kh b')].map(e=>e.textContent)")
def chu(pg): return pg.evaluate("document.getElementById('hmgoi').innerText")
def cham(pg): return pg.evaluate("[...document.querySelectorAll('#hmlich button')].map(e=>e.querySelector('i')?1:0)")
def hang(pg, i, nut): pg.click(f'#hmgoi [data-be="{i}"] button:has-text("{nut}")'); pg.wait_for_timeout(120)


DO = """()=>{const co={},bo={},nho=[];const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
 document.querySelectorAll('#view *,#tabbar,#tabbar *,#fab,#fab *').forEach(e=>{if(!vis(e)||(e.closest('svg')&&e.tagName!=='svg'))return;const s=getComputedStyle(e);
  if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))co[s.fontSize]=e.textContent.trim().slice(0,20);
  if(s.borderTopLeftRadius!=='0px')bo[s.borderTopLeftRadius]=e.className||e.tagName;
  if(e.matches('button,a,[onclick]')){const b=e.getBoundingClientRect();if(b.width<43.9||b.height<43.9)nho.push([e.textContent.trim().slice(0,20),Math.round(b.width),Math.round(b.height)])}});
 return {co,bo,nho,tran:document.documentElement.scrollWidth-innerWidth}}"""
QUET = """([ten,phone,dob])=>{S.tab='tuvan';S.step=1;setConsent(true);S.buyer={name:'Chi Lan',phone:phone,addr:'',rel:'Mẹ'};
 S.user={name:ten,obj:'tre_0_12',gender:'Nữ',birth:'',deliv:'',hist:['Không có'],cur:'',dob:dob};applyDob();S.m.w=9;S.m.h=74;S.m.ng='do';}"""
CHAY = "()=>{S.tab='tuvan';S.cls=classify();S.needs=[];S.step=3;S.scanState=null;S._scanRun=false;render();startScan();}"


def quet(pg):
    pg.evaluate(CHAY); pg.wait_for_function("S.scanState==='done'&&S.step===4", timeout=12000); pg.wait_for_timeout(500)


def lui_ngay(pg, n):   # thời gian trôi: mọi lần đo lùi về n ngày trước
    pg.evaluate("n=>{var a=measures();a.forEach(m=>{m.ngayDo=isoCong(m.ngayDo,-n)});saveMeasures(a);var b=babies();b.forEach(x=>{x.ngaySinh=isoCong(x.ngaySinh,-n)});saveBabies(b)}", n); mo(pg)


with sync_playwright() as p:
    for eng in (os.environ.get("ENG") or "chromium webkit").split():
        b = getattr(p, eng).launch(); T = lambda s: f"[{eng}] " + s; errs = []
        ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=eng == "chromium", has_touch=True, timezone_id="Asia/Ho_Chi_Minh", service_workers="block", reduced_motion="reduce")
        ctx.add_init_script("try{localStorage.setItem('wt_seen_guide','1')}catch(e){}")
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.route("**/*", router); mo(pg)

        # ---------- G1 đồng ý ----------
        G = [be("A5", "Dongy Nam", 30, 200), be("A4", "Dongy Bon", 33, 200, "v4-2026-10-10"), be("A1", "Dongy Mot", 40, 200, "v1-2026-09-30"), be("A2", "Dongy Hai", 41, 200, "v2-2026-09-30"),
             be("X3", "Khong Nhac Ba", 35, 200, "v3-2026-10-09"), be("X0", "Tao Tay", 35, 200, ""), be("XN", "App Khac", 35, 200, "nt-v5-2026-12-27"), be("XT", "Da Tu Choi", 35, 200, tc="2026-12-01T00:00:00Z"),
             be("XP", "Sai So", 35, 200, phone="0212345678"), be("XS", "Thieu Ngay Sinh", 35, 200, ngaySinh=""), be("XG", "Qua Muoi Chin", 200, 7000)]
        bs, ms = tach(G); bs.append(dict(bs[0], id="XM", ten="Chua Do")); nap(pg, bs, ms)
        check(T("G1 mặc định hiện 3 khách, còn lại sau nút Xem thêm"), len(ten(pg)) == 3 and "Xem thêm 1 khách" in chu(pg), chu(pg))
        pg.click("#hmgoi .hm-them"); L = ten(pg)
        check(T("G1 hiện đúng 4 khách đã đồng ý câu có nhắc lịch, đến hẹn gần nhất đứng trước"), L == ["Dongy Nam", "Dongy Bon", "Dongy Mot", "Dongy Hai"], L)
        ca = pg.evaluate("document.getElementById('view').innerText")
        check(T("G1 khách không đồng ý / v3 / mã lạ / từ chối / sai số KHÔNG xuất hiện ở đâu trên Trang chủ"), not [x for x in ("Khong Nhac", "Tao Tay", "App Khac", "Da Tu Choi", "Sai So", "Thieu Ngay", "Qua Muoi", "Chua Do") if x in ca], ca[:300])
        cv = pg.evaluate("()=>{S.tab='tuvan';S.step=1;render();var c=/nhắc lịch/.test(document.getElementById('view').innerText);setTab('home');return [c,NHAC_CV.indexOf(CONSENT_V)>=0]}")
        check(T('G1 câu xin đồng ý đang dùng có "nhắc lịch" <=> mã của nó nằm trong NHAC_CV'), cv[0] == cv[1] and cv[0], cv)
        check(T("G1 nút gọi đúng số khách"), pg.get_attribute('[data-be="A5"] .hm-tel', "href") == "tel:" + bs[0]["phone"])
        check(T("G1 lời nhắc không nêu sản phẩm, không có giá"), not re.search(r"wintop|baby|kao|sữa|\d+(\.\d{3})+|₫|\bđ\b", chu(pg), re.I), chu(pg))

        # ---------- G2 ngày hẹn ----------
        # (tuổi lúc đo tính bằng ngày, số ngày hẹn phải ra): 11 tháng 30; 23 tháng 30; 25 tháng 91; 61 tháng 91
        CA = [("C1", 11, 30), ("C2", 23, 30), ("C3", 25, 91), ("C4", 61, 91)]
        for dich in (0, 3):   # đo sao cho hẹn rơi đúng hôm nay / 3 ngày nữa
            nap(pg, *tach([be(i, "Ca " + i, k - dich, round(th * 30.4375)) for i, th, k in CA]))
            pg.evaluate("S.nhacHet=true;nhacVe()"); nayL = ten(pg)
            check(T(f"G2 hẹn +{dich}: chấm đúng một ngày"), cham(pg) == [1 if k == dich else 0 for k in range(7)], cham(pg))
            pg.click(f'#hmlich [data-ngay="{iso(dich)}"]'); pg.evaluate("S.nhacHet=true;nhacVe()"); L = ten(pg)
            check(T(f"G2 hẹn +{dich}: bấm ngày đó ra đủ 4 lứa tuổi, tiêu đề đổi theo"), len(L) == 4 and (dich == 0 or (not nayL and iso(dich)[8:] + "/" + iso(dich)[5:7] in chu(pg))), (L, nayL, chu(pg)[:80]))
            if dich:
                ng = pg.evaluate("babies().map(b=>gNextWeigh(b,babyMeasures(b.id)[0].ngayDo).iso)")
                check(T("G2 'Lần cân tới' ở biểu đồ tăng trưởng trùng ngày trên Trang chủ"), set(ng) == {iso(3)}, ng)
        nap(pg, *tach([be("Q1", "Qua Han", 37, 200)])); check(T("G2 quá hẹn 7 ngày nói đúng số ngày"), "Quá hẹn cân đo 7 ngày" in chu(pg), chu(pg))
        nap(pg, *tach([be("Q2", "Do Lai", 60, 200)])); pg.evaluate("n=>{var a=measures();a.push({id:'moi',babyId:'Q2',ngayDo:n,canNang:9});saveMeasures(a)}", iso(-2)); mo(pg)
        check(T("G2 tính từ lần đo GẦN NHẤT (đo lại 2 ngày trước thì chưa tới hẹn)"), not ten(pg), ten(pg))
        # 0:30 sáng giờ VN = hôm trước theo giờ quốc tế
        c2 = b.new_context(viewport={"width": 390, "height": 844}, timezone_id="Asia/Ho_Chi_Minh", service_workers="block"); c2.add_init_script("try{localStorage.setItem('wt_seen_guide','1')}catch(e){}")
        g2 = c2.new_page(); g2.route("**/*", router); g2.clock.set_fixed_time(datetime.datetime.combine(NAY, datetime.time(0, 30), VN)); mo(g2); nap(g2, *tach([be("U1", "Nua Dem", 30, 200)]))
        check(T("G2 lúc 0:30 sáng: ô đầu là HÔM NAY theo giờ VN, khách đến hẹn hôm nay có mặt"), g2.get_attribute("#hmlich button", "data-ngay") == iso(0) and ten(g2) == ["Nua Dem"], (g2.get_attribute("#hmlich button", "data-ngay"), ten(g2)))
        c2.close()

        # ---------- G3 đi đường thật ----------
        nap(pg, [], []); pg.evaluate("localStorage.setItem('wt_npp_token','\"thu\"')"); mo(pg)
        pg.evaluate("newConsult()"); pg.evaluate(QUET, ["Bong", "0912345678", iso(-200)]); quet(pg); mo(pg)
        check(T("G3 vừa đo hôm nay: chưa cần gọi"), not ten(pg) and "Không có khách tới hẹn" in chu(pg), chu(pg))
        lui_ngay(pg, 30); check(T("G3 30 ngày sau: bé 6 tháng vừa tư vấn có mặt trong Cần gọi"), ten(pg) == ["Bong"], ten(pg))
        # bé cũ, hôm nay khách từ chối
        pg.evaluate("()=>{newConsult();setConsent(true);S.buyer.name='Lan';S.buyer.phone='0912345678';pickKid(babies()[0].id);S.m.w=9;S.m.h=75}"); pg.click('.chip:has-text("Khách không đồng ý")'); quet(pg); mo(pg)
        check(T("G3 bé cũ, hôm nay khách không đồng ý -> hết nhắc"), not ten(pg) and len(pg.evaluate("babies()")) == 1, ten(pg))
        pg.evaluate("newConsult()"); pg.evaluate(QUET, ["Bong", "0912345678", pg.evaluate("babies()[0].ngaySinh")]); quet(pg); lui_ngay(pg, 30)
        check(T("G3 lần sau đồng ý lại -> nhắc lại bình thường"), ten(pg) == ["Bong"], ten(pg))
        # đổi ý ngay trong phiên: xem kết quả rồi quay lại bấm không đồng ý
        nap(pg, [], []); pg.evaluate("newConsult()"); pg.evaluate(QUET, ["Doi Y", "0912345679", iso(-200)]); quet(pg)
        pg.evaluate("()=>{S.step=1;render()}"); pg.click('.chip:has-text("Khách không đồng ý")'); quet(pg); SYNC.clear(); lui_ngay(pg, 45); pg.evaluate("growthFlush()"); pg.wait_for_timeout(500)
        check(T("G3 đổi ý trong cùng phiên -> không bao giờ vào danh sách gọi"), not ten(pg) and "Doi Y" not in pg.evaluate("document.getElementById('view').innerText"), ten(pg))
        check(T("G3 đổi ý trong cùng phiên -> thôi gửi số đo về hệ thống"), not SYNC, SYNC[:1])
        pg.evaluate("localStorage.removeItem('wt_npp_token')")

        # ---------- G4 đã gọi / hẹn lại ----------
        D2 = tach([be("K1", "Khach Mot", 30, 200), be("K2", "Khach Hai", 31, 200)]); nap(pg, *D2)
        hang(pg, "K1", "Đã gọi"); mo(pg)
        check(T("G4 Đã gọi, tải lại app: xuống cuối, còn 1 khách cần gọi"), ten(pg) == ["Khach Hai", "Khach Mot"] and "1 khách" in chu(pg) and "Đã gọi · nhắc lại" in chu(pg), chu(pg))
        hen = pg.evaluate("lsGet('wt_nhac_v1',{}).K1.hen"); check(T("G4 Đã gọi: nhắc lại sau đúng một kỳ (30 ngày)"), hen == iso(30), hen)
        hang(pg, "K1", "Hoàn tác"); mo(pg); check(T("G4 Hoàn tác, tải lại app: trở lại danh sách"), ten(pg) == ["Khach Mot", "Khach Hai"] and "2 khách" in chu(pg), chu(pg))
        hang(pg, "K1", "Hẹn lại"); hang(pg, "K1", "3 ngày"); mo(pg)
        check(T("G4 Hẹn lại 3 ngày, tải lại app: rời hôm nay, chấm sang ngày thứ 4"), ten(pg) == ["Khach Hai"] and cham(pg) == [1, 0, 0, 1, 0, 0, 0], (ten(pg), cham(pg)))
        pg.click(f'#hmlich [data-ngay="{iso(3)}"]'); check(T("G4 bấm ngày hẹn lại thấy khách đó"), ten(pg) == ["Khach Mot"], ten(pg))
        nap(pg, *tach([be(f"N{i}", f"Khach {i}", 30 + i, 200) for i in range(5)])); hang(pg, "N0", "Đã gọi")
        check(T("G4 danh sách dài: vừa bấm Đã gọi vẫn thấy ngay nút Hoàn tác"), ten(pg) == ["Khach 1", "Khach 2", "Khach 3", "Khach 0"] and "Xem thêm 1 khách" in chu(pg), chu(pg))
        pg.click(f'#hmlich [data-ngay="{iso(3)}"]'); pg.evaluate("setTab('sanpham');setTab('home')"); check(T("G4 rời Trang chủ rồi về: lại là hôm nay"), "Cần gọi hôm nay" in chu(pg), chu(pg)[:60])
        nap(pg, *D2, nhac={"K1": {"do": iso(-60), "hen": iso(20), "goi": ""}}); check(T("G4 có lần đo mới: ghi chú của lần đo cũ hết hiệu lực"), "Khach Mot" in ten(pg), ten(pg))
        nap(pg, *D2); pg.evaluate("()=>{lsSet=function(){return false};__t.length=0}"); hang(pg, "K1", "Đã gọi")
        check(T("G4 máy không lưu được: báo rõ, khách vẫn trong danh sách"), any("CHƯA lưu" in t for t in pg.evaluate("__t")) and "Đã gọi · nhắc lại" not in chu(pg), (pg.evaluate("__t"), chu(pg)))

        # ---------- G5 trống / hỏng ----------
        nap(pg, [], []); check(T("G5 không có ai: một dòng + nút tư vấn"), "Không có khách tới hẹn cân đo." in chu(pg) and "Không đọc được" not in chu(pg), chu(pg))
        pg.click("#hmgoi .hm-them"); check(T("G5 nút đó mở phiên tư vấn mới"), pg.evaluate("[S.tab,S.step]") == ["tuvan", 1])
        for hu in ("5", "{hong"):
            nap(pg, hu, "[]"); check(T(f"G5 hồ sơ bé hỏng ({hu}): nói không đọc được, không nói 'không có khách'"), "Không đọc được" in chu(pg) and "Không có khách" not in chu(pg), chu(pg))
        ok = be("R1", "Con Song", 30, 200); nap(pg, [None, {}, {"id": "z"}, ok[0], dict(ok[0], id="R2", ngaySinh="hom qua")], [None, {}, {"babyId": "R1"}, ok[1], {"babyId": "R1", "ngayDo": "xx"}, {"babyId": "R1", "ngayDo": "2999-01-01"}])
        check(T("G5 dữ liệu rác lẫn dữ liệu thật: vẫn ra đúng khách thật"), ten(pg) == ["Con Song"], ten(pg))
        nap(pg, *tach([be("H1", '<img src=x onerror=window.__x=1>\'")', 30, 200)])); hang(pg, "H1", "Đã gọi")
        check(T("G5 tên có ký tự lạ: hiện nguyên chữ, không chạy mã, bấm vẫn ăn"), pg.evaluate("window.__x===undefined") and "Đã gọi · nhắc lại" in chu(pg), chu(pg))

        # ---------- G6 hình ----------
        nap(pg, *tach([be("V1", "Nguyen Hoang Gia Bao Han Tran", 30, 200), be("V2", "Bé", 180, 2000), be("V3", "Minh", 95, 900), be("V4", "An", 40, 200), be("V5", "Mai", 28, 200)]))
        check(T("G6 thứ tự: khối đầu, Cần gọi, nhiệm vụ, lối tắt"), pg.evaluate("(()=>{var y=['.hm-dau','#hmgoi','#hmnv','.qg-grid'].map(s=>document.querySelector(s).getBoundingClientRect().top);return y.every((v,i)=>!i||v>y[i-1])})()"))
        lt = pg.evaluate("[...document.querySelectorAll('.qg-l')].map(e=>e.textContent)")
        check(T("G6 lối tắt đủ 8 mục, bỏ 3 mục đã có ở thanh dưới"), sorted(lt) == sorted(["Tăng trưởng", "Lên đơn", "Ưu đãi", "Tài liệu", "Quiz", "Cảm nhận", "Thiện nguyện", "Cá nhân"]), lt)
        check(T("G6 nhiệm vụ gọn 1 dòng"), "Thưởng" not in pg.inner_text("#hmnv") and pg.evaluate("document.getElementById('hmnv').offsetHeight") <= 64, pg.inner_text("#hmnv"))
        pg.click(".hm-nv"); nv = pg.inner_text("#hmnv")
        check(T("G6 bấm mở: đủ 3 nhiệm vụ ngày + 3 nhiệm vụ tuần + thưởng"), all(x in nv for x in ("Tư vấn 1 khách", "Chơi 1 phiêu lưu Học viện", "Chốt 1 đơn", "+30 XP", "/15", "/8", "/5", "+100 XP")), nv)
        pg.click('[data-be="V1"] button:has-text("Hẹn lại")')
        for w, hh in ((390, 844), (360, 640), (820, 1180)):
            pg.set_viewport_size({"width": w, "height": hh}); pg.wait_for_timeout(200); o = pg.evaluate(DO); co = [float(x[:-2]) for x in o["co"]]
            check(T(f"G6 {w}px: ≤ 5 cỡ chữ, nhỏ nhất ≥ 12"), len(co) <= 5 and min(co) >= 12, o["co"]); check(T(f"G6 {w}px: ≤ 3 kiểu bo góc"), len(o["bo"]) <= 3, o["bo"])
            check(T(f"G6 {w}px: mọi nút ≥ 44 px, không tràn ngang"), not o["nho"] and o["tran"] <= 0, (o["nho"], o["tran"]))
        check(T("G6 linh vật nổi ẩn ở Trang chủ"), pg.evaluate("getComputedStyle(document.getElementById('fab')).display") == "none")
        pg.click(".home-av"); pg.wait_for_timeout(300); check(T("G6 bấm linh vật ở khối đầu mở trợ lý"), pg.evaluate("!!asstOpen")); pg.evaluate("closeAsst()"); pg.wait_for_timeout(450)
        pg.evaluate("setTab('sanpham')"); check(T("G6 màn khác vẫn có linh vật nổi"), pg.evaluate("getComputedStyle(document.getElementById('fab')).display") != "none")
        pg.evaluate("setTab('home')"); pg.click(".start-cta"); check(T("G6 nút lớn mở phiên tư vấn mới"), pg.evaluate("[S.tab,S.step,S.consent]") == ["tuvan", 1, None])
        check(T("không lỗi JS"), not errs, errs); b.close()

print(f"TỔNG {sum(res)} / {len(res)}"); shutil.rmtree(d, ignore_errors=True); sys.exit(0 if all(res) else 1)
