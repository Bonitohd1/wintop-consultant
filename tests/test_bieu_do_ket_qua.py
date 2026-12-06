"""Phép thử biểu đồ màn KẾT QUẢ tư vấn + nhóm "Trẻ 1–19 tuổi" (27/11/2026, góp ý chị Yến tab app 27/11 dòng 2; anh Đức chốt mở 1–19 tuổi).
Dùng: python tests/test_bieu_do_ket_qua.py [thư-mục-wintop-consultant]   (BẢN CŨ 233aa33 phải ĐỎ)
Mọi lời gọi api.wintop.vn bị chặn và trả giả — KHÔNG ghi gì vào máy chủ thật.

Kiểm:
- 0–12 tháng: CÙNG LÚC 2 biểu đồ (cân nặng + chiều dài), kể cả khi khách KHÔNG đồng ý lưu / không có ngày sinh.
- 7 tuổi: 3 biểu đồ BMI + cân nặng (chuẩn WHO 2007 tới 10 tuổi) + chiều cao; 3 tuổi: BMI dưới 5 tuổi dùng ngưỡng WHO 2006 ("Nguy cơ thừa cân").
- 15 tuổi: 3 khối (cân nặng KHÔNG vẽ vùng chuẩn + 1 dòng giải thích), KHÔNG gợi ý BA / Kao IQ (nhãn 1–10 tuổi), không SP nào, có thẻ nói rõ lý do,
  bản đồ dinh dưỡng không chỉ SP. 18,5 tuổi: chỉ SP người lớn (Gain Pro / Sure Gold).
- Nhóm nhận tuổi 1–19 (19 qua, 20 bị chặn), nhãn "Trẻ 1–19 tuổi"; tab Tăng trưởng giữ cách tính cũ (G_EXT tắt sau khi vẽ).
- 375 px và 320 px không tràn ngang.
"""
import sys, os, threading, http.server, socketserver, functools, shutil, tempfile
from playwright.sync_api import sync_playwright

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in ('.git', 'tests', 'test app'):
        continue
    sp = os.path.join(SRC, it)
    (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
res = []


def check(n, ok, det=''):
    res.append(bool(ok))
    print(('OK   ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(det)[:400]))


def new_page(b, size):
    ctx = b.new_context(viewport={'width': size[0], 'height': size[1]}, is_mobile=True, has_touch=True, reduced_motion='reduce')
    pg = ctx.new_page()
    pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200]))
    pg.route('https://api.wintop.vn/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{}'))
    pg.route('**/fonts.googleapis.com/**', lambda r: r.abort()); pg.route('**/fonts.gstatic.com/**', lambda r: r.abort())
    pg.goto(URL); pg.evaluate("()=>{window.startTour=function(){};window.tourStep=function(){};}"); pg.wait_for_timeout(2500)
    pg.evaluate("""()=>{const sp=document.getElementById('splash');if(sp)sp.style.display='none';document.querySelectorAll('.overlay,.modal,#tour,#tourbd').forEach(e=>e.remove());localStorage.setItem('wt_seen_guide','1');}""")
    return ctx, pg


# Dựng phiên tư vấn rồi chạy đúng đường bấm "Xem kết quả" (startScan -> finishConsult -> màn kết quả).
RUN = """([obj,gender,m,needs,consent,dob])=>{S.tab='tuvan';S.consent=consent;S.buyer=consent?{name:'Test',phone:'0912345678',addr:'',rel:''}:{name:'',phone:'',addr:'',rel:''};
 S.user={name:consent?'Bi':'',obj:obj,gender:gender,birth:'',deliv:'',hist:['Không có'],cur:'',dob:dob||''};S.m=m;S.cls=classify();S.needs=needs;S.step=3;S.scanState=null;S._scanRun=false;S._saved=false;render();
 startScan();}"""
PROBE = """()=>{const card=document.querySelector('.gr-consult');const bl=card?[...card.querySelectorAll('.gr-blk')]:[];
 return {gext:(typeof G_EXT==='undefined'?null:G_EXT),step:S.step,st:S.scanState,card:!!card,tys:bl.map(x=>x.dataset.ty),charts:card?card.querySelectorAll('svg.gchart').length:0,
  nochuan:bl.filter(x=>x.querySelector('[data-nochuan]')).map(x=>x.dataset.ty),txt:card?card.textContent:'',
  prods:(S.rec&&S.rec.prods)||null,noprod:!!document.querySelector('[data-noprod]'),noprodTxt:(document.querySelector('[data-noprod]')||{}).textContent||'',
  rz:document.querySelectorAll('.scan-panel g.rz').length,scanTxt:(document.querySelector('.scan-panel')||{}).textContent||'',
  sw:document.documentElement.scrollWidth,iw:window.innerWidth}}"""


def run(pg, obj, gender, m, needs=None, consent=False, dob=''):
    pg.evaluate(RUN, [obj, gender, m, needs or [], consent, dob])
    pg.wait_for_function("S.scanState==='done'&&S.step===4", timeout=10000)
    pg.wait_for_timeout(400)
    return pg.evaluate(PROBE)


with sync_playwright() as p:
    b = p.chromium.launch()
    for size in [(375, 812), (320, 640)]:
        W = size[0]
        T = lambda s: f'[{W}] ' + s
        ctx, pg = new_page(b, size)

        r = run(pg, 'tre_0_12', 'Nam', {'months': 8, 'w': 8.5, 'h': 70, 'ng': 'do'})
        check(T('0–12 tháng, KHÔNG đồng ý lưu, không ngày sinh: có thẻ biểu đồ'), r['card'], r)
        check(T('0–12 tháng: đúng 2 biểu đồ cân nặng + chiều dài CÙNG LÚC'), r['tys'] == ['w', 'h'] and r['charts'] == 2, (r['tys'], r['charts']))
        check(T('0–12 tháng: ghi rõ vẽ từ lần tư vấn này, chưa lưu'), 'chưa lưu vào hồ sơ bé' in r['txt'], r['txt'][-300:])
        check(T('G_EXT tắt sau khi vẽ (tab Tăng trưởng giữ cách tính cũ)'), r['gext'] is False and pg.evaluate("gMax('w')") == 60, r['gext'])
        check(T('0–12 tháng: không tràn ngang'), r['sw'] <= r['iw'], (r['sw'], r['iw']))

        r = run(pg, 'tre_1_10', 'Nam', {'age': 7, 'w': 22, 'h': 120, 'ng': 'do'})
        check(T('7 tuổi: 3 biểu đồ BMI + cân nặng + chiều cao'), r['tys'] == ['b', 'w', 'h'] and r['charts'] == 3 and not r['nochuan'], (r['tys'], r['charts'], r['nochuan']))
        check(T('7 tuổi: cân nặng có vị trí theo chuẩn WHO 2007 (5–10 tuổi)'), 'WHO 2007 (5–10 tuổi)' in r['txt'] and 'cân nặng ở mức' in r['txt'], r['txt'][:400])
        check(T('7 tuổi: vẫn gợi ý SP trẻ 1–10 tuổi như cũ'), r['prods'] and set(r['prods']) & {'ba', 'kaoiq', 'colostrum'}, r['prods'])
        check(T('7 tuổi: không tràn ngang'), r['sw'] <= r['iw'], (r['sw'], r['iw']))

        r = run(pg, 'tre_1_10', 'Nữ', {'age': 3, 'w': 17.5, 'h': 95, 'ng': 'do'})
        check(T('3 tuổi: BMI dưới 5 tuổi dùng ngưỡng WHO 2006 ("Nguy cơ thừa cân", không phải ngưỡng 5–19 tuổi)'),
              r['tys'] == ['b', 'w', 'h'] and 'Nguy cơ thừa cân' in r['txt'] and 'WHO 2006 (0–5 tuổi)' in r['txt'], r['txt'][:500])

        r = run(pg, 'tre_1_10', 'Nam', {'age': 15, 'w': 50, 'h': 160, 'ng': 'do'}, ['Tăng cân', 'Tăng chiều cao'])
        check(T('15 tuổi: 3 khối BMI + cân nặng + chiều cao'), r['tys'] == ['b', 'w', 'h'], r['tys'])
        check(T('15 tuổi: cân nặng KHÔNG vẽ vùng chuẩn + có dòng giải thích WHO không có chuẩn trên 10 tuổi'),
              r['nochuan'] == ['w'] and r['charts'] == 2 and 'WHO không có chuẩn cân nặng theo tuổi' in r['txt'], (r['nochuan'], r['charts']))
        check(T('15 tuổi: KHÔNG gợi ý BA / Kao IQ (nhãn 1–10 tuổi) — không SP nào'), r['prods'] == [], r['prods'])
        check(T('15 tuổi: thẻ nói rõ chưa có SP đúng lứa tuổi'), r['noprod'] and '11–17' in r['noprodTxt'] and 'chưa có sản phẩm dành riêng cho lứa tuổi này' in r['noprodTxt'], r['noprodTxt'][:300])
        check(T('15 tuổi: bản đồ dinh dưỡng không chỉ SP nào'), r['rz'] == 0 and 'Kao IQ' not in r['scanTxt'] and 'KaoIQ' not in r['scanTxt'] and 'Wintop BA' not in r['scanTxt'], (r['rz'], r['scanTxt'][:200]))
        check(T('15 tuổi: không tràn ngang'), r['sw'] <= r['iw'], (r['sw'], r['iw']))

        r = run(pg, 'tre_1_10', 'Nữ', {'age': 18.5, 'w': 50, 'h': 160, 'ng': 'do'})
        check(T('18,5 tuổi: chỉ gợi ý SP người lớn (Gain Pro / Sure Gold), không BA / Kao IQ'), r['prods'] and set(r['prods']) <= {'gainpro', 'suregold'}, r['prods'])

        # Có hồ sơ bé (đồng ý + ngày sinh): vẫn 3 biểu đồ, có nút sang tab Tăng trưởng
        dob = pg.evaluate("(()=>{var d=new Date();d.setFullYear(d.getFullYear()-6);d.setMonth(d.getMonth()-2);return d.toISOString().slice(0,10)})()")
        r = run(pg, 'tre_1_10', 'Nam', {'age': 6.17, 'w': 20, 'h': 116, 'ng': 'do'}, [], True, dob)
        # Hồ sơ bé tạo SAU lần vẽ đầu (finishConsult -> consultToGrowth -> render lại) — chờ hồ sơ rồi đọc lại.
        # Bản cũ không bao giờ có nút này -> hết giờ chờ thì đọc luôn (phép thử dưới sẽ ĐỎ, không vỡ).
        try:
            pg.wait_for_function("!!S.user.babyId&&!!document.querySelector('.gr-consult')&&document.querySelector('.gr-consult').textContent.indexOf('lịch sử đo')>=0", timeout=4000)
        except Exception:
            pass
        r = pg.evaluate(PROBE)
        check(T('Đồng ý + ngày sinh (6 tuổi): 3 biểu đồ'), r['tys'] == ['b', 'w', 'h'] and r['charts'] == 3, (r['tys'], r['charts']))
        check(T('Đồng ý + ngày sinh: vẽ từ HỒ SƠ bé (có nút sang lịch sử đo, không ghi "chưa lưu")'),
              'Xem đầy đủ lịch sử đo của bé' in r['txt'] and 'chưa lưu vào hồ sơ bé' not in r['txt'], r['txt'][-300:])
        check(T('tab Tăng trưởng của bé vẫn vẽ được (2 nút cũ, không lỗi)'),
              pg.evaluate("(()=>{S.tab='growth';render();var ok=!!document.querySelector('svg.gchart')&&!!document.querySelector('.gr-seg');S.tab='tuvan';render();return ok})()"), '')
        check(T('không lỗi JS'), not pg.errs, pg.errs)
        ctx.close()

    # ---- nhóm tuổi + nhãn ----
    ctx, pg = new_page(b, (375, 812))
    v = pg.evaluate("""()=>{const f=(a)=>{S.user={name:'',obj:'tre_1_10',gender:'Nam',birth:'',deliv:'',hist:['Không có'],cur:''};S.m={age:a,w:40,h:150};return validClose();};
      return {a19:f(19),a11:f(11),a20:f(20),a0:f(0.5),lbl:OBJS.filter(o=>o.v==='tre_1_10')[0].l}}""")
    check('nhóm tuổi: 11 và 19 tuổi qua', v['a11'] is None and v['a19'] is None, v)
    check('nhóm tuổi: 20 tuổi bị chặn, lời báo nói 1–19', v['a20'] and '1–19' in v['a20'], v['a20'])
    check('nhóm tuổi: dưới 1 tuổi vẫn bị chặn', bool(v['a0']), v['a0'])
    check('nhãn đối tượng "Trẻ 1–19 tuổi"', v['lbl'] == 'Trẻ 1–19 tuổi', v['lbl'])
    AGE = "([y,mo])=>{var d=new Date();d.setFullYear(d.getFullYear()-y);d.setMonth(d.getMonth()-mo);d.setDate(d.getDate()-2);S.user={name:'',obj:'tre_1_10',gender:'Nam',birth:'',deliv:'',hist:[],cur:'',dob:d.toISOString().slice(0,10)};S.m={};applyDob();return S.m.age}"
    a = pg.evaluate(AGE, [10, 4]); a2 = pg.evaluate(AGE, [16, 3]); a3 = pg.evaluate(AGE, [19, 5])
    check('ngày sinh 10 tuổi 4 tháng -> tuổi 10,33 (bỏ kẹp cũ 10,x -> 10)', a and 10.3 <= a <= 10.4, a)
    check('ngày sinh 16 tuổi 3 tháng -> tuổi 16,25', a2 and 16.2 <= a2 <= 16.3, a2)
    check('ngày sinh 19 tuổi 5 tháng -> vẫn "19 tuổi" của nhóm 1–19', a3 == 19, a3)
    ctx.close()
    b.close()
print('TỔNG', sum(res), '/', len(res))
srv.shutdown()
sys.exit(0 if all(res) else 1)
