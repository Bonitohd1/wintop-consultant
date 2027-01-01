# -*- coding: utf-8 -*-
"""Chi tiết sản phẩm (01/01/2027): ảnh bay từ thẻ vào màn chi tiết, lùi về đúng chỗ đang xem / đúng màn đã vào, 3 ô cách pha đọc từ hồ sơ, thanh nút dưới, dải tên khi cuộn.
Kiểm ngược: MUT=ve_dau|ve_danh_muc|sot_ten|dai_troi phải SAI."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MUT = os.environ.get('MUT', '')
HTML = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
DOI = {'ve_dau': ('window.scrollTo(0,_spY); },spHero()', 'window.scrollTo(0,0); },spHero()'), 've_danh_muc': ('_spNgoai=(pr&&', '_spNgoai=(false&&'), 'sot_ten': ('if(d) d.style.viewTransitionName=""; H', 'H'), 'dai_troi': ('.pd-dau{position:sticky', '.pd-dau{position:absolute')}
if MUT:
    a, b = DOI[MUT]; assert a in HTML, MUT; HTML = HTML.replace(a, b)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
sv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=sv.serve_forever, daemon=True).start()
GOC = f'http://127.0.0.1:{sv.server_port}/'; KQ = []
def D(n, ok, x=''):
    KQ.append(bool(ok)); print('OK  ' if ok else 'FAIL', f'[{B} {MD}]', n, '' if ok else str(x)[:250])
def chan(r):
    u = r.request.url
    if not u.startswith(GOC): r.abort()
    elif r.request.resource_type == 'document': r.fulfill(body=HTML, content_type='text/html; charset=utf-8')
    else: r.continue_()
# moc cuon lay DUNG LUC cham (trinh duyet thu tu cuon cho the lot vao man roi moi bam); cho theo dieu kien toi 6 giay, khong cho co dinh (may GitHub cham)
def MOC(g): g.evaluate("addEventListener('click',()=>{window.__y=scrollY},{capture:true,once:true})")
def CHO(g, y):
    try: g.wait_for_function("y=>!S.openProd&&Math.abs(scrollY-y)<3", arg=y, timeout=6000)
    except Exception: pass
def DOI_(g, dk):
    try: g.wait_for_function(dk, timeout=6000)
    except Exception: pass
    g.wait_for_timeout(600)   # cho het hieu ung
def mo(p, B):
    kw = dict(p.devices['iPhone 14']); kw.pop('default_browser_type', None); kw['viewport'] = {'width': 390, 'height': 750}
    b = getattr(p, B).launch(); c = b.new_context(**kw, service_workers='block'); g = c.new_page(); g.set_default_timeout(8000); c.route('**/*', chan); return b, g
for B, MD in (('chromium', ''), ('webkit', '')):
    with sync_playwright() as p:
        b, g = mo(p, B); L = []; g.on('pageerror', lambda e: L.append(str(e)[:150]))
        g.goto(GOC,wait_until='domcontentloaded'); g.wait_for_timeout(3000)
        try: g.get_by_text('Bỏ qua',exact=True).last.click(timeout=3000)
        except Exception: print('khong co huong dan')
        g.wait_for_timeout(500)
        x0=g.evaluate("getComputedStyle(document.querySelector('#tabbar')).getPropertyValue('--tx')")
        g.evaluate("window.scrollTo(0,420)"); g.wait_for_timeout(200); g.locator('.hcard').nth(1).click(); DOI_(g,'!!S.openProd')
        D('mo tu Trang chu dung san pham',g.evaluate("S.openProd")=='canxigold',g.evaluate("S.openProd"))
        g.locator('.pd-ve').click(); DOI_(g,"S.tab=='home'&&!S.openProd"); D('nut lui tu Trang chu ve Trang chu',g.evaluate("S.tab")=='home' and not g.evaluate("S.openProd"),g.evaluate("[S.tab,S.openProd]"))
        g.locator('#tabbar button',has_text='Sản phẩm').click(); g.wait_for_timeout(700)
        D('vet chon truot theo tab',g.evaluate("getComputedStyle(document.querySelector('#tabbar')).getPropertyValue('--tx')")!=x0)
        g.evaluate("window.scrollTo(0,560)"); g.wait_for_timeout(300); y=g.evaluate("scrollY")
        MOC(g); g.locator('.pcard').nth(2).click(); y=g.evaluate('__y'); DOI_(g,'!!S.openProd&&scrollY==0')
        D('o dau trang',g.evaluate("scrollY")==0); D('3 o so lieu',g.locator('.pd-ba>div').count()==3)
        D('thanh tren an, thanh nut hien',g.evaluate("getComputedStyle(document.querySelector('.top')).display=='none'&&!!document.querySelector('.pd-chinh')"))
        D('khong tran ngang',g.evaluate("document.documentElement.scrollWidth<=innerWidth"))
        g.locator('.pd-ve').click(); CHO(g,y); D('nut lui: dung cho cu',abs(g.evaluate("scrollY")-y)<3,[y,g.evaluate("scrollY")]); D('thanh duoi tro lai',g.locator('#tabbar button').count()==5)
        MOC(g); g.locator('.pcard').nth(1).click(); y=g.evaluate('__y'); DOI_(g,'!!S.openProd'); g.go_back(); CHO(g,y); D('Back cua may: dung cho cu',abs(g.evaluate("scrollY")-y)<3 and not g.evaluate("S.openProd"),[y,g.evaluate("scrollY")])
        D('khong con ten hieu ung sot',g.evaluate("![...document.querySelectorAll('*')].some(e=>e.style.viewTransitionName)"))
        g.locator('.pcard').nth(1).click(); DOI_(g,'!!S.openProd&&scrollY==0'); g.evaluate("window.scrollTo(0,document.body.scrollHeight)"); g.wait_for_timeout(300); D('cuon het van con nut lui + ten',g.evaluate("(()=>{const d=document.querySelector('.pd-dau'),r=d.getBoundingClientRect();return r.top>=-1&&r.top<2&&d.classList.contains('cuon')})()")); g.locator('.pd-chinh').click(); g.wait_for_timeout(700); D('Tu van khach mo buoc 1',g.evaluate("S.tab")=='tuvan',g.evaluate("S.tab"))
        D('khong loi ma',not L,L)
        b.close()
print(f'TỔNG {sum(KQ)} / {len(KQ)}'); sys.exit(0 if all(KQ) else 1)
