# -*- coding: utf-8 -*-
"""Dựng ảnh thu nhỏ cho lưới "Cảm nhận khách hàng" (F20 góp ý nghiệm thu 12/2026).
   python tools/anh_nho_feedback.py   -> assets/feedback/nho/fb<N>.webp (400px, WebP q78)
Thêm / thay ảnh gốc assets/feedback/fb<N>.jpg thì chạy lại. --check: báo lỗi nếu thiếu ảnh nhỏ hoặc ảnh nhỏ cũ hơn ảnh gốc."""
import glob, os, re, sys
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "assets", "feedback"); DST = os.path.join(SRC, "nho")
check = "--check" in sys.argv; bad = 0
os.makedirs(DST, exist_ok=True)
for s in sorted(glob.glob(os.path.join(SRC, "fb*.jpg"))):
    n = re.sub(r"\.jpg$", "", os.path.basename(s)); d = os.path.join(DST, n + ".webp")
    if check:
        if not os.path.isfile(d) or os.path.getmtime(d) + 1 < os.path.getmtime(s):
            print("THIEU / CU:", d); bad += 1
        continue
    im = Image.open(s).convert("RGB"); w, h = im.size
    im.resize((400, round(400 * h / w)), Image.LANCZOS).save(d, "WEBP", quality=78, method=6)
    print(n, os.path.getsize(d), "byte")
sys.exit(1 if bad else 0)
