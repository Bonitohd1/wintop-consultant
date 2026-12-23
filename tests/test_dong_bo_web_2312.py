# -*- coding: utf-8 -*-
"""Phép thử Wintop — ĐỒNG BỘ VỚI WEB wintop.vn (23/12/2026). Các mục đã chốt trên web phải đúng y trong app:
  C1 Canxi Gold: có đủ ở danh mục, trang chi tiết (số theo nhãn 1001/NUTRIKING/2026), so sánh, tồn kho, lên đơn, trợ lý; ảnh nào cũng mở được
  C2 tư vấn loãng xương: chỉ gợi ý MỘT loại canxi; Nano hết hàng thì đổi sang Canxi Gold
  L1 liên hệ: một số 0866 903 788, đúng Zalo OA / địa chỉ / email như web; không còn số 024 ở bất kỳ đâu
  K1 chương trình 2027 theo ngày: sắp diễn ra -> hiện tại -> đã kết thúc; app tự mở đúng năm
  G1 tên giải như giấy chứng nhận · N1 nhà máy Aiwado / Nutribiz · Q1 khách tự quét QR: Baby, BA, Kao IQ, Diabet mời hỏi tư vấn viên
  T1 công dụng theo hồ sơ (không "mới ốm dậy", "hấp thu tốt hơn", "chống viêm")
    python tests/test_dong_bo_web_2312.py            -> phải ĐẠT
    MUT=<kiểu> python tests/test_dong_bo_web_2312.py -> phải SAI (MUTS)"""
import functools, http.server, json, os, re, shutil, socketserver, sys, tempfile, threading
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MUT = os.environ.get("MUT", ""); res = []


def check(n, ok, det=""):
    res.append(bool(ok)); print(("OK   " if ok else "FAIL ") + n + ("" if ok else "  " + str(det)[:300]))


d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in (".git", "tests", "node_modules", "test app"): continue
    sp = os.path.join(SRC, it); (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))
idx = os.path.join(d, "index.html"); h = open(idx, encoding="utf-8").read()
MUTS = {
    "thieu_gold": ('{ id:"canxigold"', '{ id:"canxigoldx"'),
    "sai_so": ("Canxi 521/241,7mg", "Canxi 615/277,9mg"),
    "goi_y_ca_hai": ('return {prods:[k],b:', 'return {prods:["canxinano","canxigold"],b:'),
    "khong_doi_khi_het": ('?"canxigold":"canxinano"; }', '?"canxinano":"canxinano"; }'),
    "so_024": ('hot:"0866 903 788"', 'hot:"0247 300 0000"'),
    "nam_cung": ('promoYear:(nowISO()>="2027-01-01"?"2027":"2026")', 'promoYear:"2026"'),
    "khach_thay_ba": ('GUEST_QR_HIDE=["baby","kaoiq","ba","diabet"]', 'GUEST_QR_HIDE=["baby","kaoiq"]'),
    "kiot_nham": ('canxinano:"canxi nano"', 'canxinano:"canxi"'),
    "cau_cu": ('gold:"Canxi, Photpho kết hợp', 'gold:"Canxi Nano hạt siêu nhỏ — hấp thu tốt hơn canxi thường. Canxi, Photpho kết hợp'),
    "noi_bat_tre_em": ('H_NOIBAT=["suregold",', 'H_NOIBAT=["baby","suregold",'),
    "phong_chu": (' button,input,select,textarea{ font-family:var(--fb); }', ''),
    "nut_nho": ("qb='width:44px;height:44px;padding:0;", "qb='width:32px;height:32px;"),
    "qua_hen": ('aria-label="Chương trình ưu đãi" onclick="', 'aria-label="Chương trình ưu đãi" data-x="'),
    "anh_cat_khach": ("var hero=pimg(p.id);", "var hero='assets/products/'+p.id+'.png';"),
    "anh_cat_noi_bat": ("<img src=\"'+pimg(x[0])", "<img src=\"'+pcutSrc(x[0])"),
    "nha_may": ('aiwado_iso22000_2028.jpg', 'aiwado1.jpg'),
}
if MUT:
    if MUT not in MUTS: sys.exit("[DUNG] MUT lạ: " + MUT)
    a, b_ = MUTS[MUT]
    if a not in h: sys.exit("[DUNG] không cài được kiểu lỗi " + MUT)
    h = h.replace(a, b_)
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"; SENT = []
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}


def router(r):
    u = r.request.url
    if u.startswith(URL): return r.continue_()
    if "api.wintop.vn" in u:
        if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=CORS)
        if u.endswith("/orders") and r.request.method == "POST": SENT.append(json.loads(r.request.post_data or "{}"))
        return r.fulfill(status=200, content_type="application/json", headers=CORS, body='{"ok":true}')
    return r.abort()


def fresh(ctx, errs, path="", day=None):
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.route("**/*", router)
    if day: pg.clock.set_fixed_time(day)
    pg.goto(URL); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('wt_seen_guide','1')}")
    pg.goto(URL + ("?r=1" + path if path else "")); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{window.startTour=function(){};window.tourStep=function(){};['splash','tourbd','tourpop'].forEach(i=>{var s=document.getElementById(i);if(s)s.remove()})}")
    return pg


TXT = "document.getElementById('view').innerText"
IMGS = """async()=>{const o=[];for(const i of document.querySelectorAll('#view img')){i.loading='eager';if(!i.complete)await new Promise(r=>{i.onload=i.onerror=r;setTimeout(r,4000)});const cs=i.parentNode&&getComputedStyle(i.parentNode).display;if(!i.naturalWidth)o.push(i.getAttribute('src')+' '+cs)}return o}"""
REC = """hist=>{resetTV();S.user.obj='adult';S.user.gender='nu';S.user.hist=[];S.m={age:'60',w:'55',h:'158'};['age','w','h'].forEach(k=>{var i=document.getElementById(k);if(i)i.value=S.m[k]});S.cls={status:'normal'};S.needs=['Loãng xương'];return buildRec()}"""

with sync_playwright() as p:
    for eng in ("chromium", "webkit"):
        T = lambda s: f"[{eng}] {s}"; errs = []
        b = getattr(p, eng).launch(); ctx = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block")
        pg = fresh(ctx, errs)
        # ---------- C1 ----------
        pg.evaluate("setTab('sanpham')"); pg.wait_for_timeout(500)
        check(T("C1 danh mục có Canxi Gold và Canxi Nano"), "Wintop Canxi Gold" in pg.evaluate(TXT) and "Wintop Canxi Nano" in pg.evaluate(TXT))
        pg.evaluate("document.querySelector('#view .pcat:nth-child(2)').click()"); pg.wait_for_timeout(300)
        t = pg.evaluate("[...document.querySelectorAll('#view .pcard-t')].map(e=>e.innerText)")
        check(T("C1 lọc Người lớn: Canxi Gold nằm trong nhóm"), "Wintop Canxi Gold" in t, t)
        if "Wintop Canxi Gold" in t:
            pg.locator("#view .pcard", has_text="Wintop Canxi Gold").first.click(); pg.wait_for_timeout(600)
            t = pg.evaluate(TXT)
            check(T("C1 chi tiết: cách pha theo nhãn 46,4 g · 170 ml · 205 ml · 205,8 kcal"), all(x in t for x in ("46,4 g", "170 ml", "205 ml", "205,8 kcal", "3 ly mỗi ngày")), t[:400])
            check(T("C1 chi tiết: cảnh báo dị ứng dầu cá, đậu nành + chọn một loại canxi"), "dầu cá" in t and "không dùng cùng lúc" in t)
            bad = pg.evaluate(IMGS); check(T("C1 chi tiết: ảnh nào cũng mở được"), [x for x in bad if "sale.jpg" not in x] == [], bad)
            f = pg.evaluate("P('canxigold').facts"); check(T("C1 số dinh dưỡng đúng nhãn"), all(x in f for x in ("443,5/205,8", "521/241,7mg", "15,96/7,41g", "150/69,6IU", "28,5/13,22mg")), f)
            check(T("C1 không tràn ngang"), pg.evaluate("document.documentElement.scrollWidth<=innerWidth"))
            pg.evaluate("S.cart={};cartAdd('canxigold',2);setTab('makeorder')"); pg.wait_for_timeout(400)
            v = pg.evaluate(TXT); check(T("C1 lên đơn được Canxi Gold, không hiện giá"), "Canxi Gold" in v and not re.search(r"\d[\d.]*\s?(đ|₫|VNĐ)", v), v[:300])
        kv = pg.evaluate("()=>{KV_PRODS=[{code:'G',name:'Wintop Canxi Gold 900g'},{code:'N',name:'Wintop Canxi Nano 900g'}];return [kvMatchCode('canxinano'),kvMatchCode('canxigold')]}")
        check(T("C1 KiotViet: Nano và Gold không nhận nhầm mã nhau"), kv == ["N", "G"], kv)
        a = pg.evaluate("asstAnswer?asstAnswer('canxi gold'):''") if pg.evaluate("typeof asstAnswer==='function'") else pg.evaluate("(asstProd('canxi gold')||{}).name")
        check(T("C1 trợ lý nhận ra Canxi Gold"), "Canxi Gold" in str(a), a)
        # ---------- M1: trang chủ + phông + nút ----------
        pg.evaluate("S.cart={};setTab('home')"); pg.wait_for_timeout(300)
        hp = pg.evaluate("[...document.querySelectorAll('#view .hcard-t')].map(e=>e.innerText)")
        an = pg.evaluate("""()=>{openPresent();const r=PRODUCTS.filter(p=>GUEST_HIDE.indexOf(p.id)<0).map(p=>{presProd(p.id);return document.querySelector('.pres-hero img').getAttribute('src')});closeOvl();
          const d=document.createElement('div');d.innerHTML=hlCarousel();return r.concat([...d.querySelectorAll('img')].map(e=>e.getAttribute('src')))}""")
        check(T("A1 màn khách xem + dải Nổi bật: ảnh ĐỦ NỀN (.jpg), không ảnh tách nền"), len(an) >= 11 and all(x.endswith(".jpg") for x in an), an)
        check(T("M1 trang chủ Sản phẩm nổi bật: có Canxi Gold, không SP trẻ em, không nhãn HOT"), "Wintop Canxi Gold" in hp and not [x for x in hp if re.search("Baby|BA$|Kao|Colostrum", x)] and "HOT" not in pg.evaluate(TXT), hp)
        pg.evaluate("document.querySelector('.hb-gift').click()"); pg.wait_for_timeout(300)
        check(T("M1 nút quà mở thẳng Chương trình ưu đãi, không phải lời hẹn 'sắp ra mắt'"), pg.evaluate("S.tab") == "km" and "SẮP RA MẮT" not in pg.evaluate("document.body.innerText").upper(), pg.evaluate("S.tab"))
        ph = pg.evaluate("""()=>{const o=[];for(const t of ['home','sanpham','makeorder','profile','km','hoidap']){S.openProd=t==='sanpham'?'canxigold':null;setTab(t);S.openProd=t==='sanpham'?'canxigold':null;render();for(const e of document.querySelectorAll('body *')){if([...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim())&&e.getBoundingClientRect().width&&!/Be Vietnam/.test(getComputedStyle(e).fontFamily.split(',')[0]))o.push(t+' '+e.tagName+'.'+e.className)}}S.openProd=null;return [...new Set(o)]}""")
        check(T("M1 một phông chữ cho mọi màn"), not ph, ph[:5])
        pg.evaluate("S.cart={ba:1,canxigold:1};setTab('makeorder')"); pg.wait_for_timeout(300)
        nb = pg.evaluate("[...document.querySelectorAll('#view button')].filter(b=>/^[−+]$/.test(b.innerText.trim())).map(b=>[b.offsetWidth,b.offsetHeight])")
        check(T("M1 nút − / + lên đơn ≥ 44px"), len(nb) == 4 and all(x[0] >= 44 and x[1] >= 44 for x in nb), nb)
        # ---------- C2 ----------
        pg.evaluate("()=>localStorage.removeItem(STOCK_KEY)"); r = pg.evaluate(REC)
        check(T("C2 loãng xương: gợi ý đúng 1 loại, mặc định Canxi Nano"), r["prods"] == ["canxinano"] and "chọn một loại" in r["b"], r["prods"])
        pg.evaluate("()=>localStorage.setItem(STOCK_KEY,JSON.stringify({items:{canxinano:0,canxigold:8}}))"); r = pg.evaluate(REC)
        check(T("C2 Nano hết hàng, Gold còn -> gợi ý Canxi Gold và nói rõ lý do"), r["prods"] == ["canxigold"] and "đang hết hàng" in r["b"], r["prods"])
        pg.evaluate("()=>localStorage.setItem(STOCK_KEY,JSON.stringify({items:{canxinano:0,canxigold:0}}))"); r = pg.evaluate(REC)
        check(T("C2 cả hai hết hàng -> giữ Canxi Nano"), r["prods"] == ["canxinano"], r["prods"]); pg.evaluate("()=>localStorage.removeItem(STOCK_KEY)")
        # ---------- L1 ----------
        pg.evaluate("openAcc()"); pg.wait_for_timeout(300)
        lk = pg.evaluate("[...document.querySelectorAll('#ovl [data-lh] a')].map(a=>a.getAttribute('href'))"); o = pg.evaluate("document.getElementById('ovl').innerText")
        check(T("L1 Tài khoản: gọi CSKH + Zalo OA như web"), lk == ["tel:0866903788", "https://zalo.me/752285893005782678"] and "0866 903 788" in o, lk)
        check(T("L1 địa chỉ + email Maison Health"), "38, ngõ 156 Hồng Mai" in o and "marketing@maisonhealth.vn" in o)
        ht = pg.evaluate("[...document.querySelectorAll('#ovl [data-lh] a')].map(a=>a.getBoundingClientRect().height)"); check(T("L1 hai nút ≥ 44px"), all(x >= 44 for x in ht), ht)
        pg.evaluate("closeOvl()"); pg.wait_for_timeout(600)   # đóng hộp có lùi lịch sử (không đồng bộ)
        # ---------- G1 / N1 / T1 ----------
        q = pg.evaluate("JSON.stringify(QUIZ)"); check(T("G1 đố vui: tên giải như giấy chứng nhận"), "Asia’s Top Brands Award 2024" in q and "Asia Top Brand Awards" not in q)
        nm = {}
        for i in ("suregold", "canxigold", "colostrum"):
            pg.evaluate("i=>{S.openProd=i;setTab('sanpham');S.openProd=i;render()}", i); pg.wait_for_timeout(250)
            nm[i] = pg.evaluate("()=>{var e=document.querySelector('#view [data-nm]');return e?e.dataset.nm+'|'+e.innerText+'|'+[...document.querySelectorAll('#view img')].map(x=>x.getAttribute('src')).filter(s=>/_cert/.test(s)).join(','):''}")
        check(T("N1 bột người lớn: Aiwado, Cụm công nghiệp, xã Thường Tín + ISO còn hạn"), all(nm[i].startswith("aiwado|") and "Cụm công nghiệp" in nm[i] and "aiwado_iso22000_2028" in nm[i] for i in ("suregold", "canxigold")), nm)
        check(T("N1 Colostrum: Nutribiz"), nm["colostrum"].startswith("nutribiz|"), nm["colostrum"])
        cu = pg.evaluate("PRODUCTS.map(p=>[p.tag,p.gold,p.claims.join(' ')].join(' ')).join('\\n')+JSON.stringify(SCI)+JSON.stringify(CMPX)")
        check(T("T1 không còn câu công dụng ngoài hồ sơ"), not [w for w in ("mới ốm dậy/hậu phẫu", "hấp thu tốt hơn", "chống viêm", "Protein đậu nành cao", "bảo vệ xương & mạch máu") if w in cu], cu[:100])
        # ---------- Q1 ----------
        for i, hid in (("ba", 1), ("diabet", 1), ("baby", 1), ("kaoiq", 1), ("canxigold", 0), ("suregold", 0), ("colostrum", 0)):
            g = fresh(ctx, errs, "#sp=" + i); t = g.evaluate(TXT); im = g.evaluate("document.querySelectorAll('#view img').length")
            check(T(f"Q1 khách quét QR {i}: {'mời hỏi tư vấn viên' if hid else 'xem được'}"), ("Vui lòng hỏi tư vấn viên" in t and im == 0 and "0866 903 788" in t) if hid else ("Vui lòng hỏi tư vấn viên" not in t and im > 0), t[:160])
            if i == "diabet": check(T("Q1 Diabet: không gọi nhầm là sản phẩm cho trẻ nhỏ"), "trẻ nhỏ" not in t.split("Gọi tư vấn")[0], t[:200])
            g.close()
        # ---------- K1 ----------
        for day, yr, st27, bell in (("2026-12-23T09:00:00", "2026", "sắp diễn ra", "Ưu đãi 2026 đang chạy"), ("2027-01-05T09:00:00", "2027", "hiện tại", "Ưu đãi 2027 đang chạy"), ("2028-01-10T09:00:00", "2027", "đã kết thúc", "")):
            g = fresh(ctx, errs, "&k=1", day); g.evaluate("setTab('km')"); g.wait_for_timeout(300)
            check(T(f"K1 {day[:10]}: mở đúng năm {yr}"), g.evaluate("S.promoYear") == yr, g.evaluate("S.promoYear"))
            g.evaluate("S.promoYear='2027';render()"); t = g.evaluate(TXT); bad = g.evaluate(IMGS)
            check(T(f"K1 {day[:10]}: 2027 {st27}; 10 + 40 nhẫn vàng, gần 1,2 tỷ, đổi thưởng 14/02/2028"), st27 in t and "Rước Thần Tài".lower() in t.lower() and "gần 1,2 tỷ" in t and "14/02/2028" in t and not bad, (t[:300], bad))
            nt = [x for x in g.evaluate("allNotifs().map(n=>n.t)") if x.startswith("Ưu đãi")]; check(T(f"K1 {day[:10]}: chuông ưu đãi đúng năm"), nt == ([bell] if bell else []), nt); g.close()
        check(T("Không lỗi JavaScript"), not errs, errs[:3]); b.close()

# ---------- L1: quét chữ toàn bộ mã nguồn ----------
src = re.sub(r"/\*.*?\*/", "", h, flags=re.S)
check("L1 không còn số 024 / 0243 / 0247 trong app", not re.search(r"\b024[37]?[ .]\d{3}|\b024\d{7,8}\b", src))
check("L1 không còn địa chỉ / tên miền công ty cũ", "isopharma.vn" not in src and "Kim Ngưu" not in src)
print(f"\nTỔNG {sum(res)} / {len(res)}")
sys.exit(0 if all(res) else 1)
