def _pakaya_dedup_catalog(items):
    seen = {}
    order = []
    for it in items:
        if not isinstance(it, dict):
            k = f"raw_{len(order)}"
            order.append(k)
            seen[k] = it
            continue
        raw_id = str(it.get("id") or it.get("kode") or it.get("code") or "").strip().lower().replace("prod_", "").lstrip("#")
        key = raw_id.zfill(3) if raw_id.isdigit() else str(it.get("nama_produk") or it.get("title") or id(it)).strip().lower()
        if key not in seen:
            order.append(key)
        seen[key] = it
    out = [seen[k] for k in order]
    def _sort_num(x):
        if not isinstance(x, dict):
            return -1
        s = str(x.get("id") or x.get("kode") or x.get("code") or "").strip().lower().replace("prod_", "").lstrip("#")
        return int(s) if s.isdigit() else -1
    out.sort(key=_sort_num, reverse=True)
    return out


def _pakaya_write_timestamp(ws, row_num):
    try:
        from datetime import datetime, timezone, timedelta
        wib = timezone(timedelta(hours=7))
        now_str = datetime.now(wib).strftime("%Y-%m-%d %H:%M:%S WIB")
        headers = [str(h).strip().lower() for h in ws.row_values(1)]
        if "timestamp" in headers:
            ts_col = headers.index("timestamp") + 1
        elif "status" in headers:
            st_col = headers.index("status") + 1
            ts_col = st_col + 1
            ws.update_cell(1, ts_col, "timestamp")
        else:
            ts_col = len(headers) + 1
            ws.update_cell(1, ts_col, "timestamp")
        ws.update_cell(row_num, ts_col, now_str)
        print(f"Timestamp tercatat di baris {row_num}: {now_str}")
    except Exception as e:
        print("Info timestamp:", e)


def _pakaya_niche_copy(prod_code, prod_title="", prod_link=""):
    import random, json, urllib.request, urllib.parse
    code = str(prod_code).strip().lstrip("#").zfill(3)
    t = str(prod_title).strip().lower()
    if len(t) < 4 and str(prod_link).startswith("http"):
        try:
            req = urllib.request.Request(str(prod_link).strip(), headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8) as r:
                t = urllib.parse.unquote(r.geturl()).lower()
        except Exception:
            t = str(prod_link).lower()
    t = t.replace("-", " ").replace("_", " ")
    rain_kw = ("jas hujan","mantel","ponco","payung","raincoat","sepatu anti air","cover sepatu","mantol","kelelawar","sarung tangan","sarung jok","sarung hp","sarung galon","stelan hujan","setelan hujan","jas hujan gamis","jas hujan syari","jas hujan rok","jas hujan anak","ponco lengan","ponco celana","jas hujan transparan","disposable raincoat","pvc 0.25","pvc 0,25","anti rembes","waterproof","jas sepatu","cover tas","rain cover","payung lipat","payung transparan","payung golf")
    skin_kw = ("skincare","serum","sunscreen","suncsreen","sun screen","sunblock","spf 30","spf 40","spf 50","pa+++","sun stick","moisturizer","ceramide","niacinamide","sabun","toner","essence","cream","krim","lotion","facial","masker","parfum","lip tint","lip cream","lip balm","lip gloss","cleanser","micellar","body wash","body lotion","body scrub","lulur","deodorant","deodoran","shampoo","sampo","conditioner","mist","edp","edt","salicylic","hyaluronic","retinol","centella","cica","panthenol","glycolic","vitamin c","face wash","facial wash","gel cleanser","peeling","exfoliating","sheet mask","clay mask","sleeping mask","eye cream","acne patch","spot gel","setting spray","body serum","body butter","hand cream","lip serum","lip mask")
    outfit_kw = ("baju","gamis","koko","kemeja","tunik","hijab","jilbab","pashmina","khimar","celana","jaket","hoodie","kaos","tas wanita","tas selempang","ransel","sepatu","sandal","outfit","dress","rok","lebaran","idul fitri","idulfitri","ramadan","ramadhan","mukena","sarung","wadimor","atlas","sajadah","peci","songkok","kopiah","kaftan","abaya","sarimbit","couple keluarga","baju muslim","kurta","qurta","jubbah","jubah","thobe","kemko","baju takwa","baju taqwa","manset","inner dress","outer brokat","brukat","crinkle","ceruty","voal","bergo","mukena travel","mukena dewasa","mukena anak","bhs","gajah duduk","mangga","sapphire","ardiles","tasbih","sajadah travel","sajadah turki","peci rajut","songkok nasional","flatshoes","flat shoes","heels","wedges","loafers","selop","sandal kulit","tote bag","shoulder bag","sling bag","nastar","kastengel","kaastengels","putri salju","lidah kucing","sagu keju","kue semprit","kue kacang","kue lebaran","kue kering","cookies lebaran","kacang bawang","kacang mete","kacang mede","emping","rengginang","kurma","ajwa","sukari","medjool","khalas","tunisia","coklat arab","cokelat arab","kismis","arabian mix","sirup","marjan","abc squash","nata de coco","kolang kaling","selasih","hampers lebaran","hampers kue","parcel lebaran","parsel lebaran","toples kue","toples lebaran","toples kedap")
    niche = "rain" if any(k in t for k in rain_kw) else ("skin" if any(k in t for k in skin_kw) else ("outfit" if any(k in t for k in outfit_kw) else "rain"))
    with open("copy_pack.json", "r", encoding="utf-8") as jf:
        d = json.load(jf)[niche]
    i = random.randrange(len(d["H"]))
    nl = chr(10)
    return d["H"][i], d["D"][i].format(c=code) + f"{nl}{nl}Kode Produk: #{code}{nl}#shorts #racunshopee #rekomendasi", d["C"][i].format(c=code)


def pick_ready_row_by_wib_schedule(records):
    from datetime import datetime, timezone, timedelta
    now_wib = datetime.now(timezone(timedelta(hours=7)))
    hour = now_wib.hour
    day_odd = (now_wib.day % 2 == 1)

    rain_kw = ("jas hujan","mantel","ponco","payung","raincoat","sepatu anti air","cover sepatu","mantol","kelelawar","sarung tangan","sarung jok","sarung hp","sarung galon","stelan hujan","setelan hujan","jas hujan gamis","jas hujan syari","jas hujan rok","jas hujan anak","ponco lengan","ponco celana","jas hujan transparan","disposable raincoat","pvc 0.25","pvc 0,25","anti rembes","waterproof","jas sepatu","cover tas","rain cover","payung lipat","payung transparan","payung golf")
    outfit_kw = ("baju","gamis","koko","kemeja","tunik","hijab","jilbab","pashmina","khimar","celana","jaket","hoodie","kaos","tas wanita","tas selempang","ransel","sepatu","sandal","outfit","dress","rok","lebaran","idul fitri","idulfitri","ramadan","ramadhan","mukena","sarung","wadimor","atlas","sajadah","peci","songkok","kopiah","kaftan","abaya","sarimbit","couple keluarga","baju muslim","kurta","qurta","jubbah","jubah","thobe","kemko","baju takwa","baju taqwa","manset","inner dress","outer brokat","brukat","crinkle","ceruty","voal","bergo","mukena travel","mukena dewasa","mukena anak","bhs","gajah duduk","mangga","sapphire","ardiles","tasbih","sajadah travel","sajadah turki","peci rajut","songkok nasional","flatshoes","flat shoes","heels","wedges","loafers","selop","sandal kulit","tote bag","shoulder bag","sling bag","nastar","kastengel","kaastengels","putri salju","lidah kucing","sagu keju","kue semprit","kue kacang","kue lebaran","kue kering","cookies lebaran","kacang bawang","kacang mete","kacang mede","emping","rengginang","kurma","ajwa","sukari","medjool","khalas","tunisia","coklat arab","cokelat arab","kismis","arabian mix","sirup","marjan","abc squash","nata de coco","kolang kaling","selasih","hampers lebaran","hampers kue","parcel lebaran","parsel lebaran","toples kue","toples lebaran","toples kedap")
    skin_kw = ("skincare","serum","sunscreen","suncsreen","sun screen","sunblock","spf 30","spf 40","spf 50","pa+++","sun stick","moisturizer","ceramide","niacinamide","sabun","toner","essence","cream","krim","lotion","facial","masker","parfum","lip tint","lip cream","lip balm","lip gloss","cleanser","micellar","body wash","body lotion","body scrub","lulur","deodorant","deodoran","shampoo","sampo","conditioner","mist","edp","edt","salicylic","hyaluronic","retinol","centella","cica","panthenol","glycolic","vitamin c","face wash","facial wash","gel cleanser","peeling","exfoliating","sheet mask","clay mask","sleeping mask","eye cream","acne patch","spot gel","setting spray","body serum","body butter","hand cream","lip serum","lip mask")

    target_kw = rain_kw if hour < 19 else (outfit_kw if day_odd else skin_kw)

    ready_rows = [(idx, r) for idx, r in enumerate(records, start=2) if str(r.get("status", "")).strip().lower() == "ready"]
    if not ready_rows:
        return None, None

    for idx, r in ready_rows:
        title = (str(r.get("kategori", "")) + " " + str(r.get("nama_produk", "")) + " " + str(r.get("nama", ""))).lower()
        if any(k in title for k in target_kw):
            return idx, r

    return ready_rows[0]


def build_clean_catalog_from_records(records):
    try:
        records = [r for r in records if str(r.get("status", "")).strip().lower() in ("uploaded", "done", "terunggah") and str(r.get("id", "")).strip()]
        seen = set()
        uniq = []
        for r in records:
            nid = str(r.get("id", "")).strip().lstrip("#").zfill(3)
            if nid not in seen:
                seen.add(nid)
                r["id"] = nid
                uniq.append(r)
        uniq.sort(key=lambda x: int(x["id"]) if x["id"].isdigit() else 0, reverse=True)
        records = uniq
    except Exception:
        pass

    import html
    seen_ids = set()
    items = []
    for r in records:
        status = str(r.get("status", "")).strip().lower()
        if status not in ("uploaded", "done", "terunggah"):
            continue
        raw_id = str(r.get("id", "")).strip().lstrip("#")
        if not raw_id:
            continue
        norm_id = raw_id.zfill(3) if raw_id.isdigit() else raw_id
        if norm_id in seen_ids:
            continue
        seen_ids.add(norm_id)

        nama = str(r.get("nama_produk") or r.get("nama") or f"Produk Pilihan #{norm_id}").strip()
        harga = str(r.get("harga") or "Cek Promo di Shopee").strip()
        keunggulan = str(r.get("keunggulan") or "Produk pilihan terlaris & terpercaya").strip()
        link = ""
        for k, v in r.items():
            if "link" in k.lower() or "url" in k.lower():
                val = str(v).strip()
                if val.startswith("http") and "img" not in k.lower() and "image" not in k.lower():
                    link = val
                    break
        img_raw = str(r.get("image_url") or r.get("gambar") or "").strip()
        img = img_raw.split(",")[0].strip() if img_raw else ""
        sort_key = int(norm_id) if norm_id.isdigit() else 0
        items.append({
            "sort": sort_key,
            "id": norm_id,
            "nama": nama,
            "harga": harga,
            "keunggulan": keunggulan,
            "link": link or "https://shopee.co.id",
            "img": img
        })

    items.sort(key=lambda x: x["sort"], reverse=True)
    cards_html = []
    for it in items:
        img_tag = f'<img src="{html.escape(it["img"])}" alt="{html.escape(it["nama"])}" loading="lazy">' if it["img"] else ""
        cards_html.append(
            f'<div class="card" data-search="{html.escape((it["id"] + " " + it["nama"]).lower())}">'
            f'<div class="badge">#{html.escape(it["id"])}</div>'
            f'{img_tag}'
            f'<div class="info">'
            f'<h3>{html.escape(it["nama"])}</h3>'
            f'<p class="desc">{html.escape(it["keunggulan"])}</p>'
            f'<div class="price">{html.escape(it["harga"])}</div>'
            f'<a class="btn" href="{html.escape(it["link"])}" target="_blank" rel="noopener">Cek Promo &amp; Stok di Shopee &rarr;</a>'
            f'</div></div>'
        )

    top_id = items[0]["id"] if items else "020"
    full_html = f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Katalog Pilihan ID — Rekomendasi Produk Terlaris</title>
  <style>
    * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
    body {{ margin: 0; background: #f5f6f8; color: #1f2937; }}
    header {{ background: linear-gradient(135deg, #ee4d2d, #ff7337); color: #fff; padding: 20px 16px; text-align: center; position: sticky; top: 0; z-index: 10; box-shadow: 0 2px 8px rgba(0,0,0,.12); }}
    header h1 {{ margin: 0 0 6px; font-size: 20px; }}
    header p {{ margin: 0 0 12px; font-size: 13px; opacity: .95; }}
    #search {{ width: 100%; max-width: 520px; padding: 11px 14px; border: none; border-radius: 10px; font-size: 15px; outline: none; }}
    .container {{ max-width: 960px; margin: 16px auto 40px; padding: 0 12px; display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; }}
    .card {{ background: #fff; border-radius: 14px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,.06); position: relative; display: flex; flex-direction: column; }}
    .badge {{ position: absolute; top: 10px; left: 10px; background: #111827; color: #fbbf24; font-weight: 800; padding: 4px 10px; border-radius: 999px; font-size: 13px; }}
    .card img {{ width: 100%; height: 230px; object-fit: cover; background: #eee; }}
    .info {{ padding: 14px; display: flex; flex-direction: column; flex: 1; }}
    .info h3 {{ margin: 0 0 6px; font-size: 15px; line-height: 1.35; }}
    .desc {{ margin: 0 0 10px; font-size: 13px; color: #6b7280; flex: 1; }}
    .price {{ font-weight: 700; color: #ee4d2d; margin-bottom: 10px; font-size: 15px; }}
    .btn {{ display: block; text-align: center; background: #ee4d2d; color: #fff; text-decoration: none; padding: 11px; border-radius: 10px; font-weight: 700; font-size: 14px; }}
    .btn:hover {{ background: #d73211; }}
  </style>
</head>
<body>
  <header>
    <h1>Katalog Pilihan ID</h1>
    <p>Ketik nomor produk (misal: {top_id}) atau nama barang</p>
    <input id="search" type="text" placeholder="Cari nomor #001 - #{top_id}..." oninput="filterCards(this.value)">
  </header>
  <div class="container" id="grid">
    {"".join(cards_html)}
  </div>
  <script>
    function filterCards(q) {{
      q = q.toLowerCase().replace("#", "").trim();
      document.querySelectorAll(".card").forEach(c => {{
        c.style.display = c.dataset.search.includes(q) ? "flex" : "none";
      }});
    }}
  </script>
</body>
</html>"""
    build_clean_catalog_from_records(sheet.get_all_records())
    return len(items)


import os
import re
import json
import html
import time
import random
import asyncio
import textwrap
from urllib.parse import urlparse, unquote
import requests
import gspread
import edge_tts
import PIL.Image
from PIL import ImageDraw, ImageFont, ImageFilter
from moviepy.editor import ImageClip, AudioFileClip, CompositeVideoClip, concatenate_videoclips
from google.oauth2.service_account import Credentials as ServiceAccountCredentials
from google.oauth2.credentials import Credentials as UserCredentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

if not hasattr(PIL.Image, "ANTIALIAS"):
    PIL.Image.ANTIALIAS = PIL.Image.Resampling.LANCZOS

# ==========================================
# KONFIGURASI SAFE ZONE LAYAR HP (1080x1920)
# ==========================================
SAFE_MARGIN_LEFT = 65
SAFE_MARGIN_RIGHT = 155  # Ruang aman agar teks & tombol tidak tertumpuk ikon Like/Comment/Share
SAFE_CENTER_X = (SAFE_MARGIN_LEFT + (1080 - SAFE_MARGIN_RIGHT)) // 2  # Pusat visual aman = 495px

def clean_text(text):
    if not text:
        return ""
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'(?i)mall/star\+.*?(?=\.|!|$)', '', text)
    text = re.sub(r'(?i)login sekarang.*', '', text)
    text = re.sub(r'(?i)(cek|klik|buka|lihat)\s+(link\s+)?(di\s+)?deskripsi', 'cek link di bio profil channel ya', text)
    text = re.sub(r'(?i)\bkeunggulan(?:nya)?\s*[:\-]?\s*', '', text)
    text = re.sub(r'(?i)\bmanfaat\s+utama\s*[:\-]?\s*', '', text)
    text = re.sub(r'#\w+', '', text)
    text = re.sub(r'[⭐★<>]', '', text)
    text = re.sub(r'\s+', ' ', text).strip(" -.,!")
    return text

def extract_catalog_number(prod_id, fallback_idx=1):
    match = re.search(r'(\d+)', str(prod_id))
    if match:
        return match.group(1).zfill(3)
    return f"{fallback_idx:03d}"

def get_next_sequential_catalog_number(all_sheet_rows, col_map):
    max_num = 0
    id_col = col_map["id"]
    for row in all_sheet_rows[1:]:
        if id_col < len(row):
            raw_id = row[id_col].strip()
            match = re.search(r'(\d+)', raw_id)
            if match:
                val = int(match.group(1))
                if val > max_num:
                    max_num = val
    return f"{max_num + 1:03d}"

def sort_and_tidy_sheet_rows(sheet, all_sheet_rows, col_map):
    if len(all_sheet_rows) <= 2:
        return all_sheet_rows

    header = all_sheet_rows[0]
    num_cols = len(header)
    data_rows = []

    for orig_idx, row in enumerate(all_sheet_rows[1:]):
        padded = list(row) + [""] * max(0, num_cols - len(row))
        data_rows.append((orig_idx, padded))

    st_col = col_map["status"]
    id_col = col_map["id"]

    def sort_key(item):
        orig_idx, row = item
        status_val = row[st_col].strip().lower() if st_col < len(row) else ""
        id_val = row[id_col].strip() if id_col < len(row) else ""

        match = re.search(r'(\d+)', id_val)
        id_num = int(match.group(1)) if match else 999999999

        if status_val == "uploaded":
            group_rank = 0
            sub_rank = id_num
        elif status_val == "ready":
            group_rank = 1
            sub_rank = orig_idx
        elif status_val == "draft" or status_val == "":
            group_rank = 2
            sub_rank = orig_idx
        elif status_val == "skip":
            group_rank = 3
            sub_rank = orig_idx
        else:
            group_rank = 4
            sub_rank = orig_idx

        return (group_rank, sub_rank, orig_idx)

    sorted_items = sorted(data_rows, key=sort_key)
    sorted_rows_only = [item[1] for item in sorted_items]
    new_all_rows = [header] + sorted_rows_only

    if new_all_rows != all_sheet_rows:
        sheet.update("A2", sorted_rows_only, value_input_option="USER_ENTERED")
        print("Susunan baris Google Sheets berhasil dirapikan (Uploaded -> Ready -> Draft -> Skip).")
    else:
        print("Susunan baris Google Sheets sudah rapi.")

    return new_all_rows

def clean_truncated_product_title(raw_title):
    if not raw_title:
        return ""
    text = raw_title.strip()
    is_truncated = bool(re.search(r'(\.\.\.|…)\s*$', text))
    text = re.sub(r'(\.\.\.|…)+\s*$', '', text).strip()

    if is_truncated:
        words = text.split()
        if len(words) > 2:
            words.pop()
            if words and (words[-1].isdigit() or words[-1].upper() in [
                "LD", "PB", "SIZE", "UK", "UKURAN", "DAN", "YG", "YANG", "UNTUK", "DI", "KE"
            ]):
                words.pop()
            text = " ".join(words)

    text = re.sub(r'(?i)^(jual|beli|harga|promo|diskon)\s+', '', text)
    text = re.sub(r'(?i)\s*(\|\s*shopee indonesia|-\s*shopee indonesia|\|\s*shopee)$', '', text)
    text = clean_text(text)
    text = re.sub(r'(?i)\b(cod|bayar di tempat|termurah|terlaris|best seller|free ongkir|gratis ongkir|bisa cod)\b', '', text)
    text = re.sub(r'\s+', ' ', text).strip(" -.,/|")

    if text.isupper():
        text = text.title()

    return text

def extract_title_from_shopee_url_slug(url):
    if not url:
        return ""
    try:
        parsed = urlparse(url)
        path = unquote(parsed.path).strip("/")
        slug_match = re.match(r'^(.+?)-i\.\d+\.\d+$', path)
        if slug_match:
            raw_slug = slug_match.group(1)
            words = re.sub(r'[-_]+', ' ', raw_slug).strip()
            cleaned = clean_truncated_product_title(words)
            if len(cleaned) >= 6:
                return cleaned[:90]
    except Exception:
        pass
    return ""

def load_bold_font(size):
    for path in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "arialbd.ttf"
    ]:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()

def draw_centered_text(draw, text, center_x, center_y, font, fill, stroke_width=0, stroke_fill=None):
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = center_x - (text_w / 2) - bbox[0]
    y = center_y - (text_h / 2) - bbox[1]
    draw.text((x, y), text, fill=fill, font=font, stroke_width=stroke_width, stroke_fill=stroke_fill)

def draw_centered_multiline(draw, text, center_x, top_y, font, fill, line_spacing=14, stroke_width=0, stroke_fill=None):
    lines = text.split("\n")
    curr_y = top_y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font, stroke_width=stroke_width)
        line_w = bbox[2] - bbox[0]
        line_h = bbox[3] - bbox[1]
        x = center_x - (line_w / 2) - bbox[0]
        draw.text((x, curr_y - bbox[1]), line, fill=fill, font=font, stroke_width=stroke_width, stroke_fill=stroke_fill)
        curr_y += line_h + line_spacing
    return curr_y - top_y

def draw_auto_fit_pill_button(draw, text, center_x, center_y, start_font_size=36, max_box_width=830, pad_x=44, pad_y=22, fill=(225, 29, 72, 252)):
    font_size = start_font_size
    font = load_bold_font(font_size)
    stroke_w = 2

    while font_size >= 24:
        font = load_bold_font(font_size)
        bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
        text_w = bbox[2] - bbox[0]
        if text_w + (pad_x * 2) <= max_box_width:
            break
        font_size -= 2

    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    box_w = min(max_box_width, text_w + (pad_x * 2))
    box_h = text_h + (pad_y * 2)

    x1 = int(center_x - box_w / 2)
    y1 = int(center_y - box_h / 2)
    x2 = int(center_x + box_w / 2)
    y2 = int(center_y + box_h / 2)

    draw.rounded_rectangle(
        [x1, y1, x2, y2],
        radius=int(box_h / 2),
        fill=fill,
        outline=(255, 255, 255, 245),
        width=4
    )
    draw_centered_text(
        draw,
        text,
        center_x,
        center_y,
        font,
        (255, 255, 255, 255),
        stroke_width=stroke_w,
        stroke_fill=(120, 12, 35, 255)
    )

def split_narration_chunks(narration_text, max_chars_per_chunk=46):
    raw_sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', narration_text) if s.strip()]
    if not raw_sentences:
        raw_sentences = [narration_text.strip()]

    chunks = []
    for sent in raw_sentences:
        if len(sent) <= max_chars_per_chunk:
            chunks.append(sent)
        else:
            words = sent.split()
            curr = []
            curr_len = 0
            for w in words:
                if curr and curr_len + len(w) + 1 > max_chars_per_chunk:
                    chunks.append(" ".join(curr))
                    curr = [w]
                    curr_len = len(w)
                else:
                    curr.append(w)
                    curr_len += len(w) + (1 if curr_len > 0 else 0)
            if curr:
                chunks.append(" ".join(curr))
    return chunks if chunks else [narration_text]

def pick_best_affiliate_link(raw_cell):
    if not raw_cell:
        return ""
    lines = [line.strip() for line in raw_cell.splitlines() if line.strip().startswith("http")]
    if not lines:
        return ""
    for ln in lines:
        if any(domain in ln.lower() for domain in ["s.shopee.co.id", "shope.ee", "shp.ee"]):
            return ln
    for ln in lines:
        if "affiliate.shopee.co.id/offer/custom_link" not in ln.lower():
            return ln
    return ""

def pick_all_valid_urls(raw_cell, max_items=6):
    if not raw_cell:
        return []
    urls = []
    seen = set()
    for line in re.split(r'[\r\n]+', raw_cell):
        val = line.strip()
        if val.startswith("http") and val not in seen:
            seen.add(val)
            urls.append(val)
            if len(urls) >= max_items:
                break
    return urls

def pick_first_valid_url(raw_cell):
    urls = pick_all_valid_urls(raw_cell, max_items=1)
    return urls[0] if urls else ""

def auto_fetch_shopee_metadata(urls_to_try):
    meta = {"title": "", "image": "", "price": ""}
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8"
    }

    for target_url in urls_to_try:
        if not target_url or not target_url.startswith("http"):
            continue

        if not meta["title"]:
            slug_title = extract_title_from_shopee_url_slug(target_url)
            if slug_title:
                meta["title"] = slug_title

        try:
            resp = requests.get(target_url, headers=headers, timeout=12, allow_redirects=True)
            final_url = resp.url or target_url
            if not meta["title"]:
                slug_title = extract_title_from_shopee_url_slug(final_url)
                if slug_title:
                    meta["title"] = slug_title

            html_text = resp.text[:75000]

            if not meta["title"]:
                og_t = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']', html_text, re.IGNORECASE)
                if not og_t:
                    og_t = re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:title["\']', html_text, re.IGNORECASE)
                if not og_t:
                    og_t = re.search(r'<title[^>]*>([^<]+)</title>', html_text, re.IGNORECASE)
                if og_t:
                    cand_title = clean_truncated_product_title(html.unescape(og_t.group(1)))
                    if cand_title and "login" not in cand_title.lower() and "shopee indonesia" != cand_title.lower():
                        meta["title"] = cand_title[:90]

            if not meta["image"]:
                og_i = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\'](https?://[^"\']+)["\']', html_text, re.IGNORECASE)
                if not og_i:
                    og_i = re.search(r'<meta[^>]+content=["\'](https?://[^"\']+)["\'][^>]+property=["\']og:image["\']', html_text, re.IGNORECASE)
                if og_i:
                    img_url = og_i.group(1).strip()
                    if "susercontent.com" in img_url or img_url.startswith("http"):
                        meta["image"] = img_url
                if not meta["image"]:
                    suser_m = re.search(r'(https://down-[a-z]+\.img\.susercontent\.com/file/[a-zA-Z0-9_-]+(?:\.webp)?)', html_text)
                    if suser_m:
                        meta["image"] = suser_m.group(1)

            if not meta["price"]:
                pr_m = re.search(r'(Rp\s?\d{1,3}(?:[.,]\d{3})+)', html_text)
                if pr_m:
                    meta["price"] = pr_m.group(1).strip()

            if meta["title"] and meta["image"]:
                break
        except Exception as e:
            print(f"[INFO] Auto-fetch metadata dilewati untuk {target_url[:40]}: {e}")

    return meta

def get_column_map(header_row):
    default_map = {
        "id": 0,
        "nama_produk": 1,
        "keunggulan": 2,
        "harga_promo": 3,
        "link_toko": 4,
        "link_affiliate": 5,
        "image_url": 6,
        "status": 7
    }
    col_map = default_map.copy()
    for idx, raw_name in enumerate(header_row):
        name = raw_name.strip().lower()
        if name in col_map:
            col_map[name] = idx
    return col_map

def build_fallback_hook_and_script(nama_produk, keunggulan, no_katalog):
    nama_pendek = " ".join(clean_text(nama_produk).split()[:5]) or "produk pilihan ini"
    keunggulan_bersih = clean_text(keunggulan)
    if len(keunggulan_bersih) > 95:
        keunggulan_bersih = keunggulan_bersih[:95].rsplit(" ", 1)[0]

    lower_name = nama_produk.lower()
    if any(w in lower_name for w in ["hujan", "ponco", "raincoat", "mantel"]):
        hook_text = f"Wajib Sedia! {nama_pendek}"
        pembuka = random.choice([
            f"Baru sebentar di jalan pas hujan deras, tapi baju sudah basah kuyup? Coba pakai {nama_pendek} ini.",
            f"Musim hujan kayak sekarang, wajib banget sedia {nama_pendek} ini di bagasi atau jok motor kamu.",
            f"Banyak yang cari perlengkapan hujan yang awet dan gak gampang sobek, salah satunya {nama_pendek} ini.",
            f"Biar perjalanan tetap nyaman dan kering walau hujan lebat, {nama_pendek} ini bisa jadi andalan harian.",
            f"Pernah kesel air hujan masih merembes lewat sela jahitan? {nama_pendek} ini dirancang lebih rapat dan tangguh.",
            f"Buat kamu yang tiap hari berangkat atau pulang kerja naik motor, {nama_pendek} ini bakal kepake banget.",
            f"Daripada bolak-balik beli yang tipis dan cepat robek, mending sekalian pilih {nama_pendek} ini."
        ])
    elif any(w in lower_name for w in ["serum", "sunscreen", "cream", "toner", "moisturizer", "skincare", "cleanser", "facial", "lotion", "essence"]):
        hook_text = f"Rekomendasi Skincare! {nama_pendek}"
        pembuka = random.choice([
            f"Kulit terasa kusam dan butuh perawatan praktis yang nyaman dipakai harian? Coba rutin pakai {nama_pendek} ini.",
            f"Banyak yang cocok sama tekstur ringan dan formula {nama_pendek} ini karena gampang meresap di kulit.",
            f"Biar skin barrier tetap terjaga dan wajah tampak lebih cerah terawat setiap hari, {nama_pendek} ini layak dicoba.",
            f"Kalau kamu lagi cari perawatan wajah yang gak lengket buat aktivitas padat, {nama_pendek} ini pas banget.",
            f"Merawat kulit sebenarnya gak perlu langkah rumit, cukup mulai dari {nama_pendek} ini secara rutin.",
            f"Sering terpapar matahari dan polusi bikin wajah cepat lelah, {nama_pendek} ini bantu rawat kulitmu tiap hari.",
            f"Buat yang suka skincare dengan hasil lembap alami tanpa terasa berat di wajah, coba cek {nama_pendek} ini."
        ])
    else:
        hook_text = f"Inspirasi Outfit! {nama_pendek}"
        pembuka = random.choice([
            f"Potongannya jatuh dan adem saat dipakai seharian, {nama_pendek} ini bikin penampilan langsung terlihat rapi.",
            f"Lagi nyari model busana yang simpel tapi tetap kelihatan elegan buat acara spesial? {nama_pendek} ini jawabannya.",
            f"Banyak yang suka sama detail jahitan dan kenyamanan bahan dari {nama_pendek} ini karena gak gampang kusut.",
            f"Mau dipakai buat acara keluarga maupun kegiatan santai, {nama_pendek} ini gampang banget dipadupadankan.",
            f"Sekali lihat potongan dan pilihan warnanya, {nama_pendek} ini langsung kelihatan mewah tanpa terkesan berlebihan.",
            f"Kalau kamu butuh pakaian yang tetap terasa sejuk meski dipakai berjam-jam, {nama_pendek} ini patut masuk daftar.",
            f"Desainnya bersih dan timeless, jadi {nama_pendek} ini tetap cantik dipakai untuk berbagai suasana."
        ])

    isi = f"Keunggulannya, {keunggulan_bersih}." if keunggulan_bersih else "Bahannya nyaman dan cocok untuk pemakaian sehari-hari."
    penutup = random.choice([
        f"Yang mau samaan, cek link katalog di bio, profil channel dan pilih nomor {no_katalog}.",
        f"Detail ukuran dan warnanya sudah ada di link katalog di bio, profil channel nomor {no_katalog} ya.",
        f"Kalau tertarik, langsung buka link katalog di bio, profil channel lalu cari nomor {no_katalog}.",
        f"Untuk lihat pilihan lengkapnya, mampir ke link katalog di bio, profil channel dan ketik nomor {no_katalog}.",
        f"Biar gak salah pilih, langsung cek detailnya di link katalog di bio, profil channel nomor {no_katalog}."
    ])

    script = f"{pembuka} {isi} {penutup}"
    judul = f"{_pakaya_niche_copy(locals().get('kode_produk') or locals().get('prod_id') or locals().get('id_produk') or locals().get('nomor') or '027', locals().get('nama_produk') or locals().get('title') or '', locals().get('link_affiliate') or locals().get('link_shopee') or locals().get('url') or '')[0]} {nama_produk[:42]} #shorts" if nama_produk else f"{hook_text[:42]} #shorts"
    komentar = random.choice([
        f"Jujur menurut kalian {nama_pendek} ini beneran kepake tiap hari atau cuma lucu doang? (Kode #{no_katalog} ada di link bio ya)",
        f"Tim yang udah pernah pakai {nama_pendek}, spill dong awet gak? (Detail nomor #{no_katalog} cek di link bio)",
        f"Kira-kira {nama_pendek} model begini masih worth it gak sih dibeli sekarang? (Pilih #{no_katalog} di link bio)",
        f"Kalau buat dipakai harian, kalian lebih suka {nama_pendek} warna gelap atau cerah? (Kode #{no_katalog} di link bio)",
        f"Ada yang udah punya {nama_pendek} ini di rumah? Coba kasih rating 1 sampai 10 dong! (Nomor #{no_katalog} di link bio)",
        f"Awalnya ragu sama {nama_pendek} ini, tapi pas lihat detailnya jadi mikir dua kali. Menurut kalian gimana? (Cek #{no_katalog} di link bio)"
    ])
    return {"hook": hook_text, "hook_layar": hook_text, "deskripsi": script, "judul": judul, "narasi": script, "script": script, "komentar_pancingan": komentar}

def generate_github_pages_catalog(all_sheet_rows, col_map, output_path="index.html"):
    items = []
    for idx, row in enumerate(all_sheet_rows[1:], start=2):
        def cell_val(key):
            c_idx = col_map[key]
            return row[c_idx].strip() if c_idx < len(row) else ""

        st = cell_val("status").lower()
        aff = pick_best_affiliate_link(cell_val("link_affiliate"))
        if st in ["uploaded", "ready"] and aff.startswith("http"):
            no_kat = extract_catalog_number(cell_val("id"), idx - 1)
            nama = clean_truncated_product_title(cell_val("nama_produk")) or f"Produk Pilihan #{no_kat}"
            harga = cell_val("harga_promo")
            img = pick_first_valid_url(cell_val("image_url"))
            items.append({
                "row_idx": idx,
                "no_int": int(no_kat) if no_kat.isdigit() else idx,
                "no": no_kat,
                "nama": nama,
                "harga": harga,
                "link": aff,
                "img": img
            })

    items.sort(key=lambda x: x["no_int"], reverse=True)

    cards_html = []
    for it in items:
        safe_no = html.escape(it["no"])
        safe_nama = html.escape(it["nama"])
        safe_harga = html.escape(it["harga"]) if it["harga"] else "Cek harga promo di Shopee"
        safe_link = html.escape(it["link"], quote=True)
        safe_img = html.escape(it["img"], quote=True)
        search_attr = html.escape(f"{it['no']} {it['nama']}".lower(), quote=True)

        img_tag = (
            f'<img src="{safe_img}" alt="{safe_nama}" loading="lazy">'
            if safe_img else
            '<div class="no-img">Produk Pilihan</div>'
        )

        card = f"""
        <article class="card" id="item-{safe_no}" data-no="{safe_no}" data-search="{search_attr}">
            <div class="thumb">
                <span class="badge">#{safe_no}</span>
                {img_tag}
            </div>
            <div class="info">
                <h2>{safe_nama}</h2>
                <p class="price">{safe_harga}</p>
                <a class="btn" href="{safe_link}" target="_blank" rel="noopener noreferrer">Beli di Shopee &rarr;</a>
            </div>
        </article>
        """
        cards_html.append(card)

    html_doc = f"""<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Katalog Produk Pilihan</title>
    <style>
        :root {{
            --bg: #0f172a;
            --card: #1e293b;
            --text: #f8fafc;
            --muted: #94a3b8;
            --accent: #ee4d2d;
            --accent-hover: #d73d1e;
            --badge: #facc15;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
        body {{ background: var(--bg); color: var(--text); padding: 20px 16px 48px; }}
        .container {{ max-width: 680px; margin: 0 auto; }}
        header {{ text-align: center; margin-bottom: 20px; }}
        header h1 {{ font-size: 1.45rem; margin-bottom: 6px; }}
        header p {{ color: var(--muted); font-size: 0.9rem; }}
        .search-box {{ margin-bottom: 20px; }}
        .search-box input {{
            width: 100%; padding: 13px 16px; border-radius: 12px; border: 1px solid #334155;
            background: var(--card); color: var(--text); font-size: 0.95rem; outline: none;
        }}
        .search-box input:focus {{ border-color: var(--accent); }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 14px; }}
        .card {{
            background: var(--card); border-radius: 14px; overflow: hidden;
            border: 1px solid #334155; display: flex; flex-direction: column;
        }}
        .thumb {{ position: relative; width: 100%; aspect-ratio: 1 / 1; background: #0b1120; }}
        .thumb img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .no-img {{ width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; color: var(--muted); }}
        .badge {{
            position: absolute; top: 10px; left: 10px; background: var(--badge); color: #0f172a;
            font-weight: 800; font-size: 0.85rem; padding: 4px 10px; border-radius: 8px;
        }}
        .info {{ padding: 14px; display: flex; flex-direction: column; flex: 1; }}
        .info h2 {{ font-size: 0.98rem; line-height: 1.4; margin-bottom: 8px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
        .price {{ color: #38bdf8; font-weight: 700; font-size: 0.9rem; margin-bottom: 12px; }}
        .btn {{
            margin-top: auto; display: block; text-align: center; background: var(--accent);
            color: #fff; text-decoration: none; font-weight: 700; padding: 11px 14px;
            border-radius: 10px; transition: background 0.2s;
        }}
        .btn:hover {{ background: var(--accent-hover); }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Katalog Produk Pilihan</h1>
            <p>Ketik nomor (#) atau nama barang dari video untuk langsung ke Shopee</p>
        </header>
        <div class="search-box">
            <input type="text" id="searchInput" placeholder="Cari nomor (misal: 015) atau nama produk..." onkeyup="filterCards()">
        </div>
        <main class="grid" id="productGrid">
            {"".join(cards_html)}
        </main>
    </div>
    <script>
        function filterCards() {{
            const q = document.getElementById('searchInput').value.toLowerCase().trim();
            const cards = document.querySelectorAll('.card');
            cards.forEach(c => {{
                const text = c.getAttribute('data-search') || '';
                c.style.display = text.includes(q) ? 'flex' : 'none';
            }});
        }}
        window.addEventListener('DOMContentLoaded', () => {{
            const params = new URLSearchParams(window.location.search);
            const qParam = params.get('q') || window.location.hash.replace('#', '');
            if (qParam) {{
                const input = document.getElementById('searchInput');
                input.value = qParam;
                filterCards();
            }}
        }});
    </script>
</body>
</html>
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print(f"Halaman katalog web '{output_path}' berhasil diperbarui ({len(items)} produk aktif).")

def generate_ai_script(nama_produk, keunggulan, harga_promo, no_katalog):
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    fallback = build_fallback_hook_and_script(nama_produk, keunggulan, no_katalog)
    if not api_key:
        return fallback

    prompt = f"""
Kamu adalah kreator TikTok & YouTube Shorts Indonesia yang jago bikin konten FOMO dan tinggi klik tanpa terlihat seperti iklan kaku.
Buat naskah dari data produk berikut:
- Nomor Katalog: #{no_katalog}
- Nama Produk: {nama_produk}
- Keunggulan/Fakta: {keunggulan or 'Kualitas bagus, praktis, dan banyak dicari pembeli'}

ATURAN WAJIB:
1. "hook_layar": maksimal 6 kata HURUF KAPITAL yang bikin orang berhenti scroll (contoh: "STOP BELI JAS HUJAN GAMPANG REMBES!").
2. "judul": wajib menyebut nama produk utama (contoh: "{_pakaya_niche_copy(locals().get('kode_produk') or locals().get('prod_id') or locals().get('id_produk') or locals().get('nomor') or '027', locals().get('nama_produk') or locals().get('title') or '', locals().get('link_affiliate') or locals().get('link_shopee') or locals().get('url') or '')[0]} [Nama Produk] #shorts"), maksimal 52 karakter.
3. "narasi": 3 kalimat pendek gaya ngobrol teman sendiri (maksimal 36 kata). Kalimat 1: hook menyentil masalah. Kalimat 2: bukti nyamannya produk ini. Kalimat 3: ajakan klik link katalog di bio profil dan pilih nomor {no_katalog}. DILARANG pakai kata "keunggulan", "fitur", "promo", atau "diskon".
4. "deskripsi": 2 kalimat cerita singkat pengalaman pakai produk ini (tanpa menyebut harga).
5. "threads_post": 2 paragraf singkat gaya bercerita untuk Threads (tanpa link di dalamnya).
6. "komentar_pancingan": 1 komentar santai yang SELALU UNIK tiap video (acak antara gaya tanya pengalaman pemakai, voting warna/ukuran, atau minta rating 1-10) menyebut nama produk, tanpa URL link, dan tutup dengan info kode #{no_katalog} di link bio.

Balas HANYA JSON valid:
{{
  "hook_layar": "...",
  "judul": "...",
  "narasi": "...",
  "deskripsi": "...",
  "threads_post": "...",
  "komentar_pancingan": "..."
}}
"""
    try:
        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.78,
                "response_format": {"type": "json_object"}
            },
            timeout=20
        )
        if resp.status_code == 200:
            content = resp.json()["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            return {
                "hook_layar": clean_text(parsed.get("hook_layar", fallback["hook_layar"])).upper()[:42],
                "judul": clean_text(parsed.get("judul", fallback["judul"]))[:55],
                "narasi": clean_text(parsed.get("narasi", fallback["narasi"])),
                "deskripsi": clean_text(parsed.get("deskripsi", fallback["deskripsi"])),
                "threads_post": parsed.get("threads_post", fallback["threads_post"]).strip(),
                "komentar_pancingan": parsed.get("komentar_pancingan", fallback["komentar_pancingan"]).strip()
            }
    except Exception as e:
        print(f"[INFO] Fallback script aktif karena Groq error: {e}")
    return fallback

async def generate_tts_audio(text, out_path="narasi.mp3"):
    communicate = edge_tts.Communicate(text, voice="id-ID-GadisNeural", rate="+7%")
    await communicate.save(out_path)

def download_product_images(image_urls, prefix="prod_img"):
    local_paths = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    }
    for idx, url in enumerate(image_urls):
        if not url or not url.startswith("http"):
            continue
        out_path = f"{prefix}_{idx}.jpg"
        try:
            r = requests.get(url, headers=headers, timeout=15)
            if r.status_code == 200 and len(r.content) > 1500:
                with open(out_path, "wb") as f:
                    f.write(r.content)
                img = PIL.Image.open(out_path).convert("RGB")
                img.save(out_path, "JPEG", quality=92)
                local_paths.append(out_path)
        except Exception as e:
            print(f"[INFO] Gagal unduh gambar #{idx+1}: {e}")
    return local_paths

def create_slide_background(img_path, out_path):
    W, H = 1080, 1920
    canvas = PIL.Image.new("RGBA", (W, H), (15, 23, 42, 255))
    if img_path and os.path.exists(img_path):
        try:
            src = PIL.Image.open(img_path).convert("RGBA")
            sw, sh = src.size
            scale = max(W / sw, H / sh)
            nw, nh = int(sw * scale), int(sh * scale)
            resized = src.resize((nw, nh), PIL.Image.Resampling.LANCZOS)
            left = (nw - W) // 2
            top = (nh - H) // 2
            cropped = resized.crop((left, top, left + W, top + H))
            shade = PIL.Image.new("RGBA", (W, H), (0, 0, 0, 35))
            canvas = PIL.Image.alpha_composite(cropped, shade)
        except Exception:
            pass
    canvas.convert("RGB").save(out_path, "JPEG", quality=92)
    return out_path

def create_product_card_png(img_path, out_path):
    return None

def create_static_hud_overlay(hook_text, no_katalog, slide_idx, total_slides, out_path):
    W, H = 1080, 1920
    hud = PIL.Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(hud)
    if total_slides > 1:
        dot_radius = 7
        gap = 24
        total_dots_w = (total_slides * dot_radius * 2) + ((total_slides - 1) * (gap - dot_radius * 2))
        start_dot_x = SAFE_CENTER_X - (total_dots_w // 2)
        dot_y = 1375
        for i in range(total_slides):
            cx = start_dot_x + i * gap + dot_radius
            fill_dot = (255, 255, 255, 240) if i == slide_idx else (255, 255, 255, 100)
            draw.ellipse([cx - dot_radius, dot_y - dot_radius, cx + dot_radius, dot_y + dot_radius], fill=fill_dot)

    draw_auto_fit_pill_button(
        draw,
        f"Link Katalog di Bio  -  Pilih #{no_katalog}",
        SAFE_CENTER_X,
        1555,
        start_font_size=31,
        max_box_width=760,
        pad_x=36,
        pad_y=16,
        fill=(15, 23, 42, 205)
    )
    hud.save(out_path, "PNG")
    return out_path

def create_subtitle_overlay(text_chunk, out_path):
    W, H = 1080, 1920
    overlay = PIL.Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    wrapped = textwrap.fill(text_chunk, width=28)
    lines = wrapped.split("\n")[:2]
    wrapped_2lines = "\n".join(lines)

    sub_font = load_bold_font(38)
    line_heights = []
    max_w = 0
    for ln in lines:
        bbox = draw.textbbox((0, 0), ln, font=sub_font, stroke_width=2)
        max_w = max(max_w, bbox[2] - bbox[0])
        line_heights.append(bbox[3] - bbox[1])

    box_w = min(840, max_w + 60)
    box_h = sum(line_heights) + (len(lines) - 1) * 10 + 36
    center_y = 1455
    x1 = SAFE_CENTER_X - (box_w // 2)
    y1 = center_y - (box_h // 2)
    x2 = x1 + box_w
    y2 = y1 + box_h

    draw.rounded_rectangle(
        [x1, y1, x2, y2],
        radius=20,
        fill=(10, 15, 28, 230),
        outline=(255, 255, 255, 175),
        width=2
    )
    draw_centered_multiline(
        draw,
        wrapped_2lines,
        SAFE_CENTER_X,
        y1 + 18,
        sub_font,
        (255, 255, 255, 255),
        line_spacing=10,
        stroke_width=2,
        stroke_fill=(0, 0, 0, 255)
    )
    overlay.save(out_path, "PNG")
    return out_path

def build_vertical_video(image_paths, audio_path, script_data, no_katalog, out_video="output.mp4"):
    audio_clip = AudioFileClip(audio_path)
    total_dur = max(audio_clip.duration + 0.4, 5.0)

    slides_source = image_paths if image_paths else [None]
    num_slides = len(slides_source)
    slide_dur = total_dur / num_slides

    slide_clips = []
    temp_files = []
    for idx, img_p in enumerate(slides_source):
        bg_jpg = create_slide_background(img_p, f"slide_bg_{idx}.jpg")
        hud_png = create_static_hud_overlay(
            script_data["hook_layar"],
            no_katalog,
            idx,
            num_slides,
            f"slide_hud_{idx}.png"
        )
        temp_files.extend([bg_jpg, hud_png])

        bg_clip = ImageClip(bg_jpg).resize(lambda t, d=slide_dur: 1.0 + 0.06 * (t / max(d, 0.1))).set_position('center').set_duration(slide_dur)
        hud_clip = ImageClip(hud_png).set_duration(slide_dur)

        layers = [bg_clip]
        card_png = create_product_card_png(img_p, f"slide_card_{idx}.png")
        if card_png:
            temp_files.append(card_png)
            card_clip = (
                ImageClip(card_png)
                .resize(lambda t, d=slide_dur: 1.0 + 0.05 * (t / max(d, 0.1)))
                .set_position(lambda t: ("center", 390))
                .set_duration(slide_dur)
            )
            layers.append(card_clip)

        layers.append(hud_clip)
        composed_slide = CompositeVideoClip(layers, size=(1080, 1920)).set_duration(slide_dur)
        slide_clips.append(composed_slide)

    bg_video = concatenate_videoclips(slide_clips, method="compose")

    chunks = split_narration_chunks(script_data["narasi"], max_chars_per_chunk=46)
    total_chars = sum(max(len(c), 1) for c in chunks)
    gap = 0.06
    usable_dur = max(total_dur - (gap * len(chunks)), 1.0)

    sub_clips = []
    curr_t = 0.0
    for idx, ch in enumerate(chunks):
        ch_dur = (max(len(ch), 1) / total_chars) * usable_dur
        if ch_dur < 0.45:
            ch_dur = 0.45
        if curr_t + ch_dur > total_dur:
            ch_dur = max(total_dur - curr_t, 0.2)
        if ch_dur <= 0.15:
            break

        sub_png = create_subtitle_overlay(ch, f"sub_overlay_{idx}.png")
        temp_files.append(sub_png)
        s_clip = ImageClip(sub_png).set_start(curr_t).set_duration(ch_dur)
        sub_clips.append(s_clip)
        curr_t += ch_dur + gap

    final_video = CompositeVideoClip([bg_video] + sub_clips).set_audio(audio_clip)
    final_video.write_videofile(
        out_video,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        preset="ultrafast",
        threads=2,
        logger=None
    )
    audio_clip.close()
    final_video.close()

    for tf in temp_files:
        try:
            if os.path.exists(tf):
                os.remove(tf)
        except Exception:
            pass
    return out_video

def get_youtube_client():
    token_raw = os.environ.get("YOUTUBE_TOKEN_JSON", "").strip()
    if not token_raw:
        return None
    token_info = json.loads(token_raw)
    creds = UserCredentials.from_authorized_user_info(token_info)
    return build("youtube", "v3", credentials=creds)

def auto_reply_youtube_comments(youtube=None, max_videos=5):
    if youtube is None:
        youtube = get_youtube_client()
    if youtube is None:
        return

    keywords = ["link", "beli", "dimana", "di mana", "harga", "spil", "spill", "mau", "toko", "shopee", "berapa", "brp", "kode", "nomor"]
    try:
        ch_res = youtube.channels().list(part="contentDetails", mine=True).execute()
        items = ch_res.get("items", [])
        if not items:
            return
        uploads_playlist = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        pl_res = youtube.playlistItems().list(part="snippet", playlistId=uploads_playlist, maxResults=max_videos).execute()

        replied_count = 0
        for vid_item in pl_res.get("items", []):
            vid_id = vid_item["snippet"]["resourceId"]["videoId"]
            vid_desc = vid_item["snippet"].get("description", "")
            num_match = re.search(r'Nomor Produk:\s*#(\d+)', vid_desc)
            kode_str = f"Nomor #{num_match.group(1)}" if num_match else "nomor produknya"

            threads = youtube.commentThreads().list(
                part="snippet,replies",
                videoId=vid_id,
                maxResults=15
            ).execute()

            for th in threads.get("items", []):
                top_snip = th["snippet"]["topLevelComment"]["snippet"]
                comment_id = th["snippet"]["topLevelComment"]["id"]
                total_replies = th["snippet"].get("totalReplyCount", 0)
                text_lower = top_snip.get("textDisplay", "").lower()

                if total_replies == 0 and any(kw in text_lower for kw in keywords):
                    reply_options = [
                        f"Halo kak! Langsung klik Link Katalog di Bio Profil Channel ini ya, lalu pilih {kode_str} 🙏✨",
                        f"Udah aku taruh di Link Bio Profil Channel kak, tinggal cari aja {kode_str} ya 👇",
                        f"Bisa langsung cek Link Katalog di Bio Profil Channel ini kak, cari {kode_str} biar langsung ke Shopee!"
                    ]
                    youtube.comments().insert(
                        part="snippet",
                        body={
                            "snippet": {
                                "parentId": comment_id,
                                "textOriginal": _pakaya_niche_copy(locals().get('kode_produk') or locals().get('prod_id') or locals().get('id_produk') or locals().get('nomor') or '027', locals().get('nama_produk') or locals().get('title') or '', locals().get('link_affiliate') or locals().get('link_shopee') or locals().get('url') or '')[2]
                            }
                        }
                    ).execute()
                    replied_count += 1
                    time.sleep(random.uniform(2.0, 4.0))
                    if replied_count >= 10:
                        break
            if replied_count >= 10:
                break

        if replied_count > 0:
            print(f"[YOUTUBE AUTO-REPLY] Berhasil membalas {replied_count} komentar pembeli secara aman.")
    except Exception as e:
        print(f"[INFO] Auto-reply komentar YouTube dilewati: {e}")

def upload_to_youtube(video_path, script_data, no_katalog, catalog_url):
    youtube = get_youtube_client()
    if youtube is None:
        print("[SKIP YOUTUBE] YOUTUBE_TOKEN_JSON kosong.")
        return ""

    bio_hint = f"Link Katalog (#{no_katalog}): {catalog_url}" if catalog_url else f"Cek link katalog di Bio Profil Channel (cari nomor #{no_katalog})"
    desc_text = (
        f"{script_data['deskripsi']}\n\n"
        f"Nomor Produk: #{no_katalog}\n"
        f"{bio_hint}\n\n"
        f"#shorts #racunshopee #rekomendasiproduk"
    )

    body = {
        "snippet": {
            "title": script_data["judul"],
            "description": _pakaya_niche_copy(locals().get('kode_produk') or locals().get('prod_id') or locals().get('id_produk') or locals().get('nomor') or '027', locals().get('nama_produk') or locals().get('title') or '', locals().get('link_affiliate') or locals().get('link_shopee') or locals().get('url') or '')[1],
            "tags": ["shorts", "racunshopee", "shopeehaul", f"produk{no_katalog}"],
            "categoryId": "22"
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = req.execute()
    video_id = response.get("id", "")
    yt_url = f"https://youtube.com/shorts/{video_id}" if video_id else ""
    print(f"[YOUTUBE] Berhasil upload: {yt_url}")

    if video_id:
        try:
            time.sleep(random.uniform(12.0, 20.0))
            bait_text = script_data.get("komentar_pancingan") or f"Yang udah pernah pakai barang nomor #{no_katalog} ini, spill dong awet gak? 👀"
            comment_body = {
                "snippet": {
                    "videoId": video_id,
                    "topLevelComment": {
                        "snippet": {
                            "textOriginal": _pakaya_niche_copy(locals().get('kode_produk') or locals().get('prod_id') or locals().get('id_produk') or locals().get('nomor') or '027', locals().get('nama_produk') or locals().get('title') or '', locals().get('link_affiliate') or locals().get('link_shopee') or locals().get('url') or '')[2]
                        }
                    }
                }
            }
            youtube.commentThreads().insert(part="snippet", body=comment_body).execute()
            print("[YOUTUBE] Komentar pancingan dinamis berhasil diposting.")
        except Exception as ce:
            print(f"[INFO] Komentar pertama YouTube dilewati: {ce}")

    auto_reply_youtube_comments(youtube, max_videos=5)
    return yt_url

def upload_to_telegram(video_path, script_data, no_katalog, affiliate_link):
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not bot_token or not chat_id:
        print("[SKIP TELEGRAM] Secret belum diisi.")
        return

    caption = f"#{no_katalog} | {script_data['deskripsi']}\n\nKlik tombol di bawah untuk langsung cek di Shopee 👇"
    reply_markup = json.dumps({
        "inline_keyboard": [[{"text": "🛒 Beli di Shopee", "url": affiliate_link}]]
    })
    try:
        with open(video_path, "rb") as vf:
            r = requests.post(
                f"https://api.telegram.org/bot{bot_token}/sendVideo",
                data={"chat_id": chat_id, "caption": caption, "reply_markup": reply_markup},
                files={"video": vf},
                timeout=45
            )
        print(f"[TELEGRAM] Status: {r.status_code}")
    except Exception as e:
        print(f"[TELEGRAM ERR] {e}")

def upload_to_discord(video_path, script_data, no_katalog, affiliate_link):
    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if not webhook:
        print("[SKIP DISCORD] Secret belum diisi.")
        return
    try:
        content = f"**#{no_katalog}** — {script_data['deskripsi']}\n🛒 Beli di Shopee: {affiliate_link}"
        with open(video_path, "rb") as vf:
            r = requests.post(webhook, data={"content": content}, files={"file": ("video.mp4", vf, "video/mp4")}, timeout=45)
        print(f"[DISCORD] Status: {r.status_code}")
    except Exception as e:
        print(f"[DISCORD ERR] {e}")

def upload_to_facebook_reels(video_path, script_data, no_katalog, affiliate_link):
    page_id = os.environ.get("FB_PAGE_ID", "").strip()
    token = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
    if not page_id or not token:
        print("[SKIP FACEBOOK] Secret belum diisi.")
        return
    try:
        desc = f"{script_data['deskripsi']}\n\nCek produk #{no_katalog} di komentar pertama 👇"
        with open(video_path, "rb") as vf:
            r = requests.post(
                f"https://graph-video.facebook.com/v19.0/{page_id}/videos",
                data={"access_token": token, "description": _pakaya_niche_copy(locals().get('kode_produk') or locals().get('prod_id') or locals().get('id_produk') or locals().get('nomor') or '027', locals().get('nama_produk') or locals().get('title') or '', locals().get('link_affiliate') or locals().get('link_shopee') or locals().get('url') or '')[1]},
                files={"source": vf},
                timeout=60
            )
        res = r.json()
        vid_id = res.get("id")
        print(f"[FACEBOOK] Status: {r.status_code} | ID: {vid_id}")
        if vid_id and affiliate_link:
            time.sleep(random.uniform(5.0, 10.0))
            fb_openers = [
                f"Yang cari produk #{no_katalog} seperti di video, langsung klik link Shopee-nya di sini 👇",
                f"Link resmi produk #{no_katalog} ada di sini ya kak, mumpung stok promo masih ready 👇",
                f"Detail & checkout produk #{no_katalog} bisa langsung klik tautan ini 👇"
            ]
            requests.post(
                f"https://graph.facebook.com/v19.0/{vid_id}/comments",
                data={"access_token": token, "message": f"{random.choice(fb_openers)}\n{affiliate_link}"},
                timeout=20
            )
    except Exception as e:
        print(f"[FACEBOOK ERR] {e}")

def upload_to_threads(image_url, script_data, no_katalog, affiliate_link):
    user_id = os.environ.get("THREADS_USER_ID", "").strip()
    token = os.environ.get("THREADS_ACCESS_TOKEN", "").strip()
    if not user_id or not token:
        print("[SKIP THREADS] Secret belum diisi.")
        return
    try:
        text_post = f"{script_data['threads_post']}\n\nProduk #{no_katalog}: {affiliate_link}"
        payload = {"access_token": token, "text": text_post}
        if image_url:
            payload["media_type"] = "IMAGE"
            payload["image_url"] = image_url
        else:
            payload["media_type"] = "TEXT"

        c_res = requests.post(f"https://graph.threads.net/v1.0/{user_id}/threads", data=payload, timeout=30).json()
        creation_id = c_res.get("id")
        if creation_id:
            time.sleep(3)
            p_res = requests.post(
                f"https://graph.threads.net/v1.0/{user_id}/threads_publish",
                data={"access_token": token, "creation_id": creation_id},
                timeout=30
            )
            print(f"[THREADS] Status: {p_res.status_code}")
    except Exception as e:
        print(f"[THREADS ERR] {e}")

def upload_to_instagram_reels(video_path, script_data, no_katalog, catalog_url):
    ig_id = os.environ.get("IG_USER_ID", "").strip()
    token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not ig_id or not token:
        print("[SKIP INSTAGRAM] Secret belum diisi.")
        return
    try:
        with open(video_path, "rb") as vf:
            up = requests.post("https://tmpfiles.org/api/v1/upload", files={"file": vf}, timeout=45).json()
        raw_tmp = up.get("data", {}).get("url", "")
        if not raw_tmp:
            return
        direct_vid_url = raw_tmp.replace("tmpfiles.org/", "tmpfiles.org/dl/")
        caption = f"{script_data['deskripsi']}\n\nCari nomor #{no_katalog} lewat link katalog di Bio! {catalog_url}"
        c_res = requests.post(
            f"https://graph.facebook.com/v19.0/{ig_id}/media",
            data={"access_token": token, "media_type": "REELS", "video_url": direct_vid_url, "caption": caption},
            timeout=30
        ).json()
        creation_id = c_res.get("id")
        if creation_id:
            for _ in range(12):
                time.sleep(5)
                st = requests.get(
                    f"https://graph.facebook.com/v19.0/{creation_id}",
                    params={"access_token": token, "fields": "status_code"},
                    timeout=15
                ).json().get("status_code")
                if st == "FINISHED":
                    requests.post(
                        f"https://graph.facebook.com/v19.0/{ig_id}/media_publish",
                        data={"access_token": token, "creation_id": creation_id},
                        timeout=30
                    )
                    print("[INSTAGRAM] Reels berhasil dipublikasikan.")
                    break
    except Exception as e:
        print(f"[INSTAGRAM ERR] {e}")

def run_bot():
    sheet_url = os.environ.get("GOOGLE_SHEET_URL", "").strip()
    creds_raw = os.environ.get("GSHEET_CREDENTIALS_JSON", "").strip()
    catalog_url = os.environ.get("CATALOG_PUBLIC_URL", "").strip()

    if not sheet_url or not creds_raw:
        raise ValueError("GOOGLE_SHEET_URL atau GSHEET_CREDENTIALS_JSON belum diset!")

    creds_dict = json.loads(creds_raw)
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    gc = gspread.authorize(ServiceAccountCredentials.from_service_account_info(creds_dict, scopes=scopes))
    sheet = gc.open_by_url(sheet_url).sheet1
    all_rows = sheet.get_all_values()

    if len(all_rows) < 2:
        print("Google Sheets masih kosong.")
        auto_reply_youtube_comments(max_videos=5)
        return

    col_map = get_column_map(all_rows[0])
    target_row_idx = None
    target_data = {}

    for idx, row in enumerate(all_rows[1:], start=2):
        def get_c(key):
            c_i = col_map[key]
            return row[c_i].strip() if c_i < len(row) else ""

        if get_c("status").lower() == "ready":
            aff = pick_best_affiliate_link(get_c("link_affiliate"))
            if not aff:
                print(f"[SKIP BARIS {idx}] Status Ready tapi link_affiliate belum diisi link pendek Shopee.")
                continue
            target_row_idx = idx
            target_data = {
                "id": get_c("id"),
                "nama": clean_truncated_product_title(get_c("nama_produk")),
                "keunggulan": clean_text(get_c("keunggulan")),
                "harga": get_c("harga_promo"),
                "link_toko": pick_first_valid_url(get_c("link_toko")),
                "affiliate": aff,
                "image_urls": pick_all_valid_urls(get_c("image_url"), max_items=6)
            }
            break

    if not target_row_idx:
        print("Tidak ada baris berstatus 'Ready' yang siap diproses saat ini.")
        all_rows = sort_and_tidy_sheet_rows(sheet, all_rows, col_map)
        generate_github_pages_catalog(all_rows, col_map, "index.html")
        auto_reply_youtube_comments(max_videos=5)
        return

    while len(all_rows[target_row_idx - 1]) <= max(col_map.values()):
        all_rows[target_row_idx - 1].append("")

    if target_data["id"]:
        no_katalog = extract_catalog_number(target_data["id"], 1)
    else:
        no_katalog = get_next_sequential_catalog_number(all_rows, col_map)
        auto_id = f"prod_{no_katalog}"
        target_data["id"] = auto_id
        sheet.update_cell(target_row_idx, col_map["id"] + 1, auto_id)
        all_rows[target_row_idx - 1][col_map["id"]] = auto_id

    need_title = not target_data["nama"]
    need_image = len(target_data["image_urls"]) == 0
    need_price = not target_data["harga"]

    if need_title or need_image or need_price:
        print("Melengkapi metadata otomatis dari link Shopee...")
        fetched_meta = auto_fetch_shopee_metadata([target_data["affiliate"], target_data["link_toko"]])

        if need_title:
            resolved_title = fetched_meta["title"] or f"Produk Pilihan Shopee #{no_katalog}"
            target_data["nama"] = resolved_title
            sheet.update_cell(target_row_idx, col_map["nama_produk"] + 1, resolved_title)
            all_rows[target_row_idx - 1][col_map["nama_produk"]] = resolved_title
            print(f"Auto-title terisi: {resolved_title}")

        if need_price and fetched_meta["price"]:
            target_data["harga"] = fetched_meta["price"]
            sheet.update_cell(target_row_idx, col_map["harga_promo"] + 1, fetched_meta["price"])
            all_rows[target_row_idx - 1][col_map["harga_promo"]] = fetched_meta["price"]

        if need_image and fetched_meta["image"]:
            target_data["image_urls"] = [fetched_meta["image"]]
            sheet.update_cell(target_row_idx, col_map["image_url"] + 1, fetched_meta["image"])
            all_rows[target_row_idx - 1][col_map["image_url"]] = fetched_meta["image"]
            print(f"Auto-image terisi: {fetched_meta['image']}")

    print(f"Memproses Baris {target_row_idx} | Produk #{no_katalog}: {target_data['nama']}")
    image_urls = target_data["image_urls"]
    local_images = download_product_images(image_urls)
    print(f"Total gambar siap dirangkai menjadi video: {len(local_images)} slide")

    script_data = generate_ai_script(
        target_data["nama"],
        target_data["keunggulan"],
        target_data["harga"],
        no_katalog
    )

    asyncio.run(generate_tts_audio(script_data["narasi"], "narasi.mp3"))
    video_file = build_vertical_video(local_images, "narasi.mp3", script_data, no_katalog, "output.mp4")

    yt_link = upload_to_youtube(video_file, script_data, no_katalog, catalog_url)
    upload_to_telegram(video_file, script_data, no_katalog, target_data["affiliate"])
    upload_to_facebook_reels(video_file, script_data, no_katalog, target_data["affiliate"])
    upload_to_threads(image_urls[0] if image_urls else "", script_data, no_katalog, target_data["affiliate"])
    upload_to_instagram_reels(video_file, script_data, no_katalog, catalog_url)
    upload_to_discord(video_file, script_data, no_katalog, target_data["affiliate"])

    sheet.update_cell(target_row_idx, col_map["status"] + 1, "Uploaded")
    _pakaya_write_timestamp(sheet, target_row_idx)
    all_rows[target_row_idx - 1][col_map["status"]] = "Uploaded"
    print(f"Status baris {target_row_idx} berhasil diubah menjadi 'Uploaded'!")

    all_rows = sort_and_tidy_sheet_rows(sheet, all_rows, col_map)
    generate_github_pages_catalog(all_rows, col_map, "index.html")

    for lp in local_images + ["narasi.mp3", "output.mp4"]:
        try:
            if os.path.exists(lp):
                os.remove(lp)
        except Exception:
            pass

if __name__ == "__main__":
    run_bot()

# === PEMBERSIH OTOMATIS KATALOG ANTI-DOBEL (PAKAYA) ===
try:
    import os as _os, json as _json, html as _html
    import gspread as _gspread
    from oauth2client.service_account import ServiceAccountCredentials as _SAC

    _creds_raw = _os.environ.get("GSHEET_CREDENTIALS_JSON") or _os.environ.get("GOOGLE_CREDENTIALS") or ""
    _sheet_url = _os.environ.get("GOOGLE_SHEET_URL") or _os.environ.get("SHEET_URL") or ""
    if _creds_raw and _sheet_url:
        _s1 = "https" + "://" + "spreadsheets." + "google." + "com/feeds"
        _s2 = "https" + "://" + "www.googleapis." + "com/auth/drive"
        _gc = _gspread.authorize(_SAC.from_json_keyfile_dict(_json.loads(_creds_raw), [_s1, _s2]))
        _recs = _gc.open_by_url(_sheet_url).sheet1.get_all_records()

        _seen, _items = set(), []
        for _r in _recs:
            if str(_r.get("status", "")).strip().lower() not in ("uploaded", "done", "terunggah"):
                continue
            _rid = str(_r.get("id", "")).strip().lstrip("#")
            if not _rid:
                continue
            _nid = _rid.zfill(3) if _rid.isdigit() else _rid
            if _nid in _seen:
                continue
            _seen.add(_nid)

            _nama = str(_r.get("nama_produk") or _r.get("nama") or f"Produk Pilihan #{_nid}").strip()
            _harga = str(_r.get("harga") or "Cek harga promo di Shopee").strip()
            _link = next((str(_v).strip() for _k, _v in _r.items() if ("link" in _k.lower() or "url" in _k.lower()) and str(_v).strip().startswith("http") and "img" not in _k.lower() and "image" not in _k.lower()), "https://shopee.co.id")
            _img = str(_r.get("image_url") or _r.get("gambar") or "").split(",")[0].strip()
            _items.append((int(_nid) if _nid.isdigit() else 0, _nid, _nama, _harga, _link, _img))

        _items.sort(key=lambda _x: _x[0], reverse=True)
        _lt = chr(60)
        _cards = []
        for _, _nid, _nama, _harga, _link, _img in _items:
            _im = f'{_lt}img src="{_html.escape(_img)}" alt="{_html.escape(_nama)}" loading="lazy">' if _img else ""
            _cards.append(
                f'{_lt}div class="card" data-search="{_html.escape((_nid + " " + _nama).lower())}">'
                f'{_lt}div class="badge">#{_html.escape(_nid)}{_lt}/div>{_im}'
                f'{_lt}div class="info">{_lt}h3>{_html.escape(_nama)}{_lt}/h3>'
                f'{_lt}div class="price">{_html.escape(_harga)}{_lt}/div>'
                f'{_lt}a class="btn" href="{_html.escape(_link)}" target="_blank" rel="noopener">Beli di Shopee &rarr;{_lt}/a>{_lt}/div>{_lt}/div>'
            )

        _top = _items[0][1] if _items else "027"
        _page = (
            f'{_lt}!DOCTYPE html>{_lt}html lang="id">{_lt}head>{_lt}meta charset="UTF-8">'
            f'{_lt}meta name="viewport" content="width=device-width,initial-scale=1">'
            f'{_lt}title>Katalog Produk Pilihan{_lt}/title>{_lt}style>'
            '*{box-sizing:border-box;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}'
            'body{margin:0;background:#0f172a;color:#f8fafc}'
            'header{padding:22px 16px 12px;text-align:center;position:sticky;top:0;background:#0f172a;z-index:10}'
            'header h1{margin:0 0 6px;font-size:22px}header p{margin:0 0 14px;font-size:13px;color:#94a3b8}'
            '#search{width:100%;max-width:680px;padding:13px 16px;border:1px solid #334155;background:#1e293b;color:#fff;border-radius:12px;font-size:15px;outline:none}'
            '.container{max-width:960px;margin:12px auto 40px;padding:0 14px;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}'
            '.card{background:#1e293b;border:1px solid #334155;border-radius:16px;overflow:hidden;position:relative;display:flex;flex-direction:column}'
            '.badge{position:absolute;top:12px;left:12px;background:#facc15;color:#0f172a;font-weight:800;padding:5px 12px;border-radius:999px;font-size:13px}'
            '.card img{width:100%;height:270px;object-fit:cover;background:#fff}'
            '.info{padding:16px;display:flex;flex-direction:column;flex:1}'
            '.info h3{margin:0 0 8px;font-size:15px;line-height:1.4;flex:1}'
            '.price{font-weight:600;color:#38bdf8;margin-bottom:12px;font-size:14px}'
            '.btn{display:block;text-align:center;background:#ea580c;color:#fff;text-decoration:none;padding:12px;border-radius:10px;font-weight:700;font-size:15px}'
            '.btn:hover{background:#c2410c}'
            f'{_lt}/style>{_lt}/head>{_lt}body>{_lt}header>{_lt}h1>Katalog Produk Pilihan{_lt}/h1>'
            f'{_lt}p>Ketik nomor (#) atau nama barang dari video untuk langsung ke Shopee{_lt}/p>'
            f'{_lt}input id="search" placeholder="Cari nomor (misal: {_top}) atau nama produk..." oninput="filterCards(this.value)">'
            f'{_lt}/header>{_lt}div class="container">{"".join(_cards)}{_lt}/div>'
            f'{_lt}script>function filterCards(q){{q=q.toLowerCase().replace("#","").trim();document.querySelectorAll(".card").forEach(c=>c.style.display=c.dataset.search.includes(q)?"flex":"none")}}{_lt}/script>'
            f'{_lt}/body>{_lt}/html>'
        )
        with open("index.html", "w", encoding="utf-8") as _f:
            _f.write(_page)
        print(f"Katalog index.html berhasil dibersihkan menjadi {len(_items)} kartu unik!")
except Exception as _e:
    print("Info pembersih katalog:", _e)

def _pakaya_rebuild_index(records):
    import html as _html
    seen, items = set(), []
    for r in records:
        rl = {str(k).strip().lower(): str(v).strip() for k, v in r.items()}
        st = rl.get("status", "")
        if st.lower() not in ("uploaded", "done", "terunggah"):
            continue
        rid = (rl.get("id") or rl.get("kode") or rl.get("no") or "").lstrip("#").strip()
        if not rid:
            continue
        nid = rid.zfill(3) if rid.isdigit() else rid
        if nid in seen:
            continue
        seen.add(nid)

        nama = rl.get("nama_produk") or rl.get("nama") or rl.get("produk") or rl.get("judul") or f"Produk Pilihan #{nid}"
        harga = rl.get("harga") or "Cek harga promo di Shopee"
        link = next((v for k, v in rl.items() if ("link" in k or "url" in k) and v.startswith("http") and "img" not in k and "image" not in k), "https://shopee.co.id")
        img = (rl.get("image_url") or rl.get("gambar") or rl.get("foto") or "").split(",")[0].strip()
        items.append((int(nid) if nid.isdigit() else 0, nid, nama, harga, link, img))

    items.sort(key=lambda x: x[0], reverse=True)
    lt = chr(60)
    cards = []
    for _, nid, nama, harga, link, img in items:
        im = f'{lt}img src="{_html.escape(img)}" alt="{_html.escape(nama)}" loading="lazy">' if img else ""
        cards.append(
            f'{lt}div class="card" data-search="{_html.escape((nid + " " + nama).lower())}">'
            f'{lt}div class="badge">#{_html.escape(nid)}{lt}/div>{im}'
            f'{lt}div class="info">{lt}h3>{_html.escape(nama)}{lt}/h3>'
            f'{lt}div class="price">{_html.escape(harga)}{lt}/div>'
            f'{lt}a class="btn" href="{_html.escape(link)}" target="_blank" rel="noopener">Beli di Shopee &rarr;{lt}/a>{lt}/div>{lt}/div>'
        )

    top = items[0][1] if items else "027"
    page = (
        f'{lt}!DOCTYPE html>{lt}html lang="id">{lt}head>{lt}meta charset="UTF-8">'
        f'{lt}meta name="viewport" content="width=device-width,initial-scale=1">'
        f'{lt}title>Katalog Produk Pilihan{lt}/title>{lt}style>'
        '*{box-sizing:border-box;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}'
        'body{margin:0;background:#0f172a;color:#f8fafc}'
        'header{padding:22px 16px 12px;text-align:center;position:sticky;top:0;background:#0f172a;z-index:10}'
        'header h1{margin:0 0 6px;font-size:22px}header p{margin:0 0 14px;font-size:13px;color:#94a3b8}'
        '#search{width:100%;max-width:680px;padding:13px 16px;border:1px solid #334155;background:#1e293b;color:#fff;border-radius:12px;font-size:15px;outline:none}'
        '.container{max-width:960px;margin:12px auto 40px;padding:0 14px;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}'
        '.card{background:#1e293b;border:1px solid #334155;border-radius:16px;overflow:hidden;position:relative;display:flex;flex-direction:column}'
        '.badge{position:absolute;top:12px;left:12px;background:#facc15;color:#0f172a;font-weight:800;padding:5px 12px;border-radius:999px;font-size:13px}'
        '.card img{width:100%;height:270px;object-fit:cover;background:#fff}'
        '.info{padding:16px;display:flex;flex-direction:column;flex:1}'
        '.info h3{margin:0 0 8px;font-size:15px;line-height:1.4;flex:1}'
        '.price{font-weight:600;color:#38bdf8;margin-bottom:12px;font-size:14px}'
        '.btn{display:block;text-align:center;background:#ea580c;color:#fff;text-decoration:none;padding:12px;border-radius:10px;font-weight:700;font-size:15px}'
        '.btn:hover{background:#c2410c}'
        f'{lt}/style>{lt}/head>{lt}body>{lt}header>{lt}h1>Katalog Produk Pilihan{lt}/h1>'
        f'{lt}p>Ketik nomor (#) atau nama barang dari video untuk langsung ke Shopee{lt}/p>'
        f'{lt}input id="search" placeholder="Cari nomor (misal: {top}) atau nama produk..." oninput="filterCards(this.value)">'
        f'{lt}/header>{lt}div class="container">{"".join(cards)}{lt}/div>'
        f'{lt}script>function filterCards(q){{q=q.toLowerCase().replace("#","").trim();document.querySelectorAll(".card").forEach(c=>c.style.display=c.dataset.search.includes(q)?"flex":"none")}}{lt}/script>'
        f'{lt}/body>{lt}/html>'
    )
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(page)
    print(f"SUKSES: index.html dibangun ulang dengan {len(items)} produk unik!")

try:
    _pakaya_rebuild_index(sheet.get_all_records())
except Exception as _err:
    print('Rebuild skip:', _err)

def _pakaya_polish_index_file():
    import re
    with open("index.html", "r", encoding="utf-8") as f:
        h = f.read()
    h = re.sub(r"#prod_(\d+)", r"#\1", h, flags=re.IGNORECASE)
    h = re.sub(r'(https://[^\s"]+\.(?:webp|jpg|jpeg|png))(?=https://)', r'\1 ', h, flags=re.IGNORECASE)
    h = re.sub(r'src="(https://[^\s"]+\.(?:webp|jpg|jpeg|png))\s+https://[^"]+"', r'src="\1"', h, flags=re.IGNORECASE)
    cards = re.findall(r'(<div class="card".*?</div>\s*</div>)', h, flags=re.DOTALL)
    if len(cards) > 1:
        first_id_m = re.search(r"#(\d+)", cards[0])
        last_id_m = re.search(r"#(\d+)", cards[-1])
        if first_id_m and last_id_m and int(first_id_m.group(1)) < int(last_id_m.group(1)):
            s = h.find(cards[0])
            e = h.rfind(cards[-1]) + len(cards[-1])
            h = h[:s] + "\n".join(reversed(cards)) + h[e:]
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(h)

try:
    _pakaya_polish_index_file()
except Exception:
    pass

def _pakaya_sort_cards_newest_first():
    import re
    with open("index.html", "r", encoding="utf-8") as f:
        h = f.read()
    h = re.sub(r"#prod_(\d+)", r"#\1", h, flags=re.IGNORECASE)
    h = re.sub(r'(https://[^\s"]+\.(?:webp|jpg|jpeg|png))(?=https://)', r'\1 ', h, flags=re.IGNORECASE)
    h = re.sub(r'src="(https://[^\s"]+\.(?:webp|jpg|jpeg|png))\s+https://[^"]+"', r'src="\1"', h, flags=re.IGNORECASE)

    parts = h.split('<div class="card"')
    if len(parts) > 2:
        head = parts[0]
        raw_cards = ['<div class="card"' + p for p in parts[1:]]
        last_card = raw_cards[-1]
        tail_idx = last_card.find('</div>\n  </div>')
        if tail_idx == -1:
            tail_idx = last_card.find('</div>\n</div>')
        if tail_idx != -1:
            tail = last_card[tail_idx + 6:]
            raw_cards[-1] = last_card[:tail_idx + 6]
        else:
            tail = ""
        def card_num(c):
            m = re.search(r"#(\d+)", c)
            return int(m.group(1)) if m else 0
        raw_cards.sort(key=card_num, reverse=True)
        h = head + "".join(raw_cards) + tail

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(h)

try:
    _pakaya_sort_cards_newest_first()
except Exception:
    pass
