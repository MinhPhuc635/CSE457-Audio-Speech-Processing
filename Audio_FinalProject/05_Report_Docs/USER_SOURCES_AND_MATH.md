# Ghi chú lịch sử: nguồn người dùng gửi và MATH

Tài liệu này lưu lại nguồn và kết quả của các lượt thu thập trước. Các thư mục
output trung gian và một số script CLI được nhắc ở dưới không còn trong project
đã sắp xếp. Dataset hiện hành nằm ở `../01_Dataset/Vietnamese_TN_WebScraped_3000.csv`;
scraper được giữ để chạy lại là `../04_Data_Collection/colab_scrape_articles_plus_metadata_v2.py`
với hướng dẫn tại `../04_Data_Collection/README_colab_scraper_v2.md`.

## Danh sách và kết quả

- `sources_user_provided_and_math.tsv` chứa 41 URL người dùng gửi, 11 bài báo
  bổ sung cho MATH và một URL thay thế cho PDF NSO có lỗi đuôi tệp. Không thêm
  tài liệu của trường học; các nguồn bổ sung là báo VnExpress/Tuổi Trẻ.
- Kết quả sau chạy nằm tại `Vietnamese_TN_Scraped_UserSources/`.
- `tokens_for_manual_review.csv`: ứng viên từ nguồn, có URL, câu và ngữ cảnh.
- `math_candidates_for_manual_review.csv`: riêng các ứng viên được nhận dạng
  là MATH để rà soát.
- `token_distribution.csv` và `source_log.csv`: số lượng theo lớp, trạng thái
  từng URL.
- Lần chạy hiện tại trích 2.063 ứng viên, trong đó 82 ứng viên MATH. 50 URL
  thành công; ba URL NSO (hai biến thể cùng PDF) và Tạp chí Giao thông bị bỏ qua
  vì không kiểm tra được `robots.txt` (DNS lỗi với NSO; HTTP 501 với Tạp chí).
  URL NSO gốc trả 404; bản thay thế `.pdf.pdf` xuất hiện trong danh mục chính
  thức nhưng không được tải do không xác minh được robots policy.
- Phân bố ứng viên scrape: CARDINAL 925, ABBREVIATION 223, DECIMAL 192,
  MEASURE 265, PERCENT 143, TIME 58, FREQUENCY 38, DATE 113, MATH 82,
  IDENTIFIER 24.

## Nguồn MATH bổ sung

Các nguồn báo chí bổ sung có biểu thức hiện diện trong văn bản HTML, thay vì chỉ
nhắc tên môn Toán:

- [Gỡ rối bài toán lớp 7 gây tranh cãi – VnExpress](https://vnexpress.net/go-roi-bai-toan-lop-7-gay-tranh-cai-3303100.html): biểu thức phân số, phép chia, phương trình.
- [Bài toán bảy chú lùn chia sữa – VnExpress](https://vnexpress.net/bai-toan-bay-chu-lun-chia-sua-3127835.html): phương trình và phân số.
- [Độc giả giải bài toán lớp 7 – VnExpress](https://vnexpress.net/doc-gia-giai-bai-toan-lop-7-gay-tranh-cai-3302628.html): biến, phương trình và ký hiệu phép tính.
- [Đáp án các bài toán que diêm – VnExpress](https://vnexpress.net/dap-an-cac-bai-toan-que-diem-3484119.html): các phép tính tạo thành đẳng thức.
- [Lịch sử và ứng dụng của số Pi – VnExpress](https://vnexpress.net/lich-su-va-ung-dung-cua-so-pi-trong-doi-song-3894121.html): π, số thập phân và phân số.
- [Công thức Pi mới – Tuổi Trẻ](https://tuoitre.vn/cac-nha-khoa-hoc-tim-ra-cong-thuc-pi-hoan-toan-moi-sau-hang-ngan-nam-20250910091916157.htm): số π và các biểu thức so sánh.
- Cùng các bài người dùng gửi về ký hiệu toán, diện tích, bài toán que diêm,
  toán học ứng dụng và biểu thức số.

Các trang báo là nguồn xuất bản; bài có thể trích lời giáo viên/chuyên gia nhưng
không phải tài liệu do trường học phát hành. Mọi URL và ngữ cảnh được lưu để
truy nguyên. Mẫu từ trang Rao Vặt là nội dung người dùng đăng, không cùng mức
độ biên tập như bài báo; kiểm tra `source_name` và loại khỏi tập gold nếu không
phù hợp.

Pool cân bằng 1.000 mẫu hiện có 100/lớp, gồm 796 mẫu scrape và 204 mẫu tổng hợp
bù các lớp còn ít. Bảng nguồn theo lớp nằm trong
`Vietnamese_TN_Scraped_UserSources/balanced_pool_distribution.csv`.
Mẫu Rao Vặt do người dùng đăng được giữ trong corpus ứng viên nhưng đã loại khỏi
pool cân bằng vì nguồn đó không có quy trình biên tập như bài báo.

## Trạng thái hiện tại

Các lệnh và đường dẫn pool nêu trong ghi chú lịch sử này thuộc pipeline cũ và
không còn tương ứng với cấu trúc project hiện tại. Dataset chính được lưu tại
`../01_Dataset/Vietnamese_TN_WebScraped_3000.csv`. Hướng dẫn thu thập hiện hành
(Google Colab) nằm ở `../04_Data_Collection/README_colab_scraper_v2.md`.

## Lưu ý nhãn MATH

Scraper bổ sung nhận dạng công thức có dấu bằng, phân số, căn, số mũ, ký hiệu
Hy Lạp và các phép toán. Các khoảng số như `35–37 độ C`, phần trăm theo khoảng
và ngày dạng `28/6` được ưu tiên phân loại theo ngày/đơn vị/phần trăm. Tuy vậy,
MATH vẫn là nhãn ứng viên regex: cần xem câu đầy đủ và xác nhận lớp/cách đọc.
Các công thức chỉ nằm trong hình ảnh không được trích bằng parser HTML/PDF chữ.
