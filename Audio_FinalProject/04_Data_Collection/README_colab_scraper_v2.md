# Chạy scraper v2 trên Google Colab

File code: `colab_scrape_articles_plus_metadata_v2.py`. Script giữ các mẫu báo đã có, thêm mẫu mới rồi xuất lại một CSV chính. Không tạo câu mẫu/template.

## Thao tác

1. Tải file `.py` lên Colab.
2. Chạy ô cài thư viện: `!pip -q install requests beautifulsoup4 trafilatura feedparser pandas tqdm`.
3. Chạy ô Python: `%run /content/colab_scrape_articles_plus_metadata_v2.py` (đổi đường dẫn nếu Colab lưu file ở thư mục khác).
4. Khi được hỏi, tải lên `01_Dataset/Vietnamese_TN_WebScraped_3000.csv` hiện tại.
5. Chờ hoàn tất; tải file cùng tên do Colab tải xuống. Mẫu mới được giữ URL nguồn và được đánh dấu PENDING/NEEDS_NORMALIZATION; hãy chạy lại bộ chuẩn hóa cục bộ sau khi thay CSV.

## Bổ sung đã làm

- Timestamp: ưu tiên nội dung của thẻ `<time datetime>` nằm trong bài, sau đó metadata ngày xuất bản. Không đọc đồng hồ chạy trên thanh header. Lấy chuỗi timestamp gốc làm `raw_sentence`, rồi gán riêng DATE/TIME khi lớp đó chưa đủ 300.
- Nguồn mới: Dân Trí, VietNamNet, Người Lao Động, VOV, VTV, Quân đội Nhân dân và Báo Chính phủ; tất cả URL phải qua allowlist và robots.txt. Không thêm website trường học.
- Truy vấn RSS tìm bài theo các cụm về phương trình/công thức, tần số vô tuyến/băng tần và giờ đăng. URL được xen kẽ theo hostname để tránh dồn lượt tải vào một báo.
- Chống 429: chạy tuần tự, nghỉ tối thiểu 2,5 giây mỗi host cộng jitter, đọc `Retry-After`, exponential backoff tối đa 6 lần, giới hạn 220 bài mỗi hostname và lưu checkpoint sau mỗi 25 bài. Nếu một host vẫn chặn, code bỏ qua sau số lần thử thay vì tiếp tục dồn yêu cầu.

Kết quả số lượng phụ thuộc RSS, robots.txt, cấu trúc timestamp và giới hạn của từng tòa soạn tại thời điểm chạy; code sẽ in lớp nào chưa đạt 300 thay vì bù bằng dữ liệu tự tạo.
