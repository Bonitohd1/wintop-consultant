# -*- coding: utf-8 -*-
"""Phép thử 04/12/2026 (rà lượt 2 góp ý chị Yến, tab "app 27/11"):
 · Bé NHẬP TUỔI TRÒN "10" / "19" (không có ngày sinh): ngày sinh suy ra bị cắt về đầu ngày nên tuổi ra 120,016 / 228,016 tháng.
   TỪNG SAI: app coi là "trên 10 tuổi" -> mất biểu đồ cân nặng, ghi "WHO không có chuẩn…" cho bé đúng 10 tuổi; 19 tuổi ghi "Ngoài bảng chuẩn".
   Bé 121 tháng (thật sự trên 10 tuổi) vẫn phải KHÔNG có biểu đồ cân nặng.
 · Dòng 8 ("Bỏ MCT" ở thẻ chốt Wintop BA): 2 câu khác trong app còn gắn MCT với dòng đậm độ năng lượng cao / Wintop BA. Chữ MCT chỉ
   còn được nằm trong bảng thành phần theo nhãn (Gain Pro, Sure Gold).
Gọi thẳng hàm vẽ của app trên trang thật (CHẶN mọi lời gọi ra ngoài).
Dùng: python tests/test_tuoi_tron_va_mct.py            -> phải đạt
      python tests/test_tuoi_tron_va_mct.py nguoc      -> cài lại 2 lỗi cũ vào BẢN SAO, phải ĐỎ (thoát mã 0 khi cả 2 lỗi đều bị bắt)"""
import sys, os, re, json, shutil, tempfile, threading, http.server, functools
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NGUOC = len(sys.argv) > 1 and sys.argv[1] == 'nguoc'

JS = """(mo) => withGExt(function(){ var now=nowISO(); var d=new Date(parseD(now).getTime()-mo*MS_MONTH), iso=d.getUTCFullYear()+'-'+('0'+(d.getUTCMonth()+1)).slice(-2)+'-'+('0'+d.getUTCDate()).slice(-2);
  var b={id:"__phien",ten:"bé",gioiTinh:"Trai",ngaySinh:iso,snt:0}; var ms=[{id:"x",babyId:"__phien",ngayDo:now,canNang:(mo>200?60:30),chieuCao:(mo>200?170:138),ng:"do"}];
  function blk(ty){ var h=consultChartBlock(b,ms,ty,true,false), el=document.createElement('div'); el.innerHTML=h;
    return {nochuan: h.indexOf('data-nochuan')>=0, svg: !!el.querySelector('svg'), chu: el.textContent.replace(/\\s+/g,' ')}; }
  return {am: gAgeMo(b,now), w: blk('w'), h: blk('h'), b: blk('b')} })"""


def chay(root):
    """Trả về danh sách (đạt?, tên phép)."""
    kq = []
    ok = lambda c, m: kq.append((bool(c), m))

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    org = f'http://127.0.0.1:{srv.server_address[1]}'
    src = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
    with sync_playwright() as p:
        br = p.chromium.launch(); ctx = br.new_context(viewport={'width': 390, 'height': 844})
        ctx.route(lambda u: not u.startswith(org), lambda r: r.abort())
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(org + '/index.html', wait_until='load'); pg.wait_for_timeout(1500)
        r = {mo: pg.evaluate(JS, mo) for mo in (119, 120, 121, 228, 230)}
        br.close()
    srv.shutdown()
    a = r[120]
    ok(120 < a['am'] < 120.04, f"tuổi nhập tròn 10 -> tuổi tính ra lệch dưới 1 ngày ({a['am']:.3f} tháng) — đúng tình huống cần thử")
    ok(a['w']['svg'] and not a['w']['nochuan'] and 'theo chuẩn WHO' in a['w']['chu'] and 'không có chuẩn' not in a['w']['chu'],
       'bé nhập đúng 10 tuổi: CÓ biểu đồ cân nặng + vị trí theo chuẩn WHO, không ghi "không có chuẩn"')
    ok(r[119]['w']['svg'] and 'theo chuẩn WHO' in r[119]['w']['chu'], 'bé 9 tuổi 11 tháng: có biểu đồ cân nặng (đối chứng)')
    ok(r[121]['w']['nochuan'] and not r[121]['w']['svg'], 'bé 10 tuổi 1 tháng: KHÔNG có biểu đồ cân nặng, có câu giải thích (WHO chỉ có chuẩn tới 10 tuổi)')
    c = r[228]
    ok(228 < c['am'] < 228.04 and 'theo chuẩn WHO' in c['h']['chu'] and 'theo chuẩn WHO' in c['b']['chu'] and 'Ngoài bảng chuẩn' not in c['h']['chu'] + c['b']['chu'],
       f"bé nhập đúng 19 tuổi ({c['am']:.3f} tháng): chiều cao và BMI vẫn so được chuẩn, không ghi \"Ngoài bảng chuẩn\"")
    ok('theo chuẩn WHO' not in r[230]['h']['chu'], 'bé 19 tuổi 2 tháng: ngoài bảng chuẩn (không so chuẩn bừa)')
    ok(not errs, f'không lỗi JS ({errs[:2]})')
    # chữ MCT: chỉ còn trong bảng thành phần (ingr:"…") của sản phẩm có ghi trên nhãn
    ngoai = [l.strip()[:90] for l in src.split('\n') if 'MCT' in l and not l.strip().startswith('ingr:')]
    ok(not ngoai, f'chữ "MCT" chỉ còn trong bảng thành phần theo nhãn ({len(ngoai)} dòng khác: {ngoai[:2]})')
    ok('chất béo MCT' not in src and '(như MCT)' not in src, 'không còn câu tư vấn gắn MCT với dòng đậm độ năng lượng cao / Wintop BA')
    return kq


if not NGUOC:
    kq = chay(REPO)
    for d, m in kq: print(('  ✓ ' if d else '  ✗ SAI ') + m)
    n = sum(1 for d, _ in kq if d)
    print(f'TỔNG {n} / {len(kq)}')
    sys.exit(0 if n == len(kq) else 1)

# kiểm ngược: cài lại từng lỗi cũ vào bản sao -> phép thử phải đỏ
LOI = {
    'bo_lam_tron_tuoi': ('  var mx=gMax(ty); if(am>mx&&am<=mx+0.04) am=mx;', '  var mx=gMax(ty);'),
    'tra_lai_cau_mct': ('tỷ lệ đạm & chất béo dễ hấp thu, thêm enzyme hỗ trợ tiêu hóa.', 'tỷ lệ đạm & chất béo dễ hấp thu (như MCT), thêm enzyme hỗ trợ tiêu hóa.'),
}
bat = 0
for ten, (cu, moi) in LOI.items():
    d = tempfile.mkdtemp()
    for f in os.listdir(REPO):
        s = os.path.join(REPO, f)
        if os.path.isfile(s) and not f.startswith('.'): shutil.copy(s, os.path.join(d, f))
    p = os.path.join(d, 'index.html'); t = open(p, encoding='utf-8', newline='').read()
    if t.count(cu) != 1: print(f'  ✗ {ten}: CHƯA CÀI ĐƯỢC lỗi (thấy {t.count(cu)} chỗ)'); continue
    open(p, 'w', encoding='utf-8', newline='').write(t.replace(cu, moi))
    sai = [m for dd, m in chay(d) if not dd]
    print(('  ✓ ' if sai else '  ✗ KHÔNG BẮT ĐƯỢC ') + f'{ten}: {len(sai)} phép đỏ' + (f' — {sai[0][:90]}' if sai else ''))
    bat += bool(sai); shutil.rmtree(d, ignore_errors=True)
print(f'TỔNG {bat} / {len(LOI)}')
sys.exit(0 if bat == len(LOI) else 1)
