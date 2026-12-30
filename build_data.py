# -*- coding: utf-8 -*-
r"""
Build script for CCD Study (Cung cấp điện · Chương 1 – 14).
Reads source quiz HTML files from E:\LEARNING\Năm 2\CCD\Trắc nghiệm Sang Lê
plus verified JSON data for Chapters 12–14 (data/ch12_14.json),
extracts & deduplicates embedded PNG images to assets/img/,
separates calculation exercises into the featured exercise deck,
and generates data/questions.js for index.html.
"""
import os
import re
import json
import base64
import hashlib

SRC_DIR = r"E:\LEARNING\Năm 2\CCD\Trắc nghiệm Sang Lê"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(OUT_DIR, "assets", "img")
DATA_DIR = os.path.join(OUT_DIR, "data")

os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)


def extract_js_array(txt, var_name="ORIGINAL_QUESTIONS"):
    m = re.search(r"const\s+" + var_name + r"\s*=\s*\[", txt)
    if not m:
        raise ValueError(f"Could not find {var_name}")
    start = m.end() - 1
    depth = 0
    in_str = None
    esc = False
    end = -1
    for i in range(start, len(txt)):
        ch = txt[i]
        if in_str:
            if esc:
                esc = False
                continue
            if ch == "\\":
                esc = True
                continue
            if ch == in_str:
                in_str = None
                continue
        else:
            if ch in ('"', "'", "`"):
                in_str = ch
                continue
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    end = i
                    break
    if end == -1:
        raise ValueError(f"Unclosed array for {var_name}")
    return txt[start : end + 1]


def js_to_python(js_arr):
    out = []
    i = 0
    n = len(js_arr)
    while i < n:
        ch = js_arr[i]
        if ch == "/" and i + 1 < n and js_arr[i + 1] == "/":
            while i < n and js_arr[i] != "\n":
                i += 1
            continue
        if ch == "/" and i + 1 < n and js_arr[i + 1] == "*":
            i += 2
            while i + 1 < n and not (js_arr[i] == "*" and js_arr[i + 1] == "/"):
                i += 1
            i += 2
            continue
        if ch in ('"', "'", "`"):
            quote = ch
            i += 1
            buf = []
            while i < n:
                c = js_arr[i]
                if c == "\\" and i + 1 < n:
                    nxt = js_arr[i + 1]
                    if nxt == "n":
                        buf.append("\n")
                    elif nxt == "r":
                        buf.append("\r")
                    elif nxt == "t":
                        buf.append("\t")
                    elif nxt == "\\":
                        buf.append("\\")
                    elif nxt == '"':
                        buf.append('"')
                    elif nxt == "'":
                        buf.append("'")
                    elif nxt == "`":
                        buf.append("`")
                    elif nxt == "u" and i + 5 < n:
                        buf.append(chr(int(js_arr[i + 2 : i + 6], 16)))
                        i += 4
                    else:
                        buf.append(nxt)
                    i += 2
                    continue
                if c == quote:
                    i += 1
                    break
                buf.append(c)
                i += 1
            out.append(json.dumps("".join(buf), ensure_ascii=False))
            continue
        if ch.isalpha() or ch == "_" or ch == "$":
            j = i
            while j < n and (js_arr[j].isalnum() or js_arr[j] in ("_", "$")):
                j += 1
            word = js_arr[i:j]
            k = j
            while k < n and js_arr[k] in " \t\r\n":
                k += 1
            if k < n and js_arr[k] == ":":
                out.append(json.dumps(word))
            else:
                out.append(word)
            i = j
            continue
        out.append(ch)
        i += 1
    s = "".join(out)
    s = re.sub(r",\s*([\]\}])", r"\1", s)
    return json.loads(s)


def load_questions(filename):
    path = os.path.join(SRC_DIR, filename)
    with open(path, "r", encoding="utf-8", errors="replace") as fp:
        txt = fp.read()
    return js_to_python(extract_js_array(txt)), txt


def strip_html(s):
    if not s:
        return ""
    s = re.sub(r"<svg[\s\S]*?</svg>", " ", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def norm_key(q_str):
    s = strip_html(q_str)
    s = re.sub(r"\(thông số như Câu \d+\)", "(thông số)", s)
    return s.lower()[:100]


saved_images = {}


def extract_images_in_html(html):
    if not html or "data:image/" not in html:
        return html

    def repl(m):
        mime = m.group(1).lower()
        b64 = m.group(2)
        ext = "png" if "png" in mime else ("jpg" if "jpeg" in mime or "jpg" in mime else "webp")
        raw = base64.b64decode(b64)
        digest = hashlib.sha256(raw).hexdigest()[:12]
        fname = f"ccd_{digest}.{ext}"
        if fname not in saved_images:
            out_path = os.path.join(IMG_DIR, fname)
            with open(out_path, "wb") as fp:
                fp.write(raw)
            saved_images[fname] = len(raw)
        return f"assets/img/{fname}"

    return re.sub(r"data:image/([a-zA-Z0-9+.-]+);base64,([A-Za-z0-9+/=\r\n]+)", repl, html)


def extract_handbook(txt):
    m = re.search(r'<div class="modal-body">([\s\S]*?)</div>\s*</div>\s*</div>', txt)
    if not m:
        return ""
    return m.group(1).strip()


CHAPTER_SPECS = [
    {
        "num": 1,
        "title": "Tổng quan về hệ thống cung cấp điện",
        "color": "#425bdd",
        "files": [("trac-nghiem-ccd-chuong-1.html", "")],
    },
    {
        "num": 2,
        "title": "Đánh giá kinh tế kỹ thuật trong thiết kế",
        "color": "#099786",
        "files": [("trac-nghiem-ccd-chuong-2.html", "")],
    },
    {
        "num": 3,
        "title": "Xác định nhu cầu điện",
        "color": "#9955d6",
        "files": [("trac-nghiem-ccd-chuong-3.html", "")],
    },
    {
        "num": 4,
        "title": "Tính toán điện mạng phân phối",
        "color": "#e78c24",
        "files": [("trac-nghiem-ccd-chuong-4.html", "")],
    },
    {
        "num": 5,
        "title": "Mạng phân phối điện",
        "color": "#e35b80",
        "files": [("trac-nghiem-ccd-chuong-5.html", "")],
    },
    {
        "num": 6,
        "title": "Trạm biến áp",
        "color": "#318dc6",
        "files": [
            ("trac-nghiem-ccd-chuong-6-ly-thuyet.html", "Lý thuyết"),
            ("trac-nghiem-ccd-chuong-6-bai-tap.html", "Bài tập"),
        ],
    },
    {
        "num": 7,
        "title": "Tính toán ngắn mạch",
        "color": "#16a34a",
        "files": [("trac-nghiem-ccd-chuong-7.html", "")],
    },
    {
        "num": 8,
        "title": "Lựa chọn dây dẫn và cáp trung, hạ thế",
        "color": "#d97706",
        "files": [("trac_nghiem_ccd_chuong_8.html", "")],
    },
    {
        "num": 9,
        "title": "Thiết bị đóng cắt trung hạ áp",
        "color": "#7c3aed",
        "files": [("trac-nghiem-ccd-chuong-9.html", "")],
    },
    {
        "num": 10,
        "title": "Thiết kế chiếu sáng",
        "color": "#0891b2",
        "files": [("trac-nghiem-ccd-chuong-10.html", "")],
    },
    {
        "num": 11,
        "title": "Bù công suất phản kháng và lọc hài",
        "color": "#dc2626",
        "files": [("trac-nghiem-ccd-chuong-11.html", "")],
    },
    {
        "num": 12,
        "title": "An toàn điện, công cụ và sơ cứu người bị điện giật",
        "color": "#0d9488",
        "json_key": "12",
    },
    {
        "num": 13,
        "title": "Các biện pháp bảo vệ an toàn cho người và thiết bị",
        "color": "#2563eb",
        "json_key": "13",
    },
    {
        "num": 14,
        "title": "Hệ thống nối đất và chống sét",
        "color": "#ea580c",
        "json_key": "14",
    },
]

# Identify exercise (Bài tập) questions from split files + curated exercise numbers for Ch 7, 9, 10, 11
bt_c34_qs, _ = load_questions("bai_tap_c34.html")
bt_c8_qs, _ = load_questions("trac_nghiem_ccd_chuong_8_bai_tap.html")
bt_keys = {norm_key(q["question"]) for q in bt_c34_qs + bt_c8_qs}

# Explicit 1-based question numbers within each chapter that are calculation / sizing / diagram exercises
EXTRA_BT_NUMS = {
    7: {5, 6, 7, 8, 9},
    9: {
        19, 21, 23, 24, 25, 26, 28, 31, 61, 62, 63, 66, 80, 81, 85, 88,
        93, 95, 97, 102, 103, 106, 110, 113, 120, 121, 122, 123, 139,
    },
    10: {8, 10, 39, 41, 56, 88, 89, 90},
    11: {
        1, 2, 3, 4, 5, 6, 7, 10, 24, 25, 26, 27, 28, 29, 31, 32, 35, 40,
        45, 50, 56, 58, 63, 68, 69, 70, 71, 73, 74, 75, 79, 80, 81, 82, 83,
    },
}

ch12_14_path = os.path.join(DATA_DIR, "ch12_14.json")
with open(ch12_14_path, "r", encoding="utf-8") as fp:
    CH12_14_DATA = json.load(fp)

overrides_path = os.path.join(DATA_DIR, "verified_overrides.json")
VERIFIED_OVERRIDES = {}
if os.path.exists(overrides_path):
    with open(overrides_path, "r", encoding="utf-8") as fp:
        VERIFIED_OVERRIDES = json.load(fp)

chapters = []
questions = []
handbooks = {}
gid = 0

for ch_idx, spec in enumerate(CHAPTER_SPECS):
    ch_theory_count = 0
    ch_bt_count = 0
    ch_num = spec["num"]

    if "json_key" in spec:
        raw_qs = CH12_14_DATA[spec["json_key"]]
        for local_i, item in enumerate(raw_qs, start=1):
            q_html = item.get("question", "")
            d_html = item.get("diagram", "")
            e_html = item.get("explanation", "")
            opts = item.get("options", [])
            is_bt = bool(item.get("bt", False))
            tag = f"Chương {ch_num} · Bài tập · Câu {local_i}" if is_bt else f"Chương {ch_num} · Câu {local_i}"

            plain_parts = [strip_html(q_html), strip_html(d_html)] + [strip_html(o) for o in opts] + [strip_html(e_html)]
            plain = " ".join(p for p in plain_parts if p)

            q_obj = {
                "id": gid,
                "ch": ch_idx,
                "tag": tag,
                "bt": is_bt,
                "q": q_html,
                "opts": opts,
                "ans": int(item["answer"]),
                "exp": e_html,
                "plain": plain,
            }
            if d_html:
                q_obj["diagram"] = d_html
            questions.append(q_obj)
            gid += 1
            if is_bt:
                ch_bt_count += 1
            else:
                ch_theory_count += 1
    else:
        for fn, sub_label in spec["files"]:
            raw_qs, raw_txt = load_questions(fn)
            if fn == "trac-nghiem-ccd-chuong-3.html":
                handbooks["c3"] = extract_handbook(raw_txt)
            elif fn == "trac-nghiem-ccd-chuong-4.html":
                handbooks["c4"] = extract_handbook(raw_txt)

            for local_i, item in enumerate(raw_qs, start=1):
                q_html = extract_images_in_html(item.get("question", ""))
                d_html = extract_images_in_html(item.get("diagram", ""))
                e_html = extract_images_in_html(item.get("explanation", ""))
                opts = [extract_images_in_html(o) for o in item.get("options", [])]

                is_bt = (
                    (sub_label == "Bài tập")
                    or (norm_key(item.get("question", "")) in bt_keys)
                    or (local_i in EXTRA_BT_NUMS.get(ch_num, set()))
                )
                if sub_label:
                    tag = f"Chương {ch_num} · {sub_label} · Câu {local_i}"
                elif is_bt:
                    tag = f"Chương {ch_num} · Bài tập · Câu {local_i}"
                else:
                    tag = f"Chương {ch_num} · Câu {local_i}"

                plain_parts = [strip_html(q_html), strip_html(d_html)] + [strip_html(o) for o in opts] + [strip_html(e_html)]
                plain = " ".join(p for p in plain_parts if p)

                q_obj = {
                    "id": gid,
                    "ch": ch_idx,
                    "tag": tag,
                    "bt": is_bt,
                    "q": q_html,
                    "opts": opts,
                    "ans": int(item["answer"]),
                    "exp": e_html,
                    "plain": plain,
                }
                if d_html:
                    q_obj["diagram"] = d_html
                questions.append(q_obj)
                gid += 1
                if is_bt:
                    ch_bt_count += 1
                else:
                    ch_theory_count += 1

    chapters.append({
        "id": ch_idx,
        "num": ch_num,
        "title": spec["title"],
        "color": spec["color"],
        "count": ch_theory_count,
        "btCount": ch_bt_count,
    })

# Structured study notes for "Trọng tâm từng chương" & "Ghi nhớ lý thuyết"
NOTES = [
    {
        "ch": 0,
        "html": """
<p>Nắm vững vai trò, yêu cầu kỹ thuật – kinh tế, phân loại hộ tiêu thụ và các cấp điện áp tiêu chuẩn trong hệ thống điện Việt Nam.</p>
<h3>Đặc điểm & yêu cầu cung cấp điện</h3>
<p>Hệ thống cung cấp điện công nghiệp và tòa nhà phải đảm bảo <b>độ tin cậy cung cấp điện</b>, <b>chất lượng điện năng</b> (điện áp, tần số 50 Hz, sóng hài), <b>an toàn</b> cho người & thiết bị, tính linh hoạt và hiệu quả kinh tế.</p>
<h3>Phân loại hộ tiêu thụ theo độ tin cậy</h3>
<p><b>Loại 1:</b> Mất điện gây nguy hiểm tính mạng, thiệt hại kinh tế nghiêm trọng, rối loạn an ninh – quốc phòng (bệnh viện, sân bay, hầm mỏ, nhà máy hóa chất…) → yêu cầu ít nhất 2 nguồn độc lập + nguồn dự phòng (máy phát/UPS).<br>
<b>Loại 2:</b> Mất điện gây thiệt hại kinh tế đáng kể, ngừng sản xuất hàng loạt → dùng 2 nguồn hoặc mạch vòng có chuyển nguồn.<br>
<b>Loại 3:</b> Các phụ tải còn lại, cho phép mất điện trong thời gian sửa chữa sự cố (nhà ở, xưởng nhỏ).</p>
<h3>Cấp điện áp tiêu chuẩn</h3>
<p>Hạ áp: ≤ 1 kV (220/380 V hoặc 230/400 V). Trung áp: > 1 kV đến 35 kV (thường 22 kV, 35 kV; mạng cũ 6, 10, 15 kV). Cao áp: 110 kV, 220 kV. Siêu cao áp: 500 kV.</p>
""",
    },
    {
        "ch": 1,
        "html": """
<p>So sánh và lựa chọn phương án thiết kế cung cấp điện tối ưu về mặt kinh tế – kỹ thuật khi có nhiều phương án đạt yêu cầu kỹ thuật.</p>
<h3>Các chỉ tiêu kinh tế kỹ thuật cốt lõi</h3>
<p><b>Vốn đầu tư ban đầu ($K$):</b> Chi phí thiết bị, dây dẫn, trạm biến áp, xây lắp.<br>
<b>Chi phí vận hành hàng năm ($C$):</b> Gồm khấu hao cơ bản, bảo trì – sửa chữa và chi phí tổn thất điện năng $\\Delta A \\cdot c_0$.<br>
<b>Hàm chi phí tính toán hàng năm ($Z$):</b> $Z = E_{tc} \\cdot K + C$ (hoặc quy đổi dòng tiền NPV, IRR, thời gian hoàn vốn $T_{hv}$). Phương án có $Z$ nhỏ nhất là tối ưu.</p>
<h3>Nguyên tắc so sánh phương án</h3>
<p>Các phương án đưa vào so sánh kinh tế phải <b>đảm bảo tương đương về mặt kỹ thuật</b> (độ tin cậy, chất lượng điện áp, điều kiện phát nóng, ngắn mạch). Khi chênh lệch $Z$ dưới 5%, ưu tiên yếu tố kỹ thuật, độ tin cậy và vận hành thuận lợi.</p>
""",
    },
    {
        "ch": 2,
        "html": """
<p>Xác định phụ tải tính toán ($P_{tt}, Q_{tt}, S_{tt}, I_{tt}$) là bước nền tảng để chọn MBA, dây dẫn và thiết bị đóng cắt.</p>
<h3>Các đại lượng & hệ số đặc trưng</h3>
<p><b>Hệ số sử dụng $K_u$:</b> Tỷ số công suất trung bình thực tế so với công suất định mức thiết bị.<br>
<b>Hệ số đồng thời $K_s$:</b> Xét xác suất các thiết bị không chạy cực đại cùng lúc ($K_s \\le 1$).<br>
<b>Thời gian sử dụng công suất cực đại $T_{max}$:</b> $T_{max} = A_{năm} / P_{max}$ (với đồ thị ngày lặp đều: $T_{max} = 365 \\cdot A_{24} / P_{max}$).</p>
<h3>Sổ tay tra bảng nhanh Chương 3 (Giáo trình & QCVN 01:2021)</h3>
<div class="ref-grid">""" + handbooks.get("c3", "") + """</div>
""",
    },
    {
        "ch": 3,
        "html": """
<p>Tính toán tổn thất điện áp ($\\Delta U, \\Delta U\\%$), tổn thất công suất ($\\Delta P, \\Delta Q$) và tổn thất điện năng ($\\Delta A$) trên mạng phân phối hình tia và phụ tải phân bố.</p>
<h3>Sổ tay công thức nhanh Chương 4</h3>
<div class="ref-grid">""" + handbooks.get("c4", "") + """</div>
""",
    },
    {
        "ch": 4,
        "html": """
<p>Cấu trúc sơ đồ lưới trung – hạ áp, các chế độ nối đất trung tính (TT, TN-C, TN-S, TN-C-S, IT) và phương thức vận hành mạng phân phối.</p>
<h3>Các dạng sơ đồ lưới phân phối</h3>
<p><b>Hình tia (Radial):</b> Đơn giản, bảo vệ dễ, chi phí thấp nhưng độ tin cậy thấp khi sự cố nhánh chính.<br>
<b>Phân nhánh / liên thông:</b> Tiết kiệm cáp, dùng cho phụ tải phân bố dọc tuyến.<br>
<b>Mạch vòng (Ring) vận hành hở:</b> Độ tin cậy cao, cô lập sự cố nhanh bằng LBS/Recloser hoặc RMU.</p>
<h3>Sơ đồ nối đất hạ áp theo IEC 60364</h3>
<p><b>TT:</b> Trung tính nguồn nối đất trực tiếp; vỏ thiết bị nối đất độc lập → bắt buộc dùng RCD chống giật.<br>
<b>TN-S:</b> Dây trung tính N và dây bảo vệ PE tách riêng hoàn toàn → an toàn cao, giảm nhiễu EMC.<br>
<b>TN-C:</b> Dùng chung dây PEN (chỉ áp dụng tiết diện Cu ≥ 10 mm² hoặc Al ≥ 16 mm²).<br>
<b>IT:</b> Trung tính nguồn cách ly hoặc nối đất qua tổng trở lớn → sự cố chạm vỏ lần 1 vẫn vận hành liên tục (phòng mổ, dây chuyền đặc biệt).</p>
""",
    },
    {
        "ch": 5,
        "html": """
<p>Lựa chọn vị trí, số lượng, công suất, loại trạm biến áp (treo, giàn, nền, hợp bộ Kiosk, trong nhà) và chế độ quá tải cho phép của máy biến áp.</p>
<h3>Chọn số lượng & công suất MBA</h3>
<p><b>Trạm 1 MBA:</b> Cho hộ loại 3 (hoặc loại 2 có nguồn dự phòng hạ áp): $S_{đmB} \\ge S_{tt}$.<br>
<b>Trạm 2 MBA:</b> Cho hộ loại 1 và loại 2. Khi sự cố 1 MBA, MBA còn lại phải gánh được phụ tải sự cố với hệ số quá tải sự cố $k_{qt} = 1{,}4$ (trong 5 ngày đêm, mỗi ngày ≤ 6 giờ): $S_{đmB} \\ge S_{tt.sc} / 1{,}4$.<br>
<b>Hệ số mang tải kinh tế:</b> Thường chọn $\\beta \\approx 0{,}65 \\div 0{,}85$; tổn thất công suất MBA gồm tổn thất không tải $\\Delta P_0$ và tổn thất ngắn mạch $\\Delta P_N \\cdot \\beta^2$.</p>
<h3>Đặt trạm biến áp</h3>
<p>Đặt gần <b>tâm phụ tải điện</b> để giảm tổn thất điện áp & điện năng, đồng thời xét đường đưa cáp, thông gió, phòng cháy chữa cháy (MBA khô cho tầng hầm/nhà cao tầng, MBA dầu ngoài trời hoặc phòng chống cháy riêng).</p>
""",
    },
    {
        "ch": 6,
        "html": """
<p>Tính toán dòng điện ngắn mạch 3 pha ($I_N^{(3)}$), dòng xung kích ($i_{xk}$) để chọn khả năng cắt (Icu/Ics) và kiểm tra ổn định nhiệt – động của thiết bị & dây dẫn.</p>
<h3>Các thành phần tổng trở ngắn mạch</h3>
<p><b>Nguồn / Hệ thống:</b> $X_S = U_{tb}^2 / S_N''$ (hoặc theo $I_N''$ tại thanh cái trung áp).<br>
<b>Máy biến áp:</b> $Z_B = \\frac{u_N\\%}{100} \\cdot \\frac{U_{đm}^2}{S_{đmB}}$; $R_B = \\frac{\\Delta P_N \\cdot U_{đm}^2}{S_{đmB}^2}$; $X_B = \\sqrt{Z_B^2 - R_B^2}$.<br>
<b>Đường dây / Cáp:</b> $R_d = r_0 \\cdot L$, $X_d = x_0 \\cdot L$ (chú ý quy đổi về cùng cấp điện áp).</p>
<h3>Dòng ngắn mạch 3 pha & dòng xung kích</h3>
<p><b>Dòng ngắn mạch 3 pha:</b> $I_N^{(3)} = \\frac{c \\cdot U_{đm}}{\\sqrt{3} \\cdot Z_\\Sigma}$ (với hệ số điện áp $c = 1{,}05$ hoặc $1{,}1$ theo IEC 60909).<br>
<b>Dòng xung kích:</b> $i_{xk} = \\sqrt{2} \\cdot k_{xk} \\cdot I_N^{(3)}$ (trong đó $k_{xk} \\in [1{,}0; 2{,}0]$ phụ thuộc tỷ số $R/X$; hạ áp xa nguồn thường $k_{xk} \\approx 1{,}02 \\div 1{,}3$, gần MBA $1{,}5 \\div 1{,}8$).<br>
<b>Đóng góp dòng ngắn mạch từ động cơ:</b> Động cơ không đồng bộ đang chạy bơm dòng ngược vào điểm sự cố khi ngắn mạch ở gần cực động cơ ($I_{N.ĐC} \\approx (4 \\div 6) I_{đm}$).</p>
""",
    },
    {
        "ch": 7,
        "html": """
<p>Cấu tạo cáp trung – hạ thế (XLPE, PVC, Cu/Al), các phương pháp lựa chọn tiết diện dây dẫn và hiệu chỉnh dòng điện cho phép theo điều kiện lắp đặt.</p>
<h3>Các phương pháp chọn tiết diện dây dẫn</h3>
<p><b>Theo điều kiện phát nóng cho phép ($I_{cp}$):</b> Áp dụng cho lưới hạ áp, lưới công suất nhỏ hoặc $T_{max}$ thấp. Yêu cầu: $k_1 \\cdot k_2 \\cdot k_3 \\cdot I_{cp} \\ge I_{tt}$ (hiệu chỉnh theo nhiệt độ môi trường, cách lắp đặt, số cáp đặt kề nhau).<br>
<b>Theo mật độ dòng điện kinh tế ($J_{kt}$):</b> $F_{kt} = I_{max} / J_{kt}$, áp dụng cho lưới trung/cao áp truyền tải công suất lớn, $T_{max}$ cao.<br>
<b>Kiểm tra bổ sung:</b> Tổn thất điện áp cho phép $\\Delta U\\% \\le [\\Delta U\\%]$, ổn định nhiệt khi ngắn mạch ($S \\ge \\frac{I_N \\sqrt{t}}{k}$), độ bền cơ học và phối hợp bảo vệ với CB ($I_B \\le I_n \\le I_Z$).</p>
<h3>Ký hiệu & tiêu chuẩn cáp</h3>
<p>Cách điện <b>XLPE</b> chịu nhiệt độ làm việc dài hạn 90°C (ngắn mạch 250°C), cao hơn <b>PVC</b> (70°C / 160°C). Tiêu chuẩn phổ biến: IEC 60502-1 (cáp 1–3 kV), IEC 60502-2 (cáp trung thế 6–30 kV), TCVN 5935.</p>
""",
    },
    {
        "ch": 8,
        "html": """
<p>Nguyên lý, thông số kỹ thuật, ký hiệu và phạm vi ứng dụng của khí cụ đóng cắt hạ áp (MCB, MCCB, ACB, RCD/RCCB/RCBO, cầu chì) và trung áp (DS, LBS, FCO, VCB, Recloser, RMU, LA, CT/VT).</p>
<h3>Thiết bị đóng cắt hạ áp</h3>
<p><b>MCB (IEC 60898):</b> Dân dụng/nhánh nhỏ ($I_n \\le 125$ A), đường cong tác động từ loại B ($3\\text{--}5 I_n$), C ($5\\text{--}10 I_n$), D ($10\\text{--}20 I_n$).<br>
<b>MCCB (IEC 60947-2):</b> Công nghiệp ($I_n$ đến ~1600 A), $I_{cu}$ lớn, chỉnh được dòng cắt nhiệt/từ.<br>
<b>ACB:</b> Máy cắt không khí tủ tổng ($I_n$ đến 6300 A), tích hợp rơ-le bảo vệ điện tử (L-S-I-G), có điều khiển đóng cắt từ xa.<br>
<b>RCD / RCCB / RCBO:</b> Bảo vệ chống dòng rò/điện giật (30 mA cho bảo vệ người; 100–300 mA cho chống cháy nổ). RCBO tích hợp cả quá tải/ngắn mạch + chống rò.</p>
<h3>Thiết bị đóng cắt & đo lường trung áp</h3>
<p><b>DS (Dao cách ly):</b> Chỉ đóng/cắt không tải, tạo khoảng hở nhìn thấy an toàn.<br>
<b>LBS (Dao cắt phụ tải):</b> Đóng/cắt được dòng tải định mức, không cắt được dòng ngắn mạch (thường ghép cầu chì ống).<br>
<b>FCO (Cầu chì tự rơi):</b> Bảo vệ quá tải/ngắn mạch cho MBA phân phối, tự rơi ống chì khi chảy.<br>
<b>VCB / SF6 & Recloser:</b> Cắt được dòng ngắn mạch; Recloser có chức năng tự đóng lại khi sự cố thoáng qua.<br>
<b>LA (Chống sét van):</b> Bảo vệ quá điện áp khí quyển & thao tác.<br>
<b>CT (Biến dòng) & VT/PT (Biến áp đo lường):</b> Thứ cấp CT không được để hở mạch; thứ cấp VT không được để ngắn mạch.</p>
""",
    },
    {
        "ch": 9,
        "html": """
<p>Các đại lượng quang học cơ bản, đặc trưng nguồn sáng, tiêu chuẩn chiếu sáng TCVN 7114-1 và phương pháp tính toán chiếu sáng (phương pháp hệ số sử dụng quang thông & phương pháp đơn vị công suất).</p>
<h3>Các đại lượng quang học cốt lõi</h3>
<p><b>Quang thông $\\Phi$ (lm – lumen):</b> Tổng lượng ánh sáng phát ra từ nguồn sáng.<br>
<b>Cường độ sáng $I$ (cd – candela):</b> $I = d\\Phi / d\\Omega$.<br>
<b>Độ rọi $E$ (lx – lux):</b> $E = \\Phi / S$ (lm/m²).<br>
<b>Độ chói $L$ (cd/m²):</b> Đặc trưng cảm nhận độ sáng chói đối với mắt người.<br>
<b>Hiệu suất phát quang (lm/W), Chỉ số hoàn màu CRI ($R_a \\le 100$), Nhiệt độ màu CCT (K):</b> Ấm (~2700–3000 K), trung tính (~4000 K), lạnh/trắng sáng (~5000–6500 K).</p>
<h3>Tính toán chiếu sáng theo phương pháp quang thông</h3>
<p>Số lượng bộ đèn: $N = \\frac{E_{tc} \\cdot S \\cdot K_{dt}}{\\Phi_{đèn} \\cdot U_F \\cdot M_F}$ (hoặc $N = \\frac{E_{tc} \\cdot S}{\\Phi_{đèn} \\cdot K_{sd} \\cdot K_{bt}}$, trong đó $K_{bt} = 1/K_{dt}$ là hệ số bảo trì, $K_{sd}$ là hệ số sử dụng phụ thuộc chỉ số phòng $i = \\frac{a \\cdot b}{h_{tt}(a+b)}$ và hệ số phản xạ trần – tường – sàn).</p>
""",
    },
    {
        "ch": 10,
        "html": """
<p>Ý nghĩa nâng cao hệ số công suất $\\cos\\varphi$, tính toán dung lượng bù phản kháng, phân loại phương pháp bù, sóng hài bậc cao và bộ lọc sóng hài.</p>
<h3>Tính toán dung lượng bù công suất phản kháng</h3>
<p>Công suất phản kháng cần bù để nâng hệ số công suất từ $\\cos\\varphi_1$ lên $\\cos\\varphi_2$:<br>
$Q_{bù} = P \\cdot (\\tan\\varphi_1 - \\tan\\varphi_2)$ (kVAr).<br>
<b>Lợi ích của bù:</b> Giảm dòng điện trên dây dẫn & MBA → giảm tổn thất công suất $\\Delta P$, giảm tổn thất điện áp $\\Delta U$, giải phóng công suất MBA, tránh bị phạt tiền công suất phản kháng (ở Việt Nam yêu cầu $\\cos\\varphi \\ge 0{,}9$).</p>
<h3>Phương pháp & thiết bị bù</h3>
<p><b>Bù tập trung</b> (tại thanh cái chính), <b>bù nhóm</b> (tại tủ phân phối), <b>bù riêng/cục bộ</b> (ngay cực động cơ – giảm tổn thất tốt nhất).<br>
<b>Thiết bị:</b> Tụ bù tĩnh (hạ/trung áp), tụ bù tự động nhiều cấp (điều khiển bằng bộ điều khiển hệ số công suất + contactor/thyristor), máy bù đồng bộ, SVC/STATCOM (bù ứng động nhanh).</p>
<h3>Sóng hài & cuộn kháng lọc hài</h3>
<p>Tải phi tuyến (biến tần, chỉnh lưu, bộ nguồn xung, lò hồ quang) sinh ra <b>sóng hài bậc lẻ</b> ($h = 3, 5, 7, 11, 13\\dots$), làm tăng chỉ số méo dạng tổng $THD_U, THD_I$, gây nóng dây trung tính (hài bậc 3), và nguy cơ <b>cộng hưởng song song</b> với tụ bù.<br>
<b>Biện pháp:</b> Mắc nối tiếp <b>cuộn kháng cản/lọc hài (detuned reactor)</b> với tụ bù (thường $p = 7\\%$ để tránh cộng hưởng bậc 5 hoặc $p = 14\\%$ cho bậc 3), bộ lọc thụ động LC hoặc bộ lọc tích cực (Active Harmonic Filter – AHF).</p>
""",
    },
    {
        "ch": 11,
        "html": """
<p>Tác dụng của dòng điện lên cơ thể người, các ngưỡng dòng/áp an toàn, chu kỳ kiểm tra dụng cụ cách điện và quy trình cấp cứu người bị điện giật.</p>
<h3>Ngưỡng an toàn & điện áp tiếp xúc / điện áp bước</h3>
<p><b>Dòng điện an toàn lớn nhất:</b> Xoay chiều (AC) $< 10\\text{ mA}$, một chiều (DC) $< 50\\text{ mA}$.<br>
<b>Điện áp an toàn (IEC 60364-4-41):</b> Môi trường khô $< 50\\text{ V}$ AC ($\\le 120\\text{ V}$ DC); môi trường ẩm ướt $< 25\\text{ V}$; ngập nước $< 12\\text{ V}$.<br>
<b>Điện áp bước:</b> Khi chạm đất, cấm người lại gần trong phạm vi <b>4–5 m</b> (trong nhà) và <b>8–10 m</b> (ngoài trời).</p>
<h3>Chu kỳ kiểm tra định kỳ dụng cụ an toàn điện</h3>
<p><b>Găng tay & ủng cách điện:</b> 6 tháng/lần · <b>Thang xếp (thử tải 200 kg/5 phút):</b> 1 năm/lần · <b>Kìm cách điện:</b> 2 năm/lần · <b>Sào đo điện:</b> 3 năm/lần.</p>
<h3>Sơ cứu người bị điện giật</h3>
<p>Việc đầu tiên bắt buộc là <b>cắt điện hoặc cô lập nạn nhân khỏi nguồn điện</b> an toàn. Hô hấp nhân tạo hiệu quả nhất là <b>miệng–miệng</b> (khởi đầu 5 lần trong 10 giây); ép tim ngoài lồng ngực <b>60 lần/phút</b>; kết hợp ép tim – thổi ngạt theo tỷ lệ <b>5:1</b> (12 chu kỳ/phút).</p>
""",
    },
    {
        "ch": 12,
        "html": """
<p>Các nhóm biện pháp bảo vệ an toàn cho người (tiếp xúc trực tiếp, gián tiếp, SELV/PELV/FELV, RCD), bảo vệ thiết bị và cấp bảo vệ vỏ thiết bị theo mã IP.</p>
<h3>Bảo vệ chống điện giật cho người</h3>
<p><b>Chống tiếp xúc trực tiếp (3 nhóm):</b> Bọc cách điện, rào chắn/tấm chắn, đặt ngoài tầm tay với, giới hạn dòng và bảo vệ bổ sung bằng <b>RCD $\\le 30\\text{ mA}$</b>.<br>
<b>Chống tiếp xúc gián tiếp:</b> Nối đất vỏ kim loại thiết bị, nối liên kết đẳng thế, tự động cắt nguồn khi sự cố chạm vỏ.<br>
<b>Chống đồng thời trực tiếp & gián tiếp:</b> Dùng điện áp cực thấp <b>SELV</b> (cách ly hoàn toàn, <b>không nối đất</b>), <b>PELV</b> (có nối đất bảo vệ). Lưu ý <b>FELV</b> là hệ thống <i>chức năng</i> điện áp cực thấp.<br>
<b>Chống cháy bằng RCD:</b> Dòng tác động dư $I_{\\Delta n} \\le 300\\text{ mA}$ (QCVN 12:2014/BXD).</p>
<h3>Mã bảo vệ chống xâm nhập IP (IEC 60529)</h3>
<p><b>Chữ số thứ 1 (0–6):</b> Chống vật thể rắn & bụi (2: $> 12{,}5\\text{ mm}$; 5: chống bụi; 6: kín bụi hoàn toàn).<br>
<b>Chữ số thứ 2 (0–8):</b> Chống chất lỏng/nước (0: không chống nước; 5: tia nước phun; 8: ngâm liên tục). Ví dụ: <b>IP25</b> (rắn $> 12{,}5\\text{ mm}$ + nước phun), <b>IP50</b> (chống bụi + không chống nước), <b>IP68</b> (kín bụi + ngâm nước liên tục).</p>
""",
    },
    {
        "ch": 13,
        "html": """
<p>Phân loại sơ đồ nối đất hạ áp (TT, TN-C, TN-S, TN-C-S, IT), quy chuẩn thi công & đo điện trở nối đất, bảo vệ chống sét đánh trực tiếp (Franklin, ESE) và chống sét lan truyền (SSD, SRF, SPD tín hiệu).</p>
<h3>Sơ đồ nối đất & yêu cầu kỹ thuật</h3>
<p><b>Ký hiệu:</b> Chữ đầu chỉ nguồn (<b>T</b>: trung tính nối đất; <b>I</b>: cách ly/trở kháng cao); chữ hai chỉ vỏ thiết bị (<b>T</b>: nối đất độc lập; <b>N</b>: nối dây trung tính/PE từ nguồn). Trong nhà ở/công cộng chỉ dùng <b>TT, TN-S, IT</b>; phòng mổ y tế bắt buộc dùng <b>IT</b>.<br>
<b>Tiết diện dây PE:</b> $S_{ph} \\le 16\\text{ mm}^2 \\Rightarrow S_{PE} = S_{ph}$; $16 < S_{ph} \\le 35\\text{ mm}^2 \\Rightarrow 16\\text{ mm}^2$; $S_{ph} > 35\\text{ mm}^2 \\Rightarrow S_{ph}/2$. Dây PE đi riêng tối thiểu 2,5 mm² (có bảo vệ cơ) / 4 mm² (không bảo vệ cơ). Dây thép chôn đất không chống ăn mòn $\\ge 50\\text{ mm}^2$.<br>
<b>Cọc & điện trở nối đất:</b> Cọc thép bọc đồng $\\Phi = 13\\text{--}16\\text{ mm}$, dài 2,4 m hoặc 3 m, khoảng cách cọc $a \\ge 2L$ (tránh hiệu ứng màn che), liên kết bằng cáp đồng trần ($\\ge 50\\text{ mm}^2$ cho chống sét). Yêu cầu $R_đ \\le 4\\,\\Omega$ (trung tính MBA, an toàn, thông tin) và $R_đ \\le 10\\,\\Omega$ (chống sét). Đo bằng 3 cực/Ampere–Volt kế khoảng cách cọc $\\ge 20\\text{ m}$.</p>
<h3>Bảo vệ chống sét trực tiếp & lan truyền</h3>
<p><b>Chống sét trực tiếp:</b> Hệ thống bên ngoài gồm bộ phận thu sét, dây dẫn xuống đất ($\\ge 2$ dây nếu công trình cao $\\ge 28\\text{ m}$; cáp chống nhiễu Ericore 7 lớp, E1 cho chiều dài $< 60\\text{ m}$) và mạng nối đất. Kim Franklin: góc bảo vệ <b>45°</b> (1 kim / công trình $< 20\\text{ m}$) và <b>60°</b> (giữa 2 kim). Kim phóng điện sớm ESE tuân thủ <b>TCVN 8071:2009 / NFC 17-102</b>, 4 cấp bảo vệ (TCVN 9888:2013).<br>
<b>Chống sét lan truyền:</b> Xung <b>8/20 µs</b> (sét cảm ứng) và <b>10/350 µs</b> (sét trực tiếp). <b>Cắt sét (SSD)</b> mắc song song (MOV, TDS/TSG) bảo vệ điện cơ/chiếu sáng; <b>Lọc sét (SRF)</b> mắc nối tiếp (cắt sơ cấp + lọc LC + cắt thứ cấp, điện áp thông qua $< 240\\text{ V}$) bảo vệ điện tử; đường tín hiệu dùng 4 công nghệ (GDT, MOV, <b>SAD</b>/TVS tác động cực nhanh, hỗn hợp). Tốc độ đáp ứng SPD yêu cầu <b>$< 5\\text{ ns}$</b>.</p>
""",
    },
]

# Apply verified citations & answer fixes from data/verified_overrides.json
applied_overrides = 0
for q_obj in questions:
    ov = VERIFIED_OVERRIDES.get(str(q_obj["id"]))
    if ov:
        q_obj["ans"] = int(ov["ans"])
        q_obj["exp"] = ov["exp"]
        plain_parts = [strip_html(q_obj["q"]), strip_html(q_obj.get("diagram", ""))] + [strip_html(o) for o in q_obj["opts"]] + [strip_html(q_obj["exp"])]
        q_obj["plain"] = " ".join(p for p in plain_parts if p)
        applied_overrides += 1

payload = {
    "chapters": chapters,
    "questions": questions,
    "notes": NOTES,
    "handbooks": handbooks,
}

out_js = os.path.join(DATA_DIR, "questions.js")
with open(out_js, "w", encoding="utf-8") as fp:
    fp.write("window.CCD_DATA = ")
    json.dump(payload, fp, ensure_ascii=False, separators=(",", ":"))
    fp.write(";\n")

theory_total = sum(1 for q in questions if not q["bt"])
bt_total = sum(1 for q in questions if q["bt"])
print(f"Built {out_js}")
print(f"  Chapters : {len(chapters)}")
print(f"  Questions: {len(questions)} (Ly thuyet: {theory_total} | Bai tap: {bt_total} | Verified citations: {applied_overrides})")
print(f"  Images   : {len(saved_images)} unique PNGs ({sum(saved_images.values()) / 1024:.1f} KB total)")
print(f"  Data JS  : {os.path.getsize(out_js) / 1024:.1f} KB")
for c in chapters:
    bt_note = f" (+ {c['btCount']:2d} BT)" if c["btCount"] else ""
    print(f"    Ch {c['num']:2d}: {c['count']:3d} LT{bt_note:10s} - {c['title']}")
