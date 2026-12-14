# Nguồn văn bản và ghi chú scraper

Đây là ghi chú nguồn và lịch sử thu thập, không phải hướng dẫn chạy scraper local
hiện hành. Mã scraper được giữ trong `colab_scrape_articles_plus_metadata_v2.py`;
xem `README_colab_scraper_v2.md` để chạy phiên bản này trên Google Colab.

## Nguồn đã chọn

Các trang/PDF bên dưới là học liệu kỹ thuật và văn bản quy chuẩn có nội dung
liên quan đến xử lý tín hiệu, viễn thông, tần số, đơn vị và toán học.

| Nguồn | Dạng | Lớp token dự kiến |
|---|---|---|
| [Đề cương Xử lý tín hiệu số – UNETI](https://uneti.edu.vn/wp-content/uploads/2020/05/HP28.-%C4%90CCT_X%E1%BB%AD-l%C3%BD-t%C3%ADn-hi%E1%BB%87u-s%E1%BB%91.pdf) | PDF | CARDINAL, DATE, MEASURE, ABBREVIATION, MATH |
| [Đề cương Xử lý tín hiệu số – Đại học Nha Trang](https://khoaddt.ntu.edu.vn/uploads/26/images/bomondttd/files/DeCuongChiTietHPXuLyTinHieuSo.pdf) | PDF | CARDINAL, ABBREVIATION, MATH |
| [Phụ lục Thông tư 10/2023 – Bộ TT&TT](https://storage.dx.gov.vn/Data/c_0/2023/10/05/1-tt-so-10-2023-bo-tttt-05-09-2023-638320988004284846.pdf) | PDF | DATE, CARDINAL, FREQUENCY, MEASURE, IDENTIFIER, ABBREVIATION |
| [Thông tư 12/QCVN phổ tần số – Vietnam Trade Portal](https://www.vietnamtradeportal.gov.vn/kcfinder/upload/files/Thong%20Tu%2012-QCVN.pdf) | PDF | DATE, CARDINAL, FREQUENCY, MEASURE, IDENTIFIER, ABBREVIATION |

Nội dung công khai không đồng nghĩa với quyền tái phân phối toàn văn. Trước khi
đưa dữ liệu nguồn vào báo cáo/phụ lục công khai, hãy ghi trích dẫn và kiểm tra
điều khoản tái sử dụng. Script chỉ tải URL được liệt kê, kiểm tra `robots.txt`,
chờ giữa các nguồn, giới hạn tài liệu 30 MB và lưu URL trên từng token.

## Scraper hiện hành

Chạy scraper v2 trên Google Colab theo hướng dẫn trong `README_colab_scraper_v2.md`.
Các lệnh bên dưới nhắc tới script/pool cũ không còn nằm trong project hiện tại;
không dùng chúng để tái tạo dataset cuối.

### Nguồn bổ sung đa báo chí

`sources_additional_vietnamese.tsv` liệt kê các bài từ Tuổi Trẻ, Tuổi Trẻ Cười,
VnExpress, Thanh Niên, Lao Động và Tiền Phong; các manifest khác lưu danh sách
nguồn đã tổng hợp trong quá trình xây dựng corpus. Đây là tài liệu truy xuất
nguồn và lịch sử, không phải lệnh chạy scraper cũ. Hướng dẫn đang dùng nằm ở
`README_colab_scraper_v2.md`; file dataset chính đặt tại
`../01_Dataset/Vietnamese_TN_WebScraped_3000.csv`.

Các ghi chú và số liệu về pool trung gian bên dưới phản ánh những lần thu thập
trước đó. Chúng không đại diện cho cấu trúc file hiện tại hoặc trạng thái dataset
chính hiện tại.

## Giới hạn

Lớp token được đề xuất bằng regex, không phải nhãn đã xác minh. `normalized_text`
để trống và mọi dòng cần rà soát thủ công. Dữ liệu web tự nhiên lệch lớp; DATE,
TIME, IDENTIFIER và MATH thường ít hơn CARDINAL. Không sao chép mẫu để làm cân
bằng. Có thể bổ sung bằng ví dụ template nhưng phải giữ cột nguồn phân biệt
`web_scraped` và `synthetic`, rồi đánh giá hai nhóm riêng.
