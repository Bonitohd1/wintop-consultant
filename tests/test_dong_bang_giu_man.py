# -*- coding: utf-8 -*-
"""Đóng bảng nổi thì Ở YÊN màn đang xem; Back lùi đúng một nhịp (27/12/2026).
TỪNG SAI: ở bước 3 tư vấn mở bảng rồi đóng -> về bước 2; đóng bảng rồi bấm ngay màn khác -> bị kéo lại; nút trong bảng mở màn khác rồi Back -> Trang chủ.
Chỉ lộ trên máy kiểm chậm (test_don_dong_bo_2212 chết ở màn Biểu đồ). Kiểm ngược: MUT=khong_dem | khong_ghi_lai | mo_coi."""
import os, sys, pathlib
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding="utf-8")
SRC = (pathlib.Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf-8")
M = os.environ.get("MUT", "")
def pha(a, b):
    global SRC
    assert SRC.count(a) == 1, (SRC.count(a), a); SRC = SRC.replace(a, b)
if M == "khong_dem": pha("{ lui++; try{ history.back(); }catch(e){ lui--; } }", "{ try{ history.back(); }catch(e){} }")
elif M == "khong_ghi_lai": pha("lui--; try{ veMuc(ev.state); }catch(e){} return;", "lui--; return;")
elif M == "mo_coi": pha('if(st&&st.ovl){ try{ history.back(); }catch(e){} return; }', "")
elif M: sys.exit("MUT lạ: " + M)
ok = n = 0
def check(ten, dat, them=""):
    global ok, n
    n += 1; ok += bool(dat)
    print(("OK   " if dat else "FAIL ") + ten + ("" if dat else f"  | {them}"))
MO, DONG = "openGuide()", "closeOvl()"
with sync_playwright() as p:
    for eng in ("chromium", "webkit"):
        b = getattr(p, eng).launch(); errs = []
        c = b.new_context(viewport={"width": 390, "height": 800}, has_touch=True, service_workers="block")
        c.route("**/*", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=SRC) if r.request.url == "https://thu.test/" else r.abort())
        pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        ovl = lambda: pg.evaluate("document.getElementById('ovl').innerHTML.length>0")
        man = lambda: pg.evaluate("S.tab+(S.tab==='tuvan'?':'+S.step:'')+(S.tab==='sanpham'&&S.openProd?':'+S.openProd:'')")
        def lam(js, cho=250): pg.evaluate("()=>{" + js + "}"); pg.wait_for_timeout(cho)
        def back(cho=500): pg.evaluate("history.back()"); pg.wait_for_timeout(cho)
        def moi():
            pg.goto("about:blank"); pg.goto("https://thu.test/"); lam("localStorage.setItem('wt_seen_guide','1');window.startTour=function(){};window.tourStep=function(){}", 500)
        T = lambda s: f"[{eng}] {s}"

        moi(); lam("setTab('tuvan')"); lam("S.step=2;render()"); lam("S.step=3;render()"); lam(MO)
        check(T("bảng hướng dẫn mở thật"), ovl())
        lam(DONG, 600); check(T("bước 3 tư vấn: đóng bảng vẫn ở bước 3"), man() == "tuvan:3" and not ovl(), man())
        lam(MO); lam(DONG, 600); check(T("mở / đóng lần nữa vẫn ở bước 3"), man() == "tuvan:3", man())
        back(); check(T("Back từ bước 3 -> bước 2"), man() == "tuvan:2", man())
        lam(MO); back(); check(T("Back khi bảng đang mở: chỉ đóng bảng"), man() == "tuvan:2" and not ovl(), man())
        back(); check(T("Back tiếp -> bước 1"), man() == "tuvan:1", man())
        back(); check(T("Back tiếp -> Trang chủ"), man() == "home", man())

        moi(); lam("setTab('sanpham')"); lam("S.openProd=PRODUCTS[0].id;render()"); sp = man(); lam(MO); lam(DONG, 600)
        check(T("chi tiết sản phẩm: đóng bảng vẫn ở sản phẩm đó"), ":" in sp and man() == sp, (sp, man()))
        back(); check(T("Back -> danh sách sản phẩm"), man() == "sanpham", man())

        # history.back() đang chờ mà đã sang màn khác: microtask chen đúng khe đó (người bấm nhanh / máy chậm)
        moi(); lam("setTab('sanpham')"); lam(MO)
        lam(DONG + ";return new Promise(r=>Promise.resolve().then(()=>0).then(()=>{setTab('growth');r()}))", 700)
        check(T("đóng bảng rồi bấm ngay Biểu đồ: ở lại Biểu đồ"), man() == "growth" and pg.locator("#view .sec-l").count() > 0, man())
        back(700); check(T("rồi Back -> Sản phẩm"), man() == "sanpham", man())

        moi(); lam("setTab('sanpham')"); lam(MO); lam(DONG + ";setTab('growth')", 500)
        check(T("nút trong bảng mở Biểu đồ"), man() == "growth", man())
        back(700); check(T("rồi Back -> Sản phẩm, không rơi về Trang chủ"), man() == "sanpham", man())

        moi(); lam("setTab('sanpham')"); lam(MO)
        lam(DONG + ";return new Promise(r=>Promise.resolve().then(()=>0).then(()=>{" + MO + ";r()}))", 700)
        check(T("đóng rồi mở bảng khác ngay: bảng sau còn mở"), ovl()); back()
        check(T("Back đóng bảng sau, vẫn ở Sản phẩm"), man() == "sanpham" and not ovl(), man())
        check(T("không lỗi JavaScript"), not errs, errs[:2]); b.close()
print(f"TỔNG {ok} / {n}"); sys.exit(ok != n)
