# Báo cáo rà soát dataset chuẩn hóa tiếng Việt

Dataset chính: `../01_Dataset/Vietnamese_TN_WebScraped_3000.csv`

## Cấu trúc và nguồn dữ liệu

- Tổng số bản ghi: **6.859**; có đủ `raw_sentence`, `token`, `token_class` và `normalized_text` ở tất cả bản ghi.
- Câu gốc khác nhau: **4.004**.
- Bản ghi có URL web: **6.313**, thuộc **344 URL**; trong đó origin chính `web_scraped` có 3.291 câu gốc khác nhau.
- Bản ghi tổng hợp/template: **546** (`synthetic_balancing_template`). Giữ nhãn nguồn để không báo cáo chúng là dữ liệu cào web.
- Nguồn tài liệu giảng dạy: **43**; ghi chú URL và loại tài liệu ở `MATH_SYMBOLS_SOURCE_NOTES.md` cùng thư mục này.
- Mẫu trùng theo tổ hợp câu + token + lớp: **0**.
- `normalized_text` trống: **0**.

## Phân bố token sau rà soát mẫu

| Lớp | Số bản ghi |
|---|---:|
| CARDINAL | 2.455 |
| IDENTIFIER | 431 |
| DATE | 580 |
| TIME | 300 |
| DECIMAL | 868 |
| PERCENT | 544 |
| MEASURE | 659 |
| FREQUENCY | 300 |
| ABBREVIATION | 379 |
| MATH | 343 |

Một mẫu `689.589 chiếc` được đổi nhãn từ DECIMAL sang CARDINAL do dấu chấm phân cách hàng nghìn trong ngữ cảnh số lượng.

## Kiểm tra thủ công

- Đã đối chiếu **30 mẫu**, 3 mẫu từ mỗi lớp ban đầu; tất cả có URL nguồn, không phải template.
- Trong lần kiểm tra đầu, 23 mẫu đạt, 4 phụ thuộc quy ước phát âm, 1 sai nhãn và 2 lỗi MATH. Nhãn/cách đọc của cả 3 lỗi đã được sửa trong CSV chính.
- Một bản ghi khác cùng token `a = 2S` cũng được đồng bộ `normalized_text` theo luật mới; bản ghi này vẫn giữ trạng thái cần rà soát thủ công.
- 30 dòng mẫu được ghi `MANUALLY_REVIEWED_PASS`; ba dòng hiệu chỉnh có `normalization_status=MANUALLY_REVIEWED_CORRECTED`.
- Bảng từng dòng: `../01_Dataset/MANUAL_SAMPLE_REVIEW.csv`; phương pháp và giới hạn: `MANUAL_SAMPLE_REVIEW.md`.

Đây là mẫu phân tầng nhỏ, không đại diện cho độ chính xác tổng thể. Các bản ghi ngoài 30 dòng mẫu vẫn cần rà soát; không xem toàn bộ CSV là gold data.

## Phân biệt nguồn và giới hạn sử dụng

- Origin trong dataset: 6.144 `web_scraped`, 124 `web_scraped_article_metadata`, 2 `web_scraped_reextracted`, 43 `web_scraped_teaching_material`, 546 `synthetic_balancing_template`.
- Không trình bày toàn bộ 6.859 dòng là câu được cào từ bài báo. Dùng `origin_type` để tách nguồn trong báo cáo.
- Engine hiện tại là rule-based; CSV cung cấp mẫu, nguồn, và dữ liệu đối chiếu. Engine chưa huấn luyện classifier từ CSV.
- Do CARDINAL vẫn nhiều hơn TIME/FREQUENCY khoảng 8 lần, nên chưa dùng nguyên trạng để huấn luyện classifier mà không có cân bằng/chia tập phù hợp.
