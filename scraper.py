import os
import json
import time
import random
import re
import base64
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse, parse_qs, unquote, quote
import urllib.request
import urllib.error
import gspread
from google.oauth2.service_account import Credentials

KEYWORDS_PER_RUN = 5

NICHES = {
    "Jas Hujan": {
        "keywords": [
            "jas hujan axio europe original",
            "jas hujan rosida r882 original",
            "jas hujan setelan pvc tebal anti rembes",
            "jas hujan elephant brand original",
            "jas hujan motor pria wanita bahan karet tebal",
            "jas hujan tiger head setelan original",
            "jas hujan respiro original anti air",
            "jas hujan eiger original motor",
            "jas hujan asv karet tebal anti sobek",
            "jas hujan akula setelan pvc premium",
            "jas hujan elmondo setelan dewasa tebal",
            "jas hujan ibex setelan motor karet",
            "jas hujan ponco lengan kelelawar tebal",
            "jas hujan transparan tebal pria wanita",
            "jas hujan sepatu dan badan full protection"
        ],
        "must_have": ["jas hujan", "mantel hujan", "raincoat", "axio", "rosida", "elephant", "tiger head", "respiro", "asv", "akula", "elmondo", "ibex"],
        "exclude": ["plastik sekali pakai", "eceran", "sarung sepatu saja", "cover sepatu saja", "payung"],
        "min_price": 65000,
        "max_price": 350000
    },
    "Baju Lebaran": {
        "keywords": [
            "gamis crinkle airflow premium",
            "one set wanita kekinian lebaran",
            "dress gamis syari mewah",
            "tunik setelan wanita premium",
            "baju koko pria dewasa lengan panjang",
            "gamis shimmer silk mewah lebaran",
            "abaya turkey bordir hitam premium",
            "koko kurta pakistan pria dewasa",
            "mukena travel mini parasut korea",
            "gamis brukat tile kondangan mewah",
            "dress muslimah rayon premium busui",
            "setelan rok plisket blus wanita",
            "baju sarimbit keluarga lebaran",
            "kaftan satin silk premium wanita",
            "gamis polos rempel lengan balon"
        ],
        "must_have": ["gamis", "set", "dress", "tunik", "koko", "airflow", "crinkle", "syari", "outfit", "abaya", "kurta", "mukena", "kaftan", "sarimbit"],
        "exclude": ["hijab saja", "kerudung", "bros", "inner", "manset", "kaos kaki"],
        "min_price": 110000,
        "max_price": 450000
    },
    "Skincare & Kecantikan": {
        "keywords": [
            "facetology triple care sunscreen",
            "skintific 5x ceramide barrier moisture gel",
            "wardah uv shield sunscreen gel spf 50",
            "garnier bright complete vitamin c serum",
            "originote hyalucera moisturizer gel",
            "azarine hydrasoothe sunscreen gel spf 45",
            "somethinc niacinamide moisture beet serum",
            "glad2glow blueberry ceramide moisturizer",
            "cosrx low ph good morning gel cleanser",
            "npure centella asiatica face toner",
            "avoskin miraculous refining toner",
            "whitelab brightening face serum niacinamide",
            "scarlett whitening brightly ever after serum",
            "emina sun battle spf 45 sunscreen",
            "bioaqua 7x ceramide skin barrier moisturizer"
        ],
        "must_have": ["sunscreen", "serum", "moisturizer", "toner", "cream", "spf", "glowing", "bpom", "niacinamide", "skincare", "ceramide", "gel", "cleanser"],
        "exclude": ["sachet", "share in jar", "tester", "kapas", "kuas"],
        "min_price": 35000,
        "max_price": 250000
    }
}

MIN_RATING = 4.9
MIN_SOLD = 100
MAX_STORES_PER_PRODUCT = 2

BLACKLIST_PATHS = [
    "/search", "/cat/", "/jual/", "/tag/", "/blog/", "/buyer/", "/list/",
    "accounts.shopee", "seller.shopee", "affiliate.shopee", "/mall/search",
    "/find_similar_products", "/flash_sale", "/daily_discover"
]

OUT_OF_STOCK_TERMS = [
    "stok habis", "stock habis", "stok: 0", "stok 0", "stok kosong",
    "habis terjual", "produk habis", "barang habis", "sudah habis",
    "out of stock", "sold out", "produk tidak ditemukan",
    "produk tidak tersedia", "tidak aktif", "tidak lagi tersedia",
    "halaman tidak ditemukan", "page not found", "belum tersedia",
    "toko sedang libur", "toko tutup"
]

TRUSTED_STORE_BADGES = [
    "shopee mall", "official shop", "official store", "shopee premium", "komisi xtra"
]

API_LOGS = []

def connect_google_sheet():
    sa_json = os.environ.get("GCP_SA_KEY")
    sheet_id = os.environ.get("SHEET_ID")
    if not sa_json or not sheet_id:
        raise ValueError("GCP_SA_KEY atau SHEET_ID belum diset di GitHub Secrets!")
    
    creds_dict = json.loads(sa_json)
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    client = gspread.authorize(creds)
    return client.open_by_key(sheet_id).sheet1

def apply_status_dropdown_and_colors(sheet, status_col_index, total_rows):
    try:
        sheet_id = sheet._properties["sheetId"]
        end_row = max(total_rows + 50, 200)
        grid_range = {
            "sheetId": sheet_id,
            "startRowIndex": 1,
            "endRowIndex": end_row,
            "startColumnIndex": status_col_index,
            "endColumnIndex": status_col_index + 1
        }

        status_styles = [
            {
                "label": "Draft",
                "bg": {"red": 0.90, "green": 0.91, "blue": 0.92},
                "fg": {"red": 0.24, "green": 0.25, "blue": 0.26}
            },
            {
                "label": "Ready",
                "bg": {"red": 0.81, "green": 0.89, "blue": 0.95},
                "fg": {"red": 0.07, "green": 0.33, "blue": 0.49}
            },
            {
                "label": "Uploaded",
                "bg": {"red": 0.07, "green": 0.45, "blue": 0.20},
                "fg": {"red": 1.0, "green": 1.0, "blue": 1.0}
            },
            {
                "label": "Skip",
                "bg": {"red": 0.69, "green": 0.07, "blue": 0.07},
                "fg": {"red": 1.0, "green": 1.0, "blue": 1.0}
            }
        ]

        requests_payload = [
            {
                "setDataValidation": {
                    "range": grid_range,
                    "rule": {
                        "condition": {
                            "type": "ONE_OF_LIST",
                            "values": [{"userEnteredValue": s["label"]} for s in status_styles]
                        },
                        "showCustomUi": True,
                        "strict": False
                    }
                }
            }
        ]

        meta = sheet.spreadsheet.fetch_sheet_metadata()
        for sh in meta.get("sheets", []):
            if sh.get("properties", {}).get("sheetId") == sheet_id:
                existing_rules = sh.get("conditionalFormats", [])
                for idx in reversed(range(len(existing_rules))):
                    ranges = existing_rules[idx].get("ranges", [])
                    if any(r.get("startColumnIndex") == status_col_index for r in ranges):
                        requests_payload.append({
                            "deleteConditionalFormatRule": {
                                "sheetId": sheet_id,
                                "index": idx
                            }
                        })

        for st in status_styles:
            requests_payload.append({
                "addConditionalFormatRule": {
                    "rule": {
                        "ranges": [grid_range],
                        "booleanRule": {
                            "condition": {
                                "type": "TEXT_EQ",
                                "values": [{"userEnteredValue": st["label"]}]
                            },
                            "format": {
                                "backgroundColor": st["bg"],
                                "textFormat": {
                                    "foregroundColor": st["fg"],
                                    "bold": True
                                }
                            }
                        }
                    },
                    "index": 0
                }
            })

        sheet.spreadsheet.batch_update({"requests": requests_payload})
    except Exception as e:
        print(f"[INFO] Gagal memperbarui dropdown & warna otomatis: {e}")

def get_wib_now():
    wib = timezone(timedelta(hours=7))
    return datetime.now(wib)

def get_wib_date():
    return get_wib_now().strftime("%d %b %Y")

def get_rotated_keywords(all_keywords, count=KEYWORDS_PER_RUN):
    total = len(all_keywords)
    if total <= count:
        return list(all_keywords)
    day_index = get_wib_now().timetuple().tm_yday
    start_idx = (day_index * count) % total
    selected = []
    for i in range(count):
        selected.append(all_keywords[(start_idx + i) % total])
    return selected

def decode_google_goto_payload(url):
    try:
        parsed = urlparse(url)
        qs = parse_qs(parsed.query)
        token = qs.get("url", [None])[0] or qs.get("q", [None])[0]
        if not token:
            return None
        if token.startswith("http"):
            return token

        for variant in [token, token.replace("-", "+").replace("_", "/")]:
            try:
                padded = variant + "=" * ((4 - len(variant) % 4) % 4)
                raw_bytes = base64.b64decode(padded, validate=False)
                ascii_chunks = re.findall(rb"[\x20-\x7e]{10,}", raw_bytes)
                for chunk in ascii_chunks:
                    text = chunk.decode("ascii", errors="ignore")
                    m = re.search(r"(https?://(?:www\.|id\.)?shopee\.co\.id/[A-Za-z0-9\-._~:/?#\[\]@!$&'()*+,;=%]+)", text)
                    if m:
                        return m.group(1)
            except Exception:
                continue
    except Exception:
        pass
    return None

def resolve_google_goto_redirect(url):
    decoded_local = decode_google_goto_payload(url)
    if decoded_local and "shopee.co.id" in decoded_local.lower():
        return decoded_local

    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8"
            }
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            final_url = resp.geturl()
            if final_url and "shopee.co.id" in final_url.lower():
                return final_url
            body = resp.read().decode("utf-8", errors="ignore")[:25000]
            m = re.search(r'(https?://(?:www\.|id\.)?shopee\.co\.id/[^\s"\'<>]+)', body)
            if m:
                return m.group(1)
    except urllib.error.HTTPError as he:
        loc = he.headers.get("Location", "") if he.headers else ""
        if loc and "shopee.co.id" in loc.lower():
            return loc
    except Exception:
        pass
    return url

def unwrap_redirect_url(raw_url):
    if not raw_url:
        return ""
    url = raw_url.strip()
    if url.startswith("//"):
        url = "https:" + url

    ru_match = re.search(r"/RU=([^/]+)", url)
    if ru_match:
        extracted = unquote(unquote(ru_match.group(1)))
        if "shopee.co.id" in extracted.lower():
            return extracted

    parsed = urlparse(url)
    qs = parse_qs(parsed.query)
    if "u" in qs and qs["u"]:
        u_val = qs["u"][0]
        if u_val.startswith("a1"):
            try:
                b64_str = u_val[2:]
                b64_str += "=" * ((4 - len(b64_str) % 4) % 4)
                decoded_b64 = base64.urlsafe_b64decode(b64_str).decode("utf-8", errors="ignore")
                if "shopee.co.id" in decoded_b64.lower():
                    return decoded_b64
            except Exception:
                pass

    for param in ["uddg", "u", "url", "q", "target", "dest", "r", "ru"]:
        if param in qs and qs[param]:
            candidate = unquote(unquote(qs[param][0]))
            if "shopee.co.id" in candidate.lower():
                return candidate

    decoded_full = unquote(unquote(url))
    direct_match = re.search(
        r'(https?://(?:www\.)?shopee\.co\.id/[^\s&"\'<>]+)',
        decoded_full,
        re.IGNORECASE
    )
    if direct_match:
        return direct_match.group(1)

    if "google." in parsed.netloc.lower() and parsed.path in ["/goto", "/url"]:
        resolved = resolve_google_goto_redirect(url)
        if "shopee.co.id" in resolved.lower():
            return resolved

    return decoded_full

def get_clean_product_url(raw_url):
    unwrapped = unwrap_redirect_url(raw_url)
    if not unwrapped or "shopee.co.id" not in unwrapped.lower():
        return None
        
    clean_base = unwrapped.split("?")[0].strip()
    lower_url = clean_base.lower()
    if any(bad in lower_url for bad in BLACKLIST_PATHS):
        return None
        
    parsed = urlparse(clean_base)
    if "shopee.co.id" not in parsed.netloc.lower():
        return None
        
    path = parsed.path.strip("/")
    if not path:
        return None
        
    id_match = re.search(r"-i\.(\d+)\.(\d+)", path) or re.search(r"product/(\d+)/(\d+)", path)
    if not id_match:
        return None
        
    shop_id, item_id = id_match.group(1), id_match.group(2)
    return f"https://shopee.co.id/product/{shop_id}/{item_id}"

def build_affiliate_dashboard_url(clean_product_url):
    encoded_target = quote(clean_product_url, safe="")
    return f"https://affiliate.shopee.co.id/offer/custom_link?url={encoded_target}"

def clean_title(title):
    cleaned = re.sub(
        r"(?i)(jual|beli|harga|promo|diskon|terbaru|termurah|terlengkap|terlaris|terbaik|"
        r"(?:januari|februari|maret|april|mei|juni|juli|agustus|september|oktober|november|desember)\s*20\d{2}|"
        r"shopee indonesia|\|.*|- shopee.*)",
        "",
        title
    )
    cleaned = re.sub(r"\[.*?\]|\(.*?\)", "", cleaned)
    cleaned = re.sub(r"\s*&\s*$", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -|&•")
    return cleaned[:75] + "..." if len(cleaned) > 75 else cleaned

def extract_store_name(raw_url, raw_title, snippet):
    unwrapped = unwrap_redirect_url(raw_url)
    url_match = re.search(r"shopee\.co\.id/([a-zA-Z0-9._-]+)/\d+/\d+", unwrapped)
    if url_match and url_match.group(1).lower() not in ["product", "mall", "shop", "buyer"]:
        return url_match.group(1)

    parts = [p.strip() for p in raw_title.split("|")]
    if len(parts) >= 3 and "shopee" in parts[-1].lower():
        candidate = parts[-2]
        if len(candidate) > 2 and "jual" not in candidate.lower():
            return candidate[:32]

    official_match = re.search(
        r"\b([A-Za-z0-9][A-Za-z0-9._-]{1,22}(?:\s+[A-Za-z0-9._-]{1,15}){0,2}\s+(?:Official\s*Shop|Official\s*Store))\b",
        f"{raw_title} {snippet}",
        re.IGNORECASE
    )
    if official_match:
        cand = official_match.group(1).strip()
        if not any(bad in cand.lower() for bad in ["jual", "beli", "promo", "harga", "terjual", "produk", "shopee"]):
            return cand[:32]

    lower_all = f"{raw_title} {snippet}".lower()
    if "shopee mall" in lower_all:
        return "Shopee Mall"
    if "official shop" in lower_all or "official store" in lower_all:
        return "Official Shop"
    if "shopee premium" in lower_all:
        return "Shopee Premium"
    if "star+" in lower_all:
        return "Toko Star+"

    shop_id_match = re.search(r"product/(\d+)/\d+", unwrapped) or re.search(r"-i\.(\d+)\.\d+", unwrapped)
    if shop_id_match:
        return f"Shop #{shop_id_match.group(1)}"

    return "Toko Shopee"

def extract_real_price(text, min_p, max_p):
    prices = []

    matches = re.findall(r"(?:Rp|IDR|\"price\"\s*:\s*\"?|\"priceRange\"\s*:\s*\"?).?\s*(\d{1,3}(?:[.,]\d{3})+)", text, re.IGNORECASE)
    for m in matches:
        try:
            val = int(re.sub(r"[.,]", "", m))
            if min_p <= val <= max_p:
                prices.append(val)
        except ValueError:
            continue

    raw_json_prices = re.findall(r"\"(?:price|lowPrice|highPrice)\"\s*:\s*\"?(\d{5,7})\"?", text, re.IGNORECASE)
    for m in raw_json_prices:
        try:
            val = int(m)
            if min_p <= val <= max_p:
                prices.append(val)
        except ValueError:
            continue

    rb_matches = re.findall(r"(?:Rp|IDR).?\s*(\d{2,3})\s*(?:rb|ribu|k)\b", text, re.IGNORECASE)
    for m in rb_matches:
        try:
            val = int(m) * 1000
            if min_p <= val <= max_p:
                prices.append(val)
        except ValueError:
            continue

    if prices:
        low_p = min(prices)
        high_p = max(prices)
        if low_p == high_p:
            return f"Rp {low_p:,}".replace(",", ".")
        return f"Rp {low_p:,} - Rp {high_p:,}".replace(",", ".")

    return "Cek Harga di Shopee"

def extract_sold_count(text):
    match = re.search(
        r"(\d+(?:[.,]\d+)?)\s*(rb|ribu|k)?\+?\s*(?:terjual|sold|ulasan|penilaian|reviews?)|"
        r"(?:terjual|sold)\s*(\d+(?:[.,]\d+)?)\s*(rb|ribu|k)?|"
        r"\"(?:ratingCount|reviewCount)\"\s*:\s*\"?(\d+)\"?",
        text,
        re.IGNORECASE
    )
    if not match:
        return None

    if match.group(5):
        try:
            return int(match.group(5))
        except ValueError:
            return None

    num_str = match.group(1) or match.group(3)
    unit = (match.group(2) or match.group(4) or "").lower()
    try:
        num = float(num_str.replace(",", "."))
        if unit in ["rb", "ribu", "k"]:
            num *= 1000
        return int(num)
    except ValueError:
        return None

def extract_rating(text):
    pola_rating = [
        r"\"(?:rating|ratingValue)\"\s*:\s*\"?([1-5][.,]\d)\"?",
        r"(?:rating|penilaian|bintang|⭐|★)\s*[:\-]?\s*([1-5][.,]\d)",
        r"([45][.,]\d)\s*/\s*5",
        r"([45][.,]\d)\s*\([\d.,]+\s*(?:rb|ribu|k)?\)"
    ]
    for pola in pola_rating:
        match = re.search(pola, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(",", "."))
            except ValueError:
                continue
    return None

def is_out_of_stock(text):
    lower = text.lower()
    return any(term in lower for term in OUT_OF_STOCK_TERMS)

def is_trusted_store(text):
    lower = text.lower()
    return any(badge in lower for badge in TRUSTED_STORE_BADGES)

def verify_live_product(clean_url):
    try:
        req = urllib.request.Request(
            clean_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
                "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8"
            }
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 404:
                return False
            final_url = resp.geturl().lower()
            if any(bad in final_url for bad in ["/error", "/404", "is_from_login"]):
                return False
            html = resp.read().decode("utf-8", errors="ignore")[:80000].lower()
            bad_terms = [
                "produk tidak ditemukan", "halaman tidak ditemukan", "stok habis",
                "sold out", "habis terjual", "tidak tersedia", "tidak lagi tersedia",
                "\"stock\":0", "\"normal_stock\":0", "\"item_status\":\"banned\"",
                "\"item_status\":\"deleted\"", "\"status\":0"
            ]
            if any(term in html for term in bad_terms):
                return False
            return True
    except urllib.error.HTTPError as he:
        if he.code == 404:
            return False
        return True
    except Exception:
        return True

def calculate_quality_score(full_text, clean_url, rating, sold, has_real_price):
    lower = full_text.lower()
    score = 0
    if re.search(r"product/\d+/\d+", clean_url):
        score += 100000
    if rating is not None and rating >= 4.9:
        score += 60000
    if has_real_price:
        score += 45000
    if any(k in lower for k in ["komisi xtra", "komisi ekstra", "komisi hingga", "xtra"]):
        score += 180000
    if is_trusted_store(lower):
        score += 30000
    if sold is not None:
        score += sold
    return score

def extract_product_facts(snippet):
    if not snippet:
        return ""
    clean_snip = re.sub(r"\{.*?\}", " ", snippet)
    text = re.sub(
        r"(?i)(beli|jual|harga|murah|di shopee|shopee indonesia|terjual\s*\d+[\w.,]*|"
        r"rating\s*\d[.,]\d|star\+|shopee mall|shopee premium|official shop|cod|gratis ongkir|promo|diskon)",
        " ",
        clean_snip
    )
    text = re.sub(r"Rp\s?\d{1,3}(?:[.,]\d{3})+", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" .,-|•")
    
    parts = [p.strip() for p in re.split(r"[.|•\n]", text) if len(p.strip()) > 12]
    if parts:
        return parts[0][:110].rstrip(" ,-")
    return ""

def build_keunggulan(niche, product_name, snippet):
    short_name = " ".join(product_name.split()[:5])
    real_fact = extract_product_facts(snippet)
    
    if niche == "Jas Hujan":
        openers = [
            f"Jangan tunggu basah kuyup di jalan! {short_name} ini siap lindungi kamu pas hujan deras.",
            f"Sering rembes pas hujan lebat? Ganti ke {short_name} ini biar tetap kering dan nyaman berkendara.",
            f"Wajib sedia di jok motor! {short_name} ini praktis dan tangguh dipakai harian."
        ]
        cta = "Cek varian warna & stok terbarunya sebelum kehabisan!"
    elif niche == "Baju Lebaran":
        openers = [
            f"Mau tampil elegan tanpa bikin dompet menjerit? {short_name} ini potongannya anggun dan nyaman dipakai seharian.",
            f"Model seperti {short_name} ini biasanya cepat habis ukuran! Pas banget buat acara spesial maupun harian.",
            f"Look mewah tapi tetap ramah di kantong! {short_name} ini bikin penampilan makin rapi dan menawan."
        ]
        cta = "Amankan warna favoritmu sekarang mumpung stok masih lengkap!"
    else:
        openers = [
            f"Kulit kusam & butuh perawatan praktis? Coba rutin pakai {short_name} ini biar wajah tampak lebih sehat terawat.",
            f"Lagi cari skincare harian yang nyaman di kulit? {short_name} ini jadi salah satu yang banyak dicari.",
            f"Jangan asal pilih perawatan wajah! {short_name} ini formulanya nyaman dipakai untuk rutinitas harianmu."
        ]
        cta = "Cek detail manfaat & promo harganya sekarang!"
        
    opener = random.choice(openers)
    if real_fact:
        return f"{opener} Keunggulannya: {real_fact}. {cta}"
    return f"{opener} {cta}"

def search_via_serper_web(keyword, mode="strict"):
    api_key = os.environ.get("SERPER_API_KEY", "").strip()
    if not api_key:
        if "SERPER_MISSING" not in API_LOGS:
            API_LOGS.append("SERPER_MISSING: Environment variable SERPER_API_KEY kosong/tidak terbaca di workflow!")
        return []

    if mode == "strict":
        query = f"shopee.co.id {keyword} shopee mall"
    elif mode == "terlaris":
        query = f"shopee.co.id {keyword} official shop"
    else:
        query = f"shopee.co.id {keyword}"

    url = "https://google.serper.dev/search"
    payload = json.dumps({
        "q": query,
        "gl": "id",
        "hl": "id",
        "num": 20
    }).encode("utf-8")

    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    }

    results = []
    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw_body = resp.read().decode("utf-8", errors="ignore")
            data = json.loads(raw_body)
            organic = data.get("organic", [])
            if len(API_LOGS) < 40:
                API_LOGS.append(f"SERPER_{mode.upper()} ({query[:42]}): dapat {len(organic)} organic results")
            for item in organic:
                link = item.get("link", "")
                title = item.get("title", "")
                snippet = item.get("body", "") or item.get("snippet", "")
                extra_meta = []
                for field in ["rating", "ratingCount", "price", "priceRange", "currency", "richSnippet", "attributes"]:
                    if field in item and item[field] is not None:
                        extra_meta.append(f'"{field}": {json.dumps(item[field])}')
                meta_str = " ".join(extra_meta)
                results.append({
                    "href": link,
                    "title": title,
                    "body": snippet,
                    "meta": meta_str
                })
    except urllib.error.HTTPError as he:
        err_body = he.read().decode("utf-8", errors="ignore")[:150]
        if len(API_LOGS) < 40:
            API_LOGS.append(f"SERPER_HTTP_{he.code}: {err_body}")
    except Exception as e:
        if len(API_LOGS) < 40:
            API_LOGS.append(f"SERPER_ERR: {str(e)}")

    return results

def filter_candidates(search_results, niche, config, seen_urls, seen_titles, stats, require_badge=True):
    min_p = config["min_price"]
    max_p = config["max_price"]
    must_have = [w.lower() for w in config.get("must_have", [])]
    exclude = [w.lower() for w in config.get("exclude", [])]
    candidates = []

    for item in search_results:
        raw_url = item.get("href", "")
        raw_title = item.get("title", "")
        snippet = item.get("body", "")
        meta_str = item.get("meta", "")
        full_text = f"{raw_title} {snippet} {meta_str}"
        lower_title = raw_title.lower()

        clean_url = get_clean_product_url(raw_url)
        if not clean_url:
            stats["rejected_url"] += 1
            if len(stats["debug_rejected_urls"]) < 5:
                stats["debug_rejected_urls"].append(raw_url[:140])
            continue

        if clean_url.lower() in seen_urls or any(clean_url.lower() in s for s in seen_urls):
            stats["rejected_dup"] += 1
            continue

        if must_have and not any(w in lower_title for w in must_have):
            stats["rejected_kw"] += 1
            continue
        if exclude and any(w in lower_title for w in exclude):
            stats["rejected_kw"] += 1
            continue

        if require_badge and not is_trusted_store(full_text):
            stats["rejected_store"] += 1
            continue

        if is_out_of_stock(full_text):
            stats["rejected_oos"] += 1
            continue

        sold = extract_sold_count(full_text)
        if (sold is not None and sold < MIN_SOLD) or '0 terjual' in full_text.lower():
            stats["rejected_sold"] += 1
            continue
        sold_display = f"{sold}+" if sold is not None else "-"

        rating = extract_rating(full_text)
        if rating is not None and rating < MIN_RATING:
            stats["rejected_rating"] += 1
            continue
        rating_display = f"{rating}" if rating is not None else "-"

        harga_str = extract_real_price(full_text, min_p, max_p)
        has_real_price = (harga_str != "Cek Harga di Shopee")
        store_name = extract_store_name(raw_url, raw_title, snippet)

        clean_name = clean_title(raw_title)
        if len(clean_name) < 8 or clean_name.lower() in seen_titles:
            stats["rejected_dup"] += 1
            continue

        if not verify_live_product(clean_url):
            stats["rejected_oos"] += 1
            continue

        score = calculate_quality_score(full_text, clean_url, rating, sold, has_real_price)
        dashboard_affiliate_url = build_affiliate_dashboard_url(clean_url)

        candidates.append({
            "score": score,
            "niche": niche,
            "name": clean_name,
            "store_name": store_name,
            "snippet": snippet,
            "harga_str": harga_str,
            "clean_url": clean_url,
            "dashboard_url": dashboard_affiliate_url,
            "rating": rating_display,
            "sold": sold_display
        })

    return candidates

def run_scraper():
    sheet = connect_google_sheet()
    all_rows = sheet.get_all_values()
    
    header_row = all_rows[0] if all_rows else []
    col_offset = 0
    for idx, col_name in enumerate(header_row):
        if col_name.strip().lower() in ["id", "prod_id", "nama_produk"]:
            if col_name.strip().lower() == "nama_produk":
                col_offset = idx - 1
            else:
                col_offset = idx
            break
    if col_offset < 0:
        col_offset = 0

    seen_titles = {row[col_offset + 1].strip().lower() for row in all_rows[1:] if len(row) > col_offset + 1 and row[col_offset + 1].strip()}
    seen_urls = set()

    for row in all_rows[1:]:
        for idx_rel in [4, 5]:
            c_idx = col_offset + idx_rel
            if len(row) > c_idx and row[c_idx].strip():
                for line in row[c_idx].splitlines():
                    seen_urls.add(unquote(line.strip()).lower())
    
    new_rows_for_sheet = []
    report_items = []
    active_keywords_report = {}
    tanggal_str = get_wib_date()

    stats = {
        "raw_found": 0,
        "rejected_url": 0,
        "rejected_dup": 0,
        "rejected_kw": 0,
        "rejected_store": 0,
        "rejected_oos": 0,
        "rejected_price": 0,
        "rejected_sold": 0,
        "rejected_rating": 0,
        "accepted": 0,
        "per_niche": {n: 0 for n in NICHES},
        "debug_rejected_urls": []
    }

    for niche, config in NICHES.items():
        todays_keywords = get_rotated_keywords(config["keywords"], KEYWORDS_PER_RUN)
        active_keywords_report[niche] = todays_keywords
        for kw in todays_keywords:
            strict_results = search_via_serper_web(kw, mode="strict")
            stats["raw_found"] += len(strict_results)
            kw_candidates = filter_candidates(
                strict_results, niche, config, seen_urls, seen_titles, stats, require_badge=True
            )

            if len(kw_candidates) < MAX_STORES_PER_PRODUCT:
                time.sleep(0.35)
                terlaris_results = search_via_serper_web(kw, mode="terlaris")
                stats["raw_found"] += len(terlaris_results)
                kw_candidates.extend(
                    filter_candidates(terlaris_results, niche, config, seen_urls, seen_titles, stats, require_badge=True)
                )

            if len(kw_candidates) < MAX_STORES_PER_PRODUCT:
                time.sleep(0.35)
                fallback_results = search_via_serper_web(kw, mode="fallback")
                stats["raw_found"] += len(fallback_results)
                kw_candidates.extend(
                    filter_candidates(fallback_results, niche, config, seen_urls, seen_titles, stats, require_badge=False)
                )

            print(f"[{niche} | {kw}] -> {len(kw_candidates)} kandidat lolos")

            kw_candidates.sort(key=lambda x: x["score"], reverse=True)
            top_2_stores = []
            for cand in kw_candidates:
                if cand["clean_url"].lower() in seen_urls:
                    continue
                seen_urls.add(cand["clean_url"].lower())
                top_2_stores.append(cand)
                if len(top_2_stores) >= MAX_STORES_PER_PRODUCT:
                    break

            if top_2_stores:
                primary = top_2_stores[0]
                seen_titles.add(primary["name"].lower())
                
                keunggulan_str = build_keunggulan(niche, primary["name"], primary["snippet"])

                product_link_cell = "\n".join([st["clean_url"] for st in top_2_stores])
                affiliate_link_cell = "\n".join([st["dashboard_url"] for st in top_2_stores])

                row_data = ([""] * col_offset) + [
                    "",
                    primary["name"],
                    keunggulan_str,
                    primary["harga_str"],
                    product_link_cell,
                    affiliate_link_cell,
                    "",
                    "Draft"
                ]
                new_rows_for_sheet.append(row_data)

                report_items.append({
                    "niche": niche,
                    "name": primary["name"],
                    "harga": primary["harga_str"],
                    "stores": top_2_stores
                })
                stats["accepted"] += 1
                stats["per_niche"][niche] += 1

            time.sleep(0.6)

    if new_rows_for_sheet:
        start_col_letter = chr(ord("A") + col_offset)
        sheet.append_rows(
            new_rows_for_sheet,
            value_input_option="USER_ENTERED",
            table_range=f"{start_col_letter}1"
        )
        status_col_index = col_offset + 7
        apply_status_dropdown_and_colors(sheet, status_col_index, len(all_rows) + len(new_rows_for_sheet))
        print(f"Berhasil menambahkan {len(new_rows_for_sheet)} produk baru ke Google Sheets (Kolom ID dikosongkan untuk bot v8)!")
    else:
        print("Tidak ada produk baru yang lolos filter hari ini.")

    with open("riset_harian.md", "w", encoding="utf-8") as f:
        f.write(f"# Log Riset Harian Serper Google API v18.0 ({tanggal_str})\n\n")
        f.write(f"Total produk baru ditambahkan ke Google Sheets: **{len(new_rows_for_sheet)} produk**\n\n")
        f.write("### Rincian per Niche\n")
        for n_name, count in stats["per_niche"].items():
            f.write(f"- **{n_name}**: {count} produk\n")
        f.write("\n### Kata Kunci Rotasi Aktif Hari Ini\n")
        for n_name, kw_list in active_keywords_report.items():
            f.write(f"- **{n_name}**: {', '.join(kw_list)}\n")
        f.write("\n### Diagnosa Pencarian\n")
        f.write(f"- Hasil pencarian mentah ditemukan: {stats['raw_found']}\n")
        f.write(f"- Ditolak (bukan link produk Shopee): {stats['rejected_url']}\n")
        f.write(f"- Ditolak (sudah ada di Google Sheets): {stats['rejected_dup']}\n")
        f.write(f"- Ditolak (tidak cocok kata kunci): {stats['rejected_kw']}\n")
        f.write(f"- Ditolak (bukan Mall / Official / Premium / Star+): {stats['rejected_store']}\n")
        f.write(f"- Ditolak (stok habis / produk dihapus): {stats['rejected_oos']}\n")
        f.write(f"- Ditolak (tanpa harga nyata / di luar rentang): {stats['rejected_price']}\n")
        f.write(f"- Ditolak (terjual/ulasan < {MIN_SOLD}): {stats['rejected_sold']}\n")
        f.write(f"- Ditolak (rating < {MIN_RATING}): {stats['rejected_rating']}\n")
        f.write(f"- Lolos & masuk tabel: {stats['accepted']}\n\n")
        
        if API_LOGS:
            f.write("### Log Koneksi Serper API\n")
            for log_line in API_LOGS:
                f.write(f"- `{log_line}`\n")
            f.write("\n")

        if report_items:
            f.write("### Daftar Produk & 2 Pilihan Toko Teratas\n")
            for idx_item, item in enumerate(report_items, start=1):
                links_md = " | ".join([
                    f"[Toko {idx+1}: {st['store_name']} (⭐{st['rating']} | {st['sold']})]({st['dashboard_url']})"
                    for idx, st in enumerate(item["stores"])
                ])
                f.write(f"- **#{idx_item}** ({item['niche']}) | {item['name']} | {item['harga']} | {links_md}\n")
            f.write("\n")

        if stats["debug_rejected_urls"]:
            f.write("### Sampel URL Tertolak (Diagnostik)\n")
            for u in stats["debug_rejected_urls"]:
                f.write(f"- `{u}`\n")
            f.write("\n")

if __name__ == "__main__":
    run_scraper()
