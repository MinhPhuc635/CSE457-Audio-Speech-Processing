# ================================================================
# Vietnamese text-normalization corpus: ARTICLE-ONLY scraper for Colab
# Collects real article sentences and token candidates only.
# It does not create template/synthetic examples.
# ================================================================

import csv
import feedparser
import hashlib
import io
import random
import re
import time
from datetime import datetime
from zoneinfo import ZoneInfo
from collections import Counter, defaultdict
from urllib.parse import quote_plus, urljoin, urlparse
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests
import trafilatura
from bs4 import BeautifulSoup
from tqdm.auto import tqdm

# Chỉ lấy bài từ các tòa soạn/báo đã chọn. Không lấy trang trường học,
# trang rao vặt, diễn đàn, nội dung do người dùng đăng hoặc file PDF trường học.
ALLOWED_DOMAINS = (
    "vnexpress.net", "tuoitre.vn", "thanhnien.vn", "laodong.vn", "tienphong.vn",
    "dantri.com.vn", "vietnamnet.vn", "nld.com.vn", "vov.vn", "vtv.vn",
    "qdnd.vn", "baochinhphu.vn"
)

# URL bài báo HTML đã chọn; danh sách được bổ sung tự động
# bằng RSS bên dưới. Các URL PDF, rao vặt và nguồn không phải báo đã bị loại.
SEED_URLS = [
    "https://vnexpress.net/ba-noi-nang-nong-nhat-ca-nuoc-4488485.html",
    "https://vnexpress.net/chuoi-ngay-nang-nong-dai-ky-luc-o-sai-gon-4739003.html",
    "https://vnexpress.net/lu-song-o-dak-lak-khanh-hoa-vuot-muc-lich-su-4962647.html",
    "https://vnexpress.net/nhieu-ho-lon-thieu-nuoc-4602989.html",
    "https://vnexpress.net/lam-phat-dang-len-khap-the-gioi-4372663.html",
    "https://vnexpress.net/benh-tang-huyet-ap-ngay-cang-pho-bien-4253678.html",
    "https://vnexpress.net/dong-dat-song-tranh-2-co-the-cao-hon-thiet-ke-dap-2244796.html",
    "https://vnexpress.net/se-quan-trac-dong-dat-gan-song-tranh-2-2228015.html",
    "https://vnexpress.net/quang-nam-yeu-cau-thuy-dien-xa-nuoc-de-don-lu-3632150.html",
    "https://vnexpress.net/nhiet-do-cuc-dai-o-viet-nam-co-the-tang-3-do-c-4909063.html",
    "https://vnexpress.net/mua-he-khac-nghiet-4617151.html",
    "https://vnexpress.net/giua-dong-mien-bac-nong-ky-luc-5153246.html",
    "https://vnexpress.net/hai-thuy-dien-o-thuong-nguon-da-nang-xa-dieu-tiet-5149868.html",
    "https://vnexpress.net/nuoc-ro-dap-song-tranh-2-van-chay-nhu-suoi-2226865.html",
    "https://vnexpress.net/nuoc-chay-nhu-suoi-qua-vet-nut-dap-thuy-dien-2226234-p2.html",
    "https://vnexpress.net/luong-nuoc-tham-o-thuy-dien-song-tranh-2-da-giam-2229996.html",
    "https://vnexpress.net/tranh-cai-tac-dong-cua-thuy-dien-nho-toi-mua-lu-4184489.html",
    "https://vnexpress.net/ba-nghich-ly-trong-chan-doan-dieu-tri-tang-huyet-ap-4833096.html",
    "https://vnexpress.net/nguoi-mua-nha-doanh-nghiep-dia-oc-ap-luc-khi-lai-suat-tang-cao-5044008.html",
    "https://vnexpress.net/fed-huong-den-lai-suat-cao-hon-du-giam-toc-da-tang-4545411.html",
    "https://vnexpress.net/ngan-hang-van-chao-lai-suat-tiet-kiem-toi-9-6-mot-nam-5148499.html",
    "https://vnexpress.net/saramonic-air-micro-thong-minh-gia-tu-3-3-trieu-4913230.html",
    "https://vnexpress.net/chip-trung-quoc-dat-xung-nhip-100-ghz-khong-can-dien-4858306.html",
    "https://vnexpress.net/dong-dat-thuy-dien-song-tranh-co-the-len-6-1-do-richter-2231423.html",
    "https://vnexpress.net/130-80-mmhg-nguong-can-nhac-dung-thuoc-tang-huyet-ap-4958271.html",
    "https://vnexpress.net/huyet-ap-4933512.html",
    "https://vnexpress.net/huyet-ap-the-nao-la-bat-thuong-4861752.html",
    "https://vnexpress.net/trung-quoc-cong-bo-tieu-chuan-melamine-trong-sua-2268949.html",
    "https://vnexpress.net/so-y-te-ha-noi-nuoc-song-da-dat-chuan-nhung-chua-nen-an-3998613.html",
    "https://vnexpress.net/mot-vai-dac-diem-ky-thuat-cua-loa-1472784.html",
    "https://vnexpress.net/thuat-ngu-mo-ta-am-thanh-cua-loa-1481595.html",
    "https://vnexpress.net/tai-nghe-gia-1-7-ty-dong-tai-viet-nam-3618402.html",
    "https://vnexpress.net/giao-su-hoang-xuan-sinh-hai-bai-toan-phai-giai-de-doi-moi-giao-duc-dai-hoc-4916568.html",
    "https://vnexpress.net/dap-an-cau-do-ky-hieu-toan-hoc-tuong-de-nhung-kho-3519939.html",
    "https://vnexpress.net/bai-toan-tinh-dien-tich-o-trang-thai-dong-4190811.html",
    "https://vnexpress.net/dap-an-bai-toan-con-cuu-cua-hoc-sinh-lop-6-3565459.html",
    "https://vnexpress.net/tinh-yeu-duoi-goc-nhin-toan-hoc-3574375.html",
    "https://vnexpress.net/day-toan-khong-chi-de-giai-phuong-trinh-tinh-dao-ham-4825354.html",
    "https://vnexpress.net/go-roi-bai-toan-lop-7-gay-tranh-cai-3303100.html",
    "https://vnexpress.net/lich-su-va-ung-dung-cua-so-pi-trong-doi-song-3894121.html",
    "https://vnexpress.net/bai-toan-cua-giao-vien-viet-nam-tren-bao-anh-4165121.html",
    "https://vnexpress.net/tich-phan-dao-ham-la-cong-cu-cua-ky-su-nha-kinh-te-4475162.html",
    "https://vnexpress.net/huong-dan-cach-giai-cac-dang-bai-trong-de-thi-lop-10-mon-toan-o-ha-noi-4891426.html",
    "https://vnexpress.net/bai-toan-tieu-hoc-sai-o-buoc-nao-khien-phu-huynh-boi-roi-5149635-p2.html",
    "https://vnexpress.net/bai-toan-bay-chu-lun-chia-sua-3127835.html",
    "https://vnexpress.net/doc-gia-giai-bai-toan-lop-7-gay-tranh-cai-3302628.html",
    "https://vnexpress.net/dap-an-cac-bai-toan-que-diem-3484119.html",
    "https://vnexpress.net/hieu-nham-vi-de-thi-toan-lop-10-in-mo-4616215.html",
    "https://tuoitre.vn/cac-nha-khoa-hoc-tim-ra-cong-thuc-pi-hoan-toan-moi-sau-hang-ngan-nam-20250910091916157.htm",
    "https://tuoitre.vn/cuoc-cach-mang-thoi-go-cua-tung-nha-20211008152745259.htm",
    "https://cuoi.tuoitre.vn/su-dung-cac-ky-hieu-toan-hoc-de-tao-thanh-phuong-trinh-dung-20230215145434104.htm",
    "https://cuoi.tuoitre.vn/3-cau-do-toan-hoc-lam-kho-ca-giao-vien-20230224055116966.htm",
    "https://cuoi.tuoitre.vn/tim-quy-luat-va-dien-so-con-thieu-vao-dau-hoi-cham-2025100111181072.htm",
    "https://vnexpress.net/nha-toan-hoc-phan-thanh-nam-bat-dinh-la-goc-re-cua-hy-vong-5050531.html",
    "https://thanhnien.vn/mang-5g-chinh-thuc-trien-khai-tai-viet-nam-185241015121330399.htm",
    "https://thanhnien.vn/mobifone-chinh-thuc-co-bang-tan-de-trien-khai-5g-185240709154232446.htm",
    "https://thanhnien.vn/qualcomm-zte-va-china-mobile-thu-nghiem-thanh-cong-mang-5g-185711835.htm",
    "https://thanhnien.vn/4g-bi-phan-nan-5g-se-ra-sao-185808980.htm",
    "https://laodong.vn/xa-hoi/vua-het-mua-lu-thanh-hoa-lai-chuan-bi-don-nang-nong-1371335.ldo",
    "https://tienphong.vn/tram-vo-tuyen-ma-giua-dam-lay-phat-mat-ma-bi-an-suot-40-nam-post974144.tpo",
    "https://tienphong.vn/sgo48-cai-cam-phuong-trinh-toan-hoc-thach-do-nguoi-ham-mo-trong-trailer-mv-moi-post1294969.tpo",
    "https://hoahoctro.tienphong.vn/ket-noi-sieu-toc-do-5g-dang-duoc-nhieu-nguoi-cho-doi-co-the-gay-ra-hau-qua-dang-so-nay-post1210686.tpo",
]

# RSS chính thức của VnExpress và Thanh Niên, cộng Google News RSS truy vấn
# giới hạn theo domain của các báo còn lại. Chỉ URL báo trong allowlist mới được tải.
RSS_FEEDS = [
    "https://vnexpress.net/rss/khoa-hoc-cong-nghe.rss",
    "https://vnexpress.net/rss/khoa-hoc.rss",
    "https://vnexpress.net/rss/so-hoa.rss",
    "https://vnexpress.net/rss/thoi-su.rss",
    "https://vnexpress.net/rss/kinh-doanh.rss",
    "https://thanhnien.vn/rss/cong-nghe.rss",
    "https://thanhnien.vn/rss/cong-nghe/tin-tuc-cong-nghe.rss",
    "https://thanhnien.vn/rss/thoi-su.rss",
]
SEARCH_TOPICS = [
    "toán học phương trình biểu thức công thức số pi căn bậc hai tích phân đạo hàm",
    "tần số vô tuyến GHz MHz kHz Hz băng tần viễn thông 4G 5G",
    "tần số phát thanh MHz kênh sóng vô tuyến",
    "giờ phút lịch thi đấu thời điểm 00:00 GMT+7 ngày đăng",
    "hệ thức công thức toán học phương trình x y phép tính",
]
# 7 tòa soạn bổ sung ngoài VnExpress/Thanh Niên/Tuổi Trẻ/Lao Động/Tiền Phong.
# Dùng Google News RSS để tìm URL, sau đó chỉ tải bài trên domain được allowlist.
EXTRA_NEWS_DOMAINS = ("dantri.com.vn", "vietnamnet.vn", "nld.com.vn", "vov.vn",
                      "vtv.vn", "qdnd.vn", "baochinhphu.vn")
for domain in ("vnexpress.net", "tuoitre.vn", "thanhnien.vn", "laodong.vn", "tienphong.vn", *EXTRA_NEWS_DOMAINS):
    for topic in SEARCH_TOPICS:
        query = quote_plus(f"site:{domain} {topic}")
        RSS_FEEDS.append(
            f"https://news.google.com/rss/search?q={query}&hl=vi&gl=VN&ceid=VN:vi"
        )

# Mỗi lớp mục tiêu tối thiểu 300 mẫu; nếu không đủ thật từ web, code báo thiếu,
# tuyệt đối không tự sinh mẫu để bù.
TARGET_PER_CLASS = 300
MAX_ARTICLES = 1200
MAX_PER_DOMAIN = 220
REQUEST_DELAY_SECONDS = 2.5  # khoảng nghỉ giữa các bài cùng website
OUTPUT_CSV = "/content/Vietnamese_TN_WebScraped_3000.csv"

CLASSES = ["CARDINAL", "IDENTIFIER", "DATE", "TIME", "DECIMAL", "PERCENT",
           "MEASURE", "FREQUENCY", "ABBREVIATION", "MATH"]
HEADERS = {"User-Agent": "VietnameseTextNormalizationStudentProject/1.0 (educational research)"}
session = requests.Session()
session.headers.update(HEADERS)
robots_cache = {}
_host_last_request = defaultdict(float)

def safe_get(url, *, timeout=25, **kwargs):
    """Serial host-aware GET with Retry-After and exponential backoff for 429/5xx."""
    host = domain_of(url)
    for attempt in range(6):
        since = time.monotonic() - _host_last_request[host]
        if since < REQUEST_DELAY_SECONDS:
            time.sleep(REQUEST_DELAY_SECONDS - since + random.uniform(0.2, 0.8))
        try:
            response = session.get(url, timeout=timeout, **kwargs)
            _host_last_request[host] = time.monotonic()
            if response.status_code not in (429, 500, 502, 503, 504):
                return response
            if attempt == 5:
                return response
            retry_after = response.headers.get("Retry-After", "")
            try:
                pause = float(retry_after) if retry_after else 0
            except ValueError:
                pause = 0
            pause = max(pause, min(90, 3 * (2 ** attempt)) + random.uniform(0.5, 3.0))
            print(f"HTTP {response.status_code}; nghỉ {pause:.1f}s rồi thử lại: {host}")
            time.sleep(pause)
        except requests.RequestException as exc:
            if attempt == 5:
                raise
            pause = min(90, 3 * (2 ** attempt)) + random.uniform(0.5, 3.0)
            print(f"Lỗi kết nối; nghỉ {pause:.1f}s rồi thử lại: {host} ({exc})")
            time.sleep(pause)
    raise RuntimeError("safe_get: hết số lần thử")

def domain_of(url):
    return (urlparse(url).hostname or "").lower().removeprefix("www.")

def allowed_domain(url):
    host = domain_of(url)
    return any(host == d or host.endswith("." + d) for d in ALLOWED_DOMAINS)

def robots_allowed(url):
    p = urlparse(url)
    origin = f"{p.scheme}://{p.netloc}"
    if origin not in robots_cache:
        parser = RobotFileParser()
        parser.set_url(origin + "/robots.txt")
        try:
            r = safe_get(origin + "/robots.txt", timeout=15)
            if r.status_code == 404:
                robots_cache[origin] = (True, None)
            elif r.status_code >= 400:
                robots_cache[origin] = (False, None)
            else:
                parser.parse(r.text.splitlines())
                robots_cache[origin] = (True, parser)
        except requests.RequestException:
            robots_cache[origin] = (False, None)
    ok, parser = robots_cache[origin]
    if not ok:
        return False
    return parser is None or parser.can_fetch(HEADERS["User-Agent"], url)

def rss_links(feed_url):
    if not robots_allowed(feed_url):
        return []
    try:
        response = safe_get(feed_url, timeout=25)
        response.raise_for_status()
        parsed = feedparser.parse(response.content)
        return [e.get("link", "") for e in parsed.entries if e.get("link")]
    except Exception as exc:
        print("RSS bỏ qua:", feed_url, "|", exc)
        return []

def resolve_article_url(url):
    """Resolve a Google News redirect without fetching the publisher page first."""
    for _ in range(5):
        if allowed_domain(url):
            return url
        host = domain_of(url)
        if host not in ("news.google.com", "google.com", "www.google.com"):
            return ""
        try:
            r = safe_get(url, timeout=20, allow_redirects=False)
            location = r.headers.get("Location", "")
            if not location:
                return ""
            url = urljoin(url, location)
        except requests.RequestException:
            return ""
    return url if allowed_domain(url) else ""

def parse_publish_datetime(html):
    """Return publication datetime plus its actual visible/meta source text."""
    soup = BeautifulSoup(html, "html.parser")
    candidates = []
    # Prefer the visible timestamp inside the article; do not read the live clock in site header.
    for selector, attr in [
        ('article time[datetime]', "datetime"),
        ('main article time[datetime]', "datetime"),
        ('time[itemprop="datePublished"]', "datetime"),
        ('meta[property="article:published_time"]', "content"),
        ('meta[property="og:article:published_time"]', "content"),
        ('meta[name="datePublished"]', "content"),
        ('meta[itemprop="datePublished"]', "content"),
    ]:
        for node in soup.select(selector):
            val = (node.get(attr) or node.get_text(" ", strip=True) or "").strip()
            raw = (node.get_text(" ", strip=True) or val).strip()
            if val:
                candidates.append((val, raw))
    for value, raw in candidates:
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
            return dt.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")), raw
        except (ValueError, TypeError):
            continue
    return None, ""

def fetch_article(url):
    if not allowed_domain(url) or not robots_allowed(url):
        return "", None, ""
    try:
        r = safe_get(url, timeout=35, allow_redirects=True)
        r.raise_for_status()
        if not allowed_domain(r.url):
            return "", None, ""
        published, published_raw = parse_publish_datetime(r.text)
        text = trafilatura.extract(r.text, include_comments=False, include_tables=True,
                                   favor_precision=True)
        if not text or len(text.strip()) < 120:
            soup = BeautifulSoup(r.content, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
                tag.decompose()
            main = soup.find("article") or soup.find("main") or soup.body or soup
            text = main.get_text(" ", strip=True)
        return re.sub(r"\s+", " ", text or "").strip(), published, published_raw
    except Exception as exc:
        print("Bài bỏ qua:", url, "|", exc)
        return "", None, ""

def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-ỸĐ0-9(])|\n+", text)
    return [re.sub(r"\s+", " ", s).strip() for s in parts if len(s.strip()) >= 25]

# Regex cụ thể đứng trước regex tổng quát để token dài có lớp phù hợp hơn.
PATTERNS = [
    ("DATE", re.compile(r"(?<!\d)(?:(?:ngày\s*)?(?:0?[1-9]|[12]\d|3[01])[/.-](?:0?[1-9]|1[0-2])[/.-](?:19|20)\d{2}|(?:0?[1-9]|[12]\d|3[01])[/.-](?:0?[1-9]|1[0-2])|(?:0?[1-9]|1[0-2])/(?:19|20)\d{2})(?!\d)", re.I)),
    ("TIME", re.compile(r"(?<!\d)(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?!\d)|(?<!\d)(?:[01]?\d|2[0-3])\s*h(?:[0-5]\d)?(?!\w)", re.I)),
    ("FREQUENCY", re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?(?:\s*[-–]\s*\d+(?:[.,]\d+)?)?\s*(?:kHz|MHz|GHz|Hz)\b", re.I)),
    ("PERCENT", re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?(?:\s*[-–]\s*\d+(?:[.,]\d+)?)?\s*%")),
    ("MEASURE", re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?(?:\s*[-–]\s*\d+(?:[.,]\d+)?)?\s*(?:mmHg|°\s*[CF]|độ\s*[CF]|km/h|m/s|km²|m²|m³|km|cm|mm|m|kg|mg|g|tấn|ml|mL|lít|l|kW|MW|W|kV|mV|V|mA|A|dB|ms|s|phút|giờ|Mbps|Gbps|GB|MB|TB|ppm|Pa|kPa|MPa)\b", re.I)),
    ("IDENTIFIER", re.compile(r"(?<!\w)(?=[A-Z0-9/-]*[A-Z])(?=[A-Z0-9/-]*\d)[A-Z]{1,10}[A-Z0-9]*(?:[-/][A-Z0-9]+){0,3}(?!\w)")),
    ("ABBREVIATION", re.compile(r"(?<!\w)(?:PGS\.?\s*TS\.?|P\.GS\.?|GS\.?|TS\.?|ThS\.?|NCS\.?|BS\.?|KS\.?|QCVN|TCVN|CNTT|ĐTVT|DSP|DFT|FFT|FIR|IIR|CPU|RAM|ROM|TTS|AI|RF|EVN|BTS|MHz|GHz|kHz)(?!\w)", re.I)),
    ("MATH", re.compile(r"(?<!\w)(?:[A-Za-zπ]\s*(?:\^\s*\d+|[²³⁴])|\d+(?:[.,]\d+)?\s*(?:[+−\-×÷]|=|<|>|≤|≥|≈|≠)\s*[-\wπ\d.,^²³⁴()√]+|[-\wπ\d.,^²³⁴()√]+\s*=\s*[-\wπ\d.,^²³⁴()√]+|√\s*\d+|\d+\s*/\s*\d+)(?!\w)")),
    ("DECIMAL", re.compile(r"(?<![\w/])\d+[.,]\d+(?![\w/])")),
    ("CARDINAL", re.compile(r"(?<![\w/.,])\d{1,3}(?:[., ]\d{3})+|(?<![\w/.,])\d+(?![\w/.,])")),
]

DATE_CONTEXT = re.compile(r"\b(?:ngày|hôm|tháng|năm|vào|đến|từ|lúc|sáng|chiều|tối|đêm|thứ)\b", re.I)
MATH_CONTEXT = re.compile(r"\b(?:toán|phương trình|biểu thức|công thức|phép tính|kết quả|nghiệm|định lý|tính|bằng)\b", re.I)

def extract_candidates(sentence):
    found = []
    for cls, pattern in PATTERNS:
        for m in pattern.finditer(sentence):
            token = m.group(0).strip()
            left = sentence[max(0, m.start()-70):m.start()]
            if cls == "DATE" and not re.search(r"[/.-]\d{4}$", token) and not DATE_CONTEXT.search(left + " " + sentence[m.end():m.end()+30]):
                continue
            if cls == "MATH" and re.fullmatch(r"\d+\s*/\s*\d+", token) and not MATH_CONTEXT.search(sentence):
                continue
            found.append((m.start(), m.end(), cls, token))
    # Ưu tiên candidate dài nhất tại cùng vị trí; loại overlap.
    found.sort(key=lambda x: (x[0], -(x[1]-x[0]), [c for c,_ in PATTERNS].index(x[2])))
    chosen, last_end = [], -1
    for item in found:
        if item[0] >= last_end:
            chosen.append(item)
            last_end = item[1]
    return chosen

def normalize_key(text):
    return re.sub(r"\W+", " ", str(text).casefold(), flags=re.UNICODE).strip()

# Discover new article URLs from RSS feeds and topic searches.
article_urls = list(SEED_URLS)
for feed in tqdm(RSS_FEEDS, desc="Đọc RSS và tìm bài mới"):
    article_urls.extend(rss_links(feed))
    time.sleep(0.25)

resolved, seen_urls = [], set()
for u in article_urls:
    u = resolve_article_url(u)
    if u and allowed_domain(u):
        u = u.split("#", 1)[0]
        if u not in seen_urls:
            seen_urls.add(u)
            resolved.append(u)

# Xen kẽ publisher theo hostname để lượt cào không dồn toàn bộ yêu cầu vào một báo.
by_domain = defaultdict(list)
for article_url in resolved:
    by_domain[domain_of(article_url)].append(article_url)
interleaved = []
for i in range(max((len(v) for v in by_domain.values()), default=0)):
    for publisher in sorted(by_domain):
        if i < len(by_domain[publisher]):
            interleaved.append(by_domain[publisher][i])
resolved = interleaved
print("URL bài báo hợp lệ tìm được:", len(resolved), "| số domain:", len(by_domain))
# Nạp dataset hiện tại để lượt này chỉ bổ sung bài/token mới rồi xuất lại một file chính.
from google.colab import files
print("Tải lên Vietnamese_TN_WebScraped_3000.csv hiện tại để nối dữ liệu bổ sung.")
uploaded = files.upload()
base_name = next((name for name in uploaded if name.lower().endswith(".csv")), None)
if not base_name:
    raise ValueError("Hãy tải lên file CSV dataset hiện tại.")
base_df = pd.read_csv(io.BytesIO(uploaded[base_name]), encoding="utf-8-sig", keep_default_na=False)
required_cols = {"raw_sentence", "token", "token_class", "source_url"}
if not required_cols.issubset(base_df.columns):
    raise ValueError(f"CSV thiếu cột bắt buộc: {sorted(required_cols - set(base_df.columns))}")
rows = base_df.to_dict("records")
seen_examples = {
    (normalize_key(r.get("raw_sentence", "")), str(r.get("token", "")).casefold(),
     str(r.get("token_class", "")).upper())
    for r in rows
}
article_count = Counter()
class_counts = Counter(str(x).upper() for x in base_df["token_class"])
print("Đã nạp", len(rows), "mẫu hiện có; sẽ ưu tiên bù lớp còn thiếu.")
def write_checkpoint():
    if rows:
        pd.DataFrame(rows).drop_duplicates(
            subset=["raw_sentence", "token", "token_class"], keep="first"
        ).to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

for article_index, url in enumerate(tqdm(resolved[:MAX_ARTICLES], desc="Cào bài báo được robots cho phép"), start=1):
    domain = domain_of(url)
    if article_count[domain] >= MAX_PER_DOMAIN:
        continue
    article_count[domain] += 1
    text, published, published_raw = fetch_article(url)
    if not text and not published:
        continue
    # Thêm ngày/giờ đăng từ metadata của bài, không lấy đồng hồ hiện tại trên header website.
    if published and published.hour is not None:
        date_token = published.strftime("%d/%m/%Y")
        time_token = published.strftime("%H:%M")
        # Dùng nguyên văn thời điểm hiển thị/metadata lấy từ trang, không dựng câu theo template.
        metadata_snippet = re.sub(r"\s+", " ", published_raw).strip() or f"{date_token} {time_token}"
        metadata_tokens = []
        if class_counts["DATE"] < TARGET_PER_CLASS:
            metadata_tokens.append(("DATE", date_token))
        if class_counts["TIME"] < TARGET_PER_CLASS:
            metadata_tokens.append(("TIME", time_token))
        for cls, token in metadata_tokens:
            key = (normalize_key(metadata_snippet), token.casefold(), cls.upper())
            if key not in seen_examples:
                seen_examples.add(key)
                rid = hashlib.sha1((url + "|published|" + cls + "|" + token).encode("utf-8")).hexdigest()
                rows.append({
                    "record_id": rid, "raw_sentence": metadata_snippet, "token": token,
                    "token_class": cls, "normalized_text": "", "context_left": "",
                    "context_right": "thời điểm xuất bản lấy từ metadata/trang bài báo",
                    "source_name": domain, "source_url": url,
                    "origin_type": "web_scraped_article_metadata",
                    "manual_review_status": "PENDING",
                    "normalization_status": "NEEDS_NORMALIZATION",
                })
                class_counts[cls] += 1
    for sentence in split_sentences(text):
        sent_key = normalize_key(sentence)
        for start, end, cls, token in extract_candidates(sentence):
            key = (sent_key, token.casefold(), cls.upper())
            if key in seen_examples:
                continue
            seen_examples.add(key)
            left = sentence[max(0, start-100):start]
            right = sentence[end:end+100]
            rid = hashlib.sha1((url + "|" + sent_key + "|" + token + "|" + cls).encode("utf-8")).hexdigest()
            rows.append({
                "record_id": rid,
                "raw_sentence": sentence,
                "token": token,
                "token_class": cls,
                "normalized_text": "",  # chưa gán nhãn cách đọc
                "context_left": left,
                "context_right": right,
                "source_name": domain,
                "source_url": url,
                "origin_type": "web_scraped",
                "manual_review_status": "PENDING",
                "normalization_status": "NEEDS_NORMALIZATION",
            })
            class_counts[cls] += 1
    # Dừng sớm khi đã đủ tối thiểu 300 mẫu thực cho từng lớp.
    if all(class_counts[c] >= TARGET_PER_CLASS for c in CLASSES):
        break
    if article_index % 25 == 0:
        write_checkpoint()
        print(f"Checkpoint: {len(rows)} mẫu; phân bố hiện tại: {dict(class_counts)}")
    time.sleep(REQUEST_DELAY_SECONDS)

columns = ["record_id","raw_sentence","token","token_class","normalized_text",
           "context_left","context_right","source_name","source_url","origin_type",
           "manual_review_status","normalization_status"]
df = pd.DataFrame(rows, columns=columns)
if not df.empty:
    df = df.drop_duplicates(subset=["raw_sentence","token","token_class"], keep="first")
    df = df.sort_values(["token_class","source_name","source_url"], kind="stable")
df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

counts = df["token_class"].value_counts().reindex(CLASSES, fill_value=0) if not df.empty else pd.Series(0, index=CLASSES)
print("\nĐÃ LƯU:", OUTPUT_CSV)
print("Tổng mẫu web duy nhất:", len(df))
print("Số nguồn báo:", df["source_name"].nunique() if not df.empty else 0)
print("\nSố mẫu theo lớp:\n", counts.to_string())
short = counts[counts < TARGET_PER_CLASS]
if len(short):
    print("\nCHƯA ĐỦ 300 MẪU ở các lớp:", short.to_dict())
    print("Không có mẫu template nào được thêm. Hãy tăng MAX_ARTICLES hoặc bổ sung thêm bài báo trong SEED_URLS/RSS_FEEDS rồi chạy lại.")
else:
    print("\nĐạt ít nhất 300 mẫu web cho cả 10 lớp (tổng tối thiểu 3.000).")
print("TIME/DATE metadata dùng nguyên văn timestamp trang báo, không sinh câu template; rà soát nhãn và giữ URL nguồn.")

from google.colab import files
files.download(OUTPUT_CSV)
