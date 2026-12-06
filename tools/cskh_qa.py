# -*- coding: utf-8 -*-
"""Sinh dữ liệu Hỏi-Đáp (biến QA trong index.html) từ tệp "Câu hỏi CSKH.xlsx" của Isopharma (Drive, pm01@isopharma.vn, sửa 05/12/2026).

Vì sao có script này: góp ý Bên A (Sheet "Nội dung sản phẩm", tab 16/7): "Phần hỏi đáp >> nội dung chưa đúng với file mẫu, AI tự rút
gọn nội dung không đầy đủ". Nên Hỏi-Đáp sinh bằng máy từ tệp — không ai gõ / tóm tắt lại bằng tay.

06/12/2026 anh Đức: "phần câu hỏi không phải bê y nguyên và cần tối ưu nữa, về cả trình bày, trải nghiệm". Nên có BƯỚC BIÊN TẬP (tidy),
nhưng KHÔNG RÚT GỌN: máy tự kiểm từng chữ của tệp còn đủ, đúng thứ tự (complete()) — chỉ được bỏ các dòng tiêu đề lặp lại tên cột
(DROP) và sửa đúng các lỗi gõ trong TYPO. Tên câu hỏi được viết gọn (TITLE), tên gốc giữ ở q0 để vẫn tìm được theo câu cũ.
Mỗi dòng mang 1 dấu đầu dòng cho giao diện vẽ:
  "» " câu nói với khách · "? " câu cần hỏi khách (tích được) · "## " tiêu đề nhỏ · "- " gạch đầu dòng · "+ " ý con
  "! " lưu ý / cảnh báo · không dấu = đoạn văn
Nhóm: xếp theo TÌNH HUỐNG PG gặp (GROUP, 6 nhóm) — tệp chỉ gắn nhóm 15 / 28 câu, 2 nhóm quá rộng. Mỗi dòng GROUP kèm đầu câu hỏi để
tệp đổi thứ tự thì script DỪNG chứ không gán nhầm nhóm.

    python tools/cskh_qa.py "<đường dẫn Câu hỏi CSKH.xlsx>"          -> ghi tools/cau_hoi_cskh.json + thay khối QA trong index.html
    python tools/cskh_qa.py "<…xlsx>" --check                          -> chỉ so, khác thì thoát 1 (dùng trong phép thử)
"""
import json, os, re, sys, unicodedata

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(ROOT, "index.html")
OUT = os.path.join(ROOT, "tools", "cau_hoi_cskh.json")
# chữ GỐC đã trích từ tệp (trước biên tập) — phép thử dùng để kiểm lại "không mất chữ" mà không cần tệp Excel
OUT_RAW = os.path.join(ROOT, "tools", "cau_hoi_cskh_goc.json")
NL, CR = chr(10), chr(13)
COLS = ["k", "n", "x", "e", "r"]   # khai thác · nguyên nhân · xử lý · kết thúc · nguyên tắc (đúng thứ tự cột tệp)
START, END = "/* QA-CSKH: BAT DAU (sinh bang tools/cskh_qa.py — dung sua tay) */", "/* QA-CSKH: KET THUC */"


# Dòng chỉ nhắc lại tên cột (giao diện đã in tên phần) -> bỏ. So sau khi bỏ dấu câu cuối, chữ thường.
DROP = {"hỏi khai thác thông tin", "giải thích nguyên nhân", "giải thích nguyên nhân có thể gặp", "giải thích các khả năng",
        "hướng dẫn xử lý"}
# Lỗi gõ trong tệp 05/12 (sửa đúng chữ, không đổi ý). Chữ nào không còn trong tệp -> script DỪNG để người sửa xem lại.
TYPO = [("như đâu hũ", "như đậu hũ"), ("không sao những chuyển", "không sao nhưng chuyển"), ("bé đi vs có", "bé đi vệ sinh có")]
# Tên câu hỏi viết gọn, rõ (gốc giữ ở q0)
TITLE = {
    1: "Màu bột sữa không đều, khác các lô trước?",
    4: "Sữa nước đổi màu, hộp sữa nước bị phồng?",
    5: "Bé bị táo bón khi uống sữa?",
    6: "Bé bị tiêu chảy hoặc đi phân xanh khi uống sữa?",
    7: "Pha sữa thấy lợn cợn, khó tan?",
    8: "Bé hay ọc sữa ra cục kết tủa như đậu hũ?",
    9: "Bé không chịu uống sữa mới, làm sao để bé hợp tác?",
    10: "Dòng khác thì không sao, đổi sang sữa mới bé lại nổi mẩn đỏ?",
    11: "Bé sinh mổ, sinh non hoặc có bệnh lý bẩm sinh có dùng được sữa công thức 0–12 tháng?",
    12: "Uống sữa 2 tuần mà bé tăng cân chưa nhiều, có phải sữa không hợp?",
    13: "Uống sữa rồi mà bé vẫn biếng ăn, sữa có giúp được không?",
    14: "Uống sữa tăng cân mà thỉnh thoảng bé táo bón nhẹ, có bình thường?",
    15: "Bé tăng cân chậm, có nên tăng số lần uống sữa?",
    16: "Dùng sữa một thời gian, có cần đổi sữa để bé tăng cân nhanh hơn?",
    17: "Uống sữa tăng chiều cao mà bé vẫn mỏi chân khi vận động, có phải thiếu canxi?",
    18: "Uống sữa tăng chiều cao rồi, có cần bổ sung canxi ngoài?",
    19: "Đang uống sữa tăng cân, có kết hợp thêm loại khác được không?",
    20: "Uống sữa tiêu hoá 2 tuần, bé thỉnh thoảng vẫn đầy bụng nhẹ?",
    21: "Uống sữa tiêu hoá mà bé đôi khi vẫn biếng ăn?",
    22: "Uống sữa tiêu hoá, bé vẫn táo bón khi ăn ít rau, có cần đổi sữa?",
    23: "Người lớn uống sữa đôi khi đầy bụng, có cần dừng?",
    24: "Sữa cao năng lượng nên dùng trong bao lâu?",
    25: "Cơ thể yếu hoặc mới ốm dậy, có nên uống nhiều sữa hơn?",
    26: "Uống sữa cao năng lượng 2–3 tuần mà vẫn mệt, có bình thường?",
    27: "Sữa cho mẹ bầu, sau sinh, cho con bú nên bắt đầu uống khi nào?",
    28: "Uống nhiều sữa bầu có dễ bị tiểu đường thai kỳ?",
}
GROUPS = [("cl", "Chất lượng sản phẩm"), ("th", "Tiêu hoá của bé"), ("cn", "Cân nặng, chiều cao"), ("ds", "Chọn, đổi sữa, biếng ăn"),
          ("nl", "Người lớn"), ("mb", "Mẹ bầu, cho con bú")]
GROUP = {1: ("cl", "Tại sao màu bột"), 2: ("cl", "Tại sao trong sữa có vật lạ"), 3: ("cl", "Tại sao nắp hộp"), 4: ("cl", "Màu sữa nước"),
         7: ("cl", "Tại sao khi pha sữa"), 5: ("th", "Tại sao trẻ bị táo bón"), 6: ("th", "Tại sao trẻ bị tiêu chảy"),
         8: ("th", "Tại sao bé uống sữa hay bị ọc"), 14: ("th", "Bé uống sữa tăng cân nhưng thỉnh thoảng"), 20: ("th", "Bé uống sữa hỗ trợ tiêu hóa"),
         21: ("th", "Bé uống sữa tiêu hóa rồi nhưng đôi khi"), 22: ("th", "Bé uống sữa tiêu hóa rồi nhưng vẫn"),
         12: ("cn", "Bé nhà mình uống sữa được khoảng 2 tuần"), 15: ("cn", "Bé uống sữa tăng cân nhưng tăng cân chậm"),
         16: ("cn", "Bé đã dùng sữa được một thời gian"), 17: ("cn", "Bé uống sữa tăng chiều cao rồi nhưng"),
         18: ("cn", "Bé uống sữa tăng chiều cao rồi thì"), 19: ("cn", "Bé đã uống một trong các dòng"),
         9: ("ds", "Khi bé đã uống sữa mới"), 10: ("ds", "Bé uống dòng khác"), 11: ("ds", "Sữa công thức cho trẻ từ 0-12"),
         13: ("ds", "Bé uống sữa rồi nhưng vẫn biếng ăn"), 23: ("nl", "Người đang dùng sữa"), 24: ("nl", "Nếu đang dùng dòng sữa cao"),
         25: ("nl", "Nếu đang dùng sữa mà cơ thể yếu"), 26: ("nl", "Dùng sữa cao năng lượng"), 27: ("mb", "Sữa dành cho phụ nữ mang thai"),
         28: ("mb", "Uống sữa bầu nhiều")}
# Câu liên quan (cùng tình huống, khác nhóm / khác góc) -> giao diện hiện "Xem thêm" ở cuối câu (HD-02: biếng ăn 13 ↔ 21 …)
SEE = {13: [21, 9], 21: [13, 20], 5: [14, 22], 14: [5, 22], 22: [5, 14], 12: [15, 16], 15: [12, 16], 16: [12, 15],
       17: [18], 18: [17], 3: [4], 4: [3], 20: [21, 23], 9: [10, 13], 10: [9], 25: [26], 26: [25, 24], 24: [26]}
_WORD = re.compile(r"\w+", re.U)


def words(s):
    return _WORD.findall(unicodedata.normalize("NFC", s).lower())


def fix_typos(s, used):
    for a, b in TYPO:
        if a in s: s = s.replace(a, b); used.add(a)
    return s


def smart_quotes(s):
    # "abc" -> “abc” (tệp trộn 2 kiểu ngoặc; ngoặc thẳng còn lẻ thì để nguyên)
    return re.sub(r'"([^"]+)"', "“\\1”", s)


def tidy(key, text, used):
    """Gắn loại cho từng dòng. Trả (chuỗi đã biên tập, các dòng đã bỏ)."""
    src = [ln.strip() for ln in text.split(NL) if ln.strip()]
    out, dropped = [], []
    for i, s in enumerate(src):
        s = fix_typos(s, used)
        nxt = src[i + 1] if i + 1 < len(src) else ""
        if norm_key(s).rstrip(":. ") in DROP: dropped.append(s); continue
        if key == "e" or s[:1] in "“\"":
            body = smart_quotes(s.strip("“”\" "))
            # HD-03 (Anti 06/12): lời nói có câu hỏi CỤ THỂ ("Mẹ cho em hỏi: bé đã uống … chưa") -> tách câu hỏi thành ô tích được,
            # chữ giữ nguyên thứ tự. "Mẹ cho em hỏi thêm vài thông tin…" là câu dẫn, không tách.
            m = re.match(r"(.*?em hỏi\s*:)\s*(.+)$", body) if key == "k" else None
            if m and not m.group(2).lower().startswith("thêm"):
                rest = m.group(2)
                cut = re.search(r"[.?](?=\s+[A-ZĐÀ-Ỹ])", rest)
                ask, after = (rest[:cut.end()], rest[cut.end():].strip()) if cut else (rest, "")
                ask = ask[:1].upper() + ask[1:]
                if ask.endswith("."): ask = ask[:-1] + "?"
                out.append("» " + m.group(1)); out.append("? " + ask)
                if after: out.append("» " + after)
                continue
            out.append("» " + body); continue
        s = smart_quotes(s)
        if s[:1] in "+-" and " Lưu ý: " in s:
            a, b = s.split(" Lưu ý: ", 1)
            src.insert(i + 1, "Lưu ý: " + b); s = a   # dòng lưu ý xử lý ở vòng sau như mọi "Lưu ý:"
        if s.startswith("+"): out.append("+ " + s[1:].strip()); continue
        if s.startswith("-"):
            b = s[1:].strip()
            out.append(("? " if key == "k" and b.endswith("?") else "- ") + b); continue
        if s.lower().startswith("lưu ý:") or "cấp cứu ngay" in s: out.append("! " + s); continue
        if key == "k" and s.endswith("?"): out.append("? " + s); continue
        # tiêu đề nhỏ: kết thúc ":"; hoặc dòng ngắn không dấu câu cuối ("Tư vấn theo từng nhóm"); hoặc dòng ngắn dạng "X: kết luận."
        # đứng ngay trên các gạch đầu dòng ("Bé sinh mổ, đủ tháng, khỏe mạnh: dùng được.")
        if (s.endswith(":") or (len(s) < 50 and not s.endswith((".", "?", "!")))
                or (len(s) < 70 and nxt[:1] in "-+" and (not s.endswith((".", "?", "!")) or ": " in s))):
            out.append("## " + s.rstrip(":").strip()); continue
        if key == "r": out.append("- " + s); continue
        out.append(s)
    return NL.join(out), dropped


def complete(src, got, dropped, label):
    """Mọi chữ của tệp (trừ dòng tiêu đề lặp đã bỏ, đã sửa lỗi gõ) phải còn đủ, đúng thứ tự. Thiếu -> DỪNG."""
    want = words(NL.join(ln for ln in src.split(NL) if ln.strip() not in dropped))
    have = words(got)
    if want != have:
        k = next((i for i, (a, b) in enumerate(zip(want, have)) if a != b), min(len(want), len(have)))
        sys.exit(f"[DUNG] {label}: biên tập làm lệch chữ của tệp tại từ {k}: tệp {want[k:k+6]} / bản biên tập {have[k:k+6]}")


def norm_key(s):
    return " ".join(str(s or "").split()).lower()


def clean(s, label):
    # NFC: ô tìm kiếm của app so chữ đã bỏ dấu theo VỊ TRÍ ký tự — chữ dạng tổ hợp (NFD) làm tô sáng lệch chỗ. Không đổi chữ nhìn thấy.
    s = unicodedata.normalize("NFC", str(s or ""))
    lines = [re.sub(r"^(\s*)'", r"\1", ln).rstrip() for ln in s.replace("\r", "").split("\n")]
    while lines and not lines[0].strip(): lines.pop(0)
    while lines and not lines[-1].strip(): lines.pop()
    if lines and norm_key(lines[0]).rstrip(":") == norm_key(label): lines.pop(0)
    while lines and not lines[0].strip(): lines.pop(0)
    return "\n".join(lines)


RAW = []


def read(path):
    # Nạp openpyxl Ở ĐÂY, không ở đầu tệp: tests/test_hoi_dap.py import tệp này chỉ để mượn luật biên tập (không đọc xlsx).
    # TỪNG SAI 06/12/2026: nạp ở đầu tệp -> máy CI (không cài openpyxl) đỏ test_hoi_dap "No module named 'openpyxl'".
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    by = {ws.title.strip(): ws for ws in wb.worksheets}
    ds, tl = by.get("Danh sách câu hỏi"), by.get("Trả lời")
    if not ds or not tl: sys.exit("[DUNG] tệp thiếu trang 'Danh sách câu hỏi' / 'Trả lời': " + repr(list(by)))
    group = {}
    for r in ds.iter_rows(min_row=2, values_only=True):
        if r and len(r) > 2 and r[1] and r[2]: group[norm_key(r[1])] = str(r[2]).strip()
    rows = list(tl.iter_rows(values_only=True))
    # hàng tiêu đề không nhất thiết là hàng 1 (tệp 05/12 có hàng trống phía trên) -> tìm hàng có ô đầu "Stt"
    hi = next((i for i, r in enumerate(rows) if r and str(r[0] or "").strip() == "Stt"), None)
    if hi is None: sys.exit("[DUNG] trang 'Trả lời' không có hàng tiêu đề 'Stt'")
    rows = rows[hi:]
    head = [str(c or "").strip() for c in rows[0]]
    want = ["Stt", "Câu hỏi", "Câu hỏi khai thác thông tin ban đầu", "Giải thích nguyên nhân thường gặp", "Hướng xử lý",
            "Kết thúc cuộc tư vấn", "Nguyên tắc cần giữ"]
    if head[:7] != want: sys.exit("[DUNG] trang 'Trả lời' đổi cột — xem lại trước khi sinh: " + repr(head[:7]))
    labels = want[2:]
    out = []
    for r in rows[1:]:
        r = list(r) + [None] * 7
        # giữ xuống dòng: ô câu 1 của tệp là 2 câu hỏi trên 2 dòng — nối bằng dấu cách thành 1 câu dài vô nghĩa
        q = unicodedata.normalize("NFC", NL.join(" ".join(ln.split()) for ln in str(r[1] or "").replace(CR, "").split(NL) if ln.strip()))
        if not q: continue
        stt = int(float(r[0])) if r[0] not in (None, "") else len(out) + 1
        if stt not in GROUP: sys.exit(f"[DUNG] câu {stt} chưa có nhóm trong GROUP: {q[:60]}")
        gk, head0 = GROUP[stt]
        if not q.startswith(head0): sys.exit(f"[DUNG] câu {stt} đổi nội dung / thứ tự (GROUP chờ '{head0}…', tệp: '{q[:50]}…')")
        used = set()
        q2 = fix_typos(q, used)
        title = TITLE.get(stt) or " ".join(q2.split())
        if not title.endswith("?"): title += "?"
        it = {"stt": stt, "q": title, "q0": q, "g": gk, "see": SEE.get(stt, [])}
        RAW.append({"stt": stt, "q": q})
        for key, lab, val in zip(COLS, labels, r[2:7]):
            raw = clean(val, lab)
            RAW[-1][key] = raw
            it[key], dropped = tidy(key, raw, used)
            complete(fix_typos(raw, set()), it[key], dropped, f"câu {stt} phần '{lab}'")
        out.append(it)
        for a, _ in TYPO:
            if a in it["q"] or any(a in (it[k] or "") for k in COLS): sys.exit(f"[DUNG] còn lỗi gõ '{a}' ở câu {stt}")
        out[-1]["_used"] = sorted(used)
    if len(out) < 10: sys.exit(f"[DUNG] chỉ đọc được {len(out)} câu — tệp lạ")
    if set(GROUP) != {x["stt"] for x in out}: sys.exit("[DUNG] GROUP không khớp danh sách câu của tệp")
    left = {a for a, _ in TYPO} - {u for x in out for u in x["_used"]}
    if left: sys.exit(f"[DUNG] lỗi gõ không còn trong tệp (Bên A đã sửa?) — bỏ khỏi TYPO: {sorted(left)}")
    for x in out: del x["_used"]
    return out


def js(items):
    body = json.dumps(items, ensure_ascii=False, indent=0, separators=(",", ":"))
    # </script> trong chữ sẽ cắt khối script -> thoát dấu /
    # tên nhóm sinh cùng dữ liệu (một nguồn: GROUPS ở script này) — giao diện chỉ đọc QA_GRP
    grp = json.dumps(GROUPS, ensure_ascii=False, separators=(",", ":"))
    return START + "\nvar QA_GRP = " + grp + ";\nvar QA = " + body.replace("</", "<\\/") + ";\n" + END


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    items = read(sys.argv[1])
    t = open(IDX, encoding="utf-8").read()
    i, j = t.find(START), t.find(END)
    if i < 0 or j < 0: sys.exit("[DUNG] index.html chưa có cặp dấu QA-CSKH")
    new = t[:i] + js(items) + t[j + len(END):]
    if "--check" in sys.argv:
        same = new == t and os.path.isfile(OUT_RAW) and json.load(open(OUT_RAW, encoding="utf-8")) == RAW
        print("KHOP tệp mẫu" if same else "LECH tệp mẫu — chạy lại không có --check"); sys.exit(0 if same else 1)
    open(IDX, "w", encoding="utf-8", newline="\n").write(new)
    json.dump(items, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(RAW, open(OUT_RAW, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"XONG: {len(items)} câu; nhóm: " + ", ".join(f"{lab}={sum(1 for x in items if x['g'] == k)}" for k, lab in GROUPS))


if __name__ == "__main__":
    main()
