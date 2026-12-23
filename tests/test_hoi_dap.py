# -*- coding: utf-8 -*-
"""Phép thử Wintop — tab Hỏi-Đáp (bản biên tập 06/12/2026 chiều) từ tệp "Câu hỏi CSKH" của Isopharma (28 câu × 5 phần).
Hai yêu cầu kéo nhau, phép thử giữ CẢ HAI:
  - Bên A (Sheet "Nội dung sản phẩm", tab 16/7): "AI tự rút gọn nội dung không đầy đủ" -> KHÔNG được mất chữ nào của tệp;
  - anh Đức 06/12: "không phải bê y nguyên và cần tối ưu nữa, về cả trình bày, trải nghiệm" -> biên tập + trình bày lại.
Kiểm (Chromium + WebKit, 390 px và 320 px):
  A. dữ liệu: bản biên tập = tidy(chữ gốc) và MỌI chữ gốc còn đủ, đúng thứ tự (tools/cau_hoi_cskh_goc.json = chữ trích từ tệp);
     hết lỗi gõ; không lộ dấu loại dòng ("» ", "## ") ra màn hình
  B. màn: đủ 28 câu đúng thứ tự; mở TỪNG câu — các phần đúng thứ tự + đúng tên cột, chữ mỗi dòng trùng dữ liệu; phần trống không vẽ
  C. trải nghiệm: thanh 5 bước bấm tới đúng phần (đọc vị trí thật); tích câu đã hỏi + bộ đếm; nút Chép chép ĐÚNG câu nói;
     "Câu tiếp" mở câu kế; chip nhóm đúng tên + số; tìm / tô mọi chỗ khớp / "Có trong"; trợ lý trả "Hướng xử lý" đủ chữ
  D. vùng chạm ≥ 44 px, không tràn ngang, không lỗi mã trang
    python tests/test_hoi_dap.py              -> phải ĐẠT
    MUT=<kiểu> python tests/test_hoi_dap.py   -> phải SAI: rut_gon (bỏ 1/2 gạch đầu dòng phần Xử lý), bo_nguyen_tac (không vẽ phần 5),
       to_dau (chỉ tô chỗ khớp đầu), cu (bản 13 câu AI rút gọn có Diabet), bo_buoc (thanh 5 bước không cuộn tới), khong_tick (tích không
       đổi trạng thái), chep_sai (Chép cả phần thay vì 1 câu), lo_dau (lộ dấu loại dòng),
       bo_lien_quan (mất 'Xem thêm câu liên quan'), bong_bong (linh vật bật bong bóng chào đè chữ ở tab Hỏi-Đáp)
Chặn mọi lời gọi ra ngoài: không ghi gì lên máy chủ thật."""
import functools, http.server, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading, unicodedata
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(SRC, "tools"))
import cskh_qa  # noqa: E402  (luật biên tập — một nguồn với script sinh dữ liệu)

MUT = os.environ.get("MUT", "")
DATA = json.load(open(os.path.join(SRC, "tools", "cau_hoi_cskh.json"), encoding="utf-8"))
RAW = json.load(open(os.path.join(SRC, "tools", "cau_hoi_cskh_goc.json"), encoding="utf-8"))
SEC = [("k", "Câu hỏi khai thác thông tin ban đầu"), ("n", "Giải thích nguyên nhân thường gặp"), ("x", "Hướng xử lý"),
       ("e", "Kết thúc cuộc tư vấn"), ("r", "Nguyên tắc cần giữ")]
MK = re.compile(r"^(» |\? |## |- |\+ |! )")
res = []


def check(n, ok, det=""):
    res.append(bool(ok)); print(("OK   " if ok else "FAIL ") + n + ("" if ok else "  " + str(det)[:300]))


def plain_lines(s):
    return [MK.sub("", l) for l in (s or "").split("\n") if l]


# ---------- A. dữ liệu ----------
bad = []
for x, r in zip(DATA, RAW):
    for key, lab in SEC:
        used = set()
        got, dropped = cskh_qa.tidy(key, r[key], used)
        if got != x[key]: bad.append((x["stt"], key, "khác tidy(gốc)"))
        want = cskh_qa.words("\n".join(l for l in cskh_qa.fix_typos(r[key], set()).split("\n") if l.strip() not in dropped))
        if want != cskh_qa.words(x[key]): bad.append((x["stt"], key, "mất / lệch chữ"))
        if any(cskh_qa.norm_key(d).rstrip(":. ") not in cskh_qa.DROP for d in dropped): bad.append((x["stt"], key, "bỏ dòng không phải tiêu đề lặp"))
check("dữ liệu: bản biên tập = tidy(chữ gốc), mọi chữ gốc còn đủ, đúng thứ tự (chỉ bỏ tiêu đề lặp)", not bad and len(DATA) == len(RAW) == 28, bad[:4])
nw = sum(len(cskh_qa.words(x[k])) for x in DATA for k, _ in SEC)
check(f"dữ liệu: tổng {nw} từ (tệp ~16.000 từ, không bị cắt)", nw > 15000, nw)
blob = json.dumps([{k: v for k, v in x.items() if k != "q0"} for x in DATA], ensure_ascii=False)   # q0 = tên gốc của tệp, cố ý giữ để tìm theo câu cũ
check("dữ liệu: hết lỗi gõ đã biết (trừ tên gốc q0)", all(a not in blob for a, _ in cskh_qa.TYPO))
BY, NL = {x["stt"]: x for x in DATA}, chr(10)
# HD-03 (Anti 06/12): câu hỏi cụ thể nằm trong lời nói -> phải thành ô tích được; "Lưu ý:" giữa gạch đầu dòng -> khung lưu ý
emb = {2: "? Bé đã uống sữa từ hộp này chưa?", 4: "? Bé đã uống hộp nào trong số này chưa", 10: "? Hiện bé có bị sưng môi"}
check("dữ liệu: câu hỏi cụ thể trong lời nói (câu 2, 4, 10) đã tách thành ô tích được",
      all(any(l.startswith(v) for l in BY[s]["k"].split(NL)) for s, v in emb.items()), [s for s, v in emb.items() if not any(l.startswith(v) for l in BY[s]["k"].split(NL))])
check("dữ liệu: 'Lưu ý: uống một ít…' (câu 5) tách thành khung lưu ý", any(l.startswith("! Lưu ý: “uống một ít”") for l in BY[5]["x"].split(NL)))
check("dữ liệu: mỗi câu có nhóm + tên câu hỏi kết thúc '?'", all(x["g"] in dict(cskh_qa.GROUPS) and x["q"].endswith("?") for x in DATA))

# ---------- dựng bản thử (có thể cài lỗi) ----------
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
    mut('s=m?l.slice(t.length):l; if(!s)return;', 's=m?l.slice(t.length):l; if(!s||(key==="x"&&i%2&&t==="- "))return;')
elif MUT == "bo_nguyen_tac":
    mut('var secs=QA_SEC.filter(function(s){return x[s[0]];})', 'var secs=QA_SEC.filter(function(s){return x[s[0]]&&s[0]!=="r";})')
elif MUT == "to_dau":
    mut('while((i=d.indexOf(t,p))>=0){', 'if((i=d.indexOf(t,p))>=0){')
elif MUT == "cu":
    h = subprocess.run(["git", "show", "bb572b3:index.html"], cwd=SRC, capture_output=True, text=True, encoding="utf-8").stdout
elif MUT == "bo_buoc":
    mut('function qaGo(key){ var s=el("qa-s-"+key); if(!s)return;', 'function qaGo(key){ return;')
elif MUT == "khong_tick":
    mut('S.qaTick[id]=!S.qaTick[id]; b.classList.toggle("on",S.qaTick[id]);', '')
elif MUT == "chep_sai":
    mut('copyText(((x[key]||"").split("\\n")[i]||"").replace(QA_MK,""),', 'copyText(qaPlain(x[key]),')
elif MUT == "bo_lien_quan":
    mut("+((x.see||[]).length?", "+((0)?")
elif MUT == "bong_bong":
    mut("||S.tab==='hoidap')return;", ")return;"); mut("body.on-hoidap #fab .fab-hi{ display:none; }", "")
elif MUT == "lo_dau":
    mut('var m=l.match(QA_MK),t=m?m[1]:"",s=m?l.slice(t.length):l;', 'var m=l.match(QA_MK),t=m?m[1]:"",s=l;')
elif MUT: sys.exit("[DUNG] MUT lạ: " + MUT)
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"
BLOCKS = ".qa-say-t,.qa-ask > span:last-child,.qa-sub,.qa-li,.qa-li2,.qa-note > span,.qa-p"


def open_qa(pg):
    pg.evaluate("S.qaTerm='';S.qaGrp='all';S.qaOpen=-1;setTab('hoidap')"); pg.wait_for_timeout(400)


def has(pg, fn):
    return pg.evaluate(f"typeof {fn}==='function'")


with sync_playwright() as p:
    for eng, w in (("chromium", 390), ("webkit", 390), ("chromium", 320)):
        b = getattr(p, eng).launch()
        ctx = b.new_context(viewport={"width": w, "height": 760}, is_mobile=eng == "chromium", has_touch=True)
        ctx.add_init_script("try{localStorage.setItem('wt_seen_guide','1')}catch(e){}")
        errs = []; pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(URL) else r.abort())
        pg.goto(URL); pg.evaluate("()=>{window.startTour=function(){};window.tourStep=function(){};}"); pg.wait_for_timeout(2500)
        pg.evaluate("['splash','tourbd','tourpop'].forEach(i=>{var s=document.getElementById(i);if(s)s.remove()})")
        T = lambda s: f"[{eng} {w}] " + s
        open_qa(pg)
        qs = pg.evaluate("[...document.querySelectorAll('#qalist .qa-q .qa-tt')].map(b=>b.textContent)")
        check(T(f"đủ {len(DATA)} câu, đúng thứ tự, đúng tên câu"), qs == [x["q"] for x in DATA], (len(qs), qs[:2]))
        vt = pg.evaluate("document.getElementById('view').textContent")
        check(T('không còn "Diabet" trong Hỏi-Đáp'), "diabet" not in vt.lower())
        ok_open = has(pg, "qaOpenAt")
        if eng == "chromium" and w == 390 and ok_open:
            # B. mở TỪNG câu, so từng dòng
            bad, leak = [], []
            for i, x in enumerate(DATA):
                pg.evaluate(f"qaOpenAt({i})")
                # so CẢ kiểu dòng (lời nói / câu hỏi / tiêu đề / gạch đầu dòng / lưu ý / đoạn) lẫn chữ — một gạch đầu dòng rơi
                # thành đoạn văn vẫn đủ chữ, chỉ so chữ thì không thấy
                got = pg.evaluate("[...document.querySelectorAll('.qa-item.on .qa-sec')].map(s=>[s.querySelector('.qa-h > span:nth-child(2)').textContent,"
                                  f"[...s.querySelectorAll('{BLOCKS}')].map(e=>[e.classList.contains('qa-say-t')?'» ':e.parentNode.classList.contains('qa-ask')?'? ':"
                                  "e.classList.contains('qa-sub')?'## ':e.classList.contains('qa-li')?'- ':e.classList.contains('qa-li2')?'+ ':"
                                  "e.parentNode.classList.contains('qa-note')?'! ':'',e.textContent])])")
                want = [[lab, [[(MK.match(l).group(1) if MK.match(l) else ""), MK.sub("", l)] for l in x[key].split("\n") if l]] for key, lab in SEC if x[key]]
                got = [[g[0], [[k_, t.strip("“”") if k_ == "» " else t] for k_, t in g[1]]] for g in got]
                if got != want: bad.append((x["stt"], [g[0] for g in got], next(((g[1][:2], wv[1][:2]) for g, wv in zip(got, want) if g != wv), None)))
                tx = pg.evaluate("document.querySelector('.qa-item.on .qa-a').textContent")
                if re.search(r"(^|\n|>)\s*(» |## |\? )", tx) or "» " in tx or "## " in tx: leak.append(x["stt"])
            check(T("mở từng câu: phần đúng thứ tự + tên cột, chữ từng dòng trùng dữ liệu (phần trống không vẽ)"), not bad, bad[:2])
            check(T("không lộ dấu loại dòng ra màn hình"), not leak, leak[:5])
            # C. thanh 5 bước
            k3 = next(i for i, x in enumerate(DATA) if x["stt"] == 3)
            pg.evaluate(f"qaOpenAt({k3})"); pg.wait_for_timeout(300)
            nb = pg.evaluate("document.querySelectorAll('.qa-item.on .qa-steps button').length")
            check(T("câu đủ 5 phần có thanh 5 bước"), nb == 5, nb)
            if nb:
                pg.locator(".qa-steps button", has_text="Xử lý").click(); pg.wait_for_timeout(900)
                pos = pg.evaluate("(()=>{const n=document.querySelector('.qa-steps').getBoundingClientRect(),s=document.getElementById('qa-s-x').getBoundingClientRect();return [Math.round(n.bottom),Math.round(s.top)]})()")
                check(T("bấm 'Xử lý' -> phần Hướng xử lý hiện ngay dưới thanh bước (không bị che)"), pos[0] - 2 <= pos[1] <= pos[0] + 40, pos)
                on = pg.evaluate("[...document.querySelectorAll('.qa-steps button.on')].map(b=>b.textContent)")
                check(T("thanh bước tô 'Xử lý' khi đang đọc phần đó"), on and "Xử lý" in on[0], on)
                stick = pg.evaluate("(()=>{scrollBy(0,500);const n=document.querySelector('.qa-steps').getBoundingClientRect(),t=document.querySelector('.top').getBoundingClientRect();return [Math.round(n.top),Math.round(t.bottom)]})()")
                check(T("thanh bước dính ngay dưới thanh đầu khi cuộn"), abs(stick[0] - stick[1]) <= 2, stick)
            # tích câu đã hỏi
            pg.evaluate(f"qaOpenAt({k3})"); pg.wait_for_timeout(200)
            nask = len([l for l in DATA[k3]["k"].split("\n") if l.startswith("? ")])
            if pg.locator(".qa-ask").count():
                pg.locator(".qa-ask").first.click(); pg.wait_for_timeout(150)
            st = pg.evaluate("[document.querySelector('.qa-ask')&&document.querySelector('.qa-ask').classList.contains('on'),(document.getElementById('qa-cnt')||{}).textContent]")
            check(T("chạm câu cần hỏi -> đánh dấu + 'Đã hỏi 1/N'"), st[0] is True and st[1] == f"Đã hỏi 1/{nask}", st)
            # chép đúng câu nói
            pg.evaluate("window._cp=null;window.copyText=function(t){window._cp=t;}")
            if pg.locator(".qa-copy").count(): pg.locator(".qa-copy").first.click(); pg.wait_for_timeout(100)
            say0 = next(MK.sub("", l) for l in DATA[k3]["k"].split("\n") if l.startswith("» "))
            check(T("nút Chép chép đúng 1 câu nói với khách"), pg.evaluate("window._cp") == say0, (pg.evaluate("window._cp") or "")[:80])
            # câu tiếp
            if pg.locator(".qa-foot .qa-btn:not(.ghost)").count(): pg.locator(".qa-foot .qa-btn:not(.ghost)").click(); pg.wait_for_timeout(300)
            check(T("'Câu tiếp' mở câu kế"), pg.evaluate("S.qaOpen") == k3 + 1, pg.evaluate("S.qaOpen"))
            # câu liên quan (HD-02 Anti: biếng ăn 13 <-> 21)
            k13 = next(i for i, x in enumerate(DATA) if x["stt"] == 13); k21 = next(i for i, x in enumerate(DATA) if x["stt"] == 21)
            pg.evaluate(f"qaOpenAt({k13})"); pg.wait_for_timeout(200)
            see = pg.evaluate("[...document.querySelectorAll('.qa-item.on .qa-see-b .qa-no')].map(e=>+e.textContent)")
            check(T("câu 13 có 'Xem thêm' trỏ câu 21 (cùng nói biếng ăn)"), 21 in see and see == DATA[k13]["see"], see)
            if pg.locator(".qa-see-b", has_text=DATA[k21]["q"]).count(): pg.locator(".qa-see-b", has_text=DATA[k21]["q"]).click(); pg.wait_for_timeout(300)
            check(T("bấm câu liên quan -> mở đúng câu 21"), pg.evaluate("S.qaOpen") == k21, pg.evaluate("S.qaOpen"))
            # linh vật ở tab Hỏi-Đáp (HD-07 Anti): nhỏ lại, không bong bóng chào đè chữ
            pg.evaluate("fabHi()"); pg.wait_for_timeout(250)
            fab = pg.evaluate("(()=>{const f=document.getElementById('fab').getBoundingClientRect(),h=document.getElementById('fabhi');return [Math.round(f.height),!!h&&getComputedStyle(h).display!=='none'&&h.classList.contains('show')]})()")
            check(T("tab Hỏi-Đáp: linh vật ≤ 44 px, không bật bong bóng chào"), fab[0] <= 44 and not fab[1], fab)
            # nhóm
            open_qa(pg)
            chips = pg.evaluate("[...document.querySelectorAll('.qa-chip')].map(c=>c.textContent.trim())")
            wantc = [f"Tất cả {len(DATA)}"] + [f"{lab} {sum(1 for x in DATA if x['g'] == g)}" for g, lab in cskh_qa.GROUPS]
            check(T("chip nhóm đúng tên + số"), chips == wantc, chips)
            pg.locator(".qa-chip", has_text="Chất lượng").first.click(); pg.wait_for_timeout(200)
            n = pg.evaluate("document.querySelectorAll('#qalist .qa-q').length")
            check(T("bấm chip 'Chất lượng sản phẩm' chỉ còn câu nhóm đó"), n == sum(1 for x in DATA if x["g"] == "cl"), n)
            # tìm
            open_qa(pg); pg.fill("#qa", "nắp phồng"); pg.wait_for_timeout(300)
            qs2 = pg.evaluate("[...document.querySelectorAll('#qalist .qa-q')].map(b=>b.textContent)")
            check(T("tìm 'nắp phồng' ra câu nắp hộp sữa bột bị phồng"), any("nắp hộp sữa bột bị phồng" in s for s in qs2), qs2[:3])
            check(T("ô tìm giữ con trỏ khi gõ"), pg.evaluate("document.activeElement&&document.activeElement.id==='qa'"))
            pg.fill("#qa", "đâu hũ"); pg.wait_for_timeout(300)
            check(T("tìm theo tên câu GỐC của tệp vẫn ra (q0)"), pg.evaluate("document.querySelectorAll('#qalist .qa-q').length") >= 1)
            pg.fill("#qa", "seal"); pg.wait_for_timeout(300)
            hit = pg.evaluate("[...document.querySelectorAll('.qa-hit')].map(e=>e.textContent)")
            check(T("khớp ở thân câu trả lời -> báo 'Có trong: <phần>'"), hit and all(hh.startswith("Có trong: ") for hh in hit), hit[:2])
            # 'sữa' lặp nhiều lần trong CÙNG 1 dòng -> bắt được lỗi chỉ tô chỗ khớp đầu của mỗi dòng
            pg.fill("#qa", "sữa"); pg.wait_for_timeout(300)
            pg.evaluate(f"qaOpenAt({k3})"); pg.wait_for_timeout(200)
            marks = pg.evaluate("document.querySelectorAll('.qa-item.on .qa-a mark').length")
            want_m = pg.evaluate("(k)=>{var t=deburr('sữa'),n=0;QA_SEC.forEach(function(s){(QA[k][s[0]]||'').split('\\n').forEach(function(l){"
                                 "var d=deburr(l.replace(QA_MK,'')),p=0,i;while((i=d.indexOf(t,p))>=0){n++;p=i+t.length;}});});return n}", k3)
            multi = sum(1 for key, _ in SEC for l in plain_lines(DATA[k3][key]) if l.lower().count("sữa") >= 2)
            check(T(f"tô MỌI chỗ khớp 'sữa' trong câu 3 ({want_m} chỗ, {multi} dòng có ≥ 2 chỗ)"), marks == want_m and multi > 0, (marks, want_m))
            pg.fill("#qa", "zzkhongcocauzz"); pg.wait_for_timeout(300)
            check(T("không khớp -> câu báo 'Không tìm thấy'"), "Không tìm thấy" in pg.evaluate("document.getElementById('qalist').textContent"))
            # trợ lý
            a = pg.evaluate("asstAnswer('tại sao nắp hộp sữa bột bị phồng')")
            x3 = DATA[k3]
            check(T("trợ lý: trả 'Hướng xử lý' đủ chữ (không dấu loại dòng) + mời mở Hỏi-Đáp"), "\n".join(plain_lines(x3["x"])) in a and "Hỏi-Đáp" in a and "## " not in a, a[:120])
        elif eng == "chromium" and w == 390:
            check(T("có màn Hỏi-Đáp bản biên tập (qaOpenAt)"), False, "bản cũ")
        # D. vùng chạm + tràn ngang (mở 1 câu dài)
        open_qa(pg)
        pg.evaluate("typeof qaOpenAt==='function'?qaOpenAt(18):(S.qaOpen=18,qaOnly())"); pg.wait_for_timeout(300)
        small = pg.evaluate("[...document.querySelectorAll('.qa-chip,#qalist .qa-q,.qa-steps button,.qa-ask,.qa-copy,.qa-btn,.qa-see-b,.tabbar button')].filter(e=>e.getBoundingClientRect().height<44).length")
        check(T("chip, dòng câu hỏi, nút bước, câu cần hỏi, nút Chép / Câu tiếp / câu liên quan, nút thanh tab cao ≥ 44 px"), small == 0, small)
        check(T("chip nhóm nằm 1 hàng (cuộn ngang trong khung)"),
              pg.evaluate("new Set([...document.querySelectorAll('.qa-chip')].map(c=>Math.round(c.getBoundingClientRect().top))).size") == 1)
        check(T("thanh bước: nhãn không chồng nhau"), pg.evaluate("(()=>{const b=[...document.querySelectorAll('.qa-steps button')];return b.every(x=>x.scrollWidth<=x.clientWidth+1)})()"))
        check(T("không tràn ngang"), pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), pg.evaluate("document.documentElement.scrollWidth"))
        check(T("bàn phím: dòng câu hỏi là nút (aria-expanded)"), pg.evaluate("(()=>{var e=document.querySelector('.qa-item.on .qa-q');return e&&e.getAttribute('aria-expanded')})()") == "true")
        errs[:] = [e for e in errs if 'Response served by service worker is an error' not in e and not ('api.wintop.vn' in e and 'due to access control checks' in e)]   # harness chặn mạng ngoài -> SW trả lỗi (như các phép thử khác)
        check(T("không lỗi mã trang"), not errs, errs[:2])
        if eng == "chromium" and w == 390:
            os.makedirs(os.path.join(SRC, "tests", "_anh"), exist_ok=True)
            pg.evaluate("typeof qaOpenAt==='function'?qaOpenAt(2):(S.qaOpen=2,qaOnly())"); pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(SRC, "tests", "_anh", f"hoi_dap{'_' + MUT if MUT else ''}.png"), full_page=False)
        b.close()

srv.shutdown(); shutil.rmtree(d, ignore_errors=True)
n = res.count(False)
print(f"TỔNG {len(res) - n} / {len(res)}")   # quy ước của tests/chay_het.py
print("KẾT QUẢ:", "ĐẠT HẾT" if not n else f"SAI {n} phép")
sys.exit(1 if n else 0)
