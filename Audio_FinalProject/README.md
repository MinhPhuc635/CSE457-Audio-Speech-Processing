# Chuẩn hóa văn bản tiếng Việt trước TTS

Project nhận văn bản tiếng Việt, phát hiện token và xuất chuỗi đọc trước khi đưa vào TTS. Engine xử lý 10 lớp CARDINAL, IDENTIFIER, DATE, TIME, DECIMAL, PERCENT, MEASURE, FREQUENCY, ABBREVIATION và MATH.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| 01_Dataset | Dataset chính, mã sinh template và 30 mẫu rà soát sơ bộ |
| 02_Engine | Luật chuẩn hóa, bộ phân loại Naive Bayes, mô hình và mã đánh giá |
| 03_Demo_Local | Giao diện web local và máy chủ Python |
| 05_Report_Docs | Báo cáo Word và kết quả đánh giá |

## Dữ liệu

Dataset có 2.000 mẫu, 200 mẫu mỗi lớp. Bộ sinh dùng 100 template và seed 20261219. Mỗi dòng có một token mục tiêu và cách đọc của token. Tập train, validation và test chia theo template với tỷ lệ 70%, 10% và 20%. Giá trị token có thể lặp giữa các template. Có 30 mẫu được rà soát sơ bộ với hỗ trợ của trợ lý. Các mẫu khác có trạng thái PENDING.

## Chạy demo

Mở PowerShell tại thư mục project rồi chạy:

```powershell
.\03_Demo_Local\run_demo.ps1
```

Mở http://127.0.0.1:8765. Dừng máy chủ bằng Ctrl+C. Demo và engine dùng thư viện chuẩn Python.

## Sinh lại dữ liệu và huấn luyện

```powershell
python .\01_Dataset\generate_dataset.py
python .\01_Dataset\export_review.py
python .\02_Engine\train_classifier.py
python .\02_Engine\evaluate.py
```

Lệnh sinh dữ liệu ghi lại CSV chính. Bộ phân loại Naive Bayes học từ các mẫu DATE và DECIMAL dạng d.m trong tập train. Engine dùng luật ưu tiên cho cấu trúc rõ ràng và bộ phân loại cho dạng d.m nhập nhằng. Kết quả đánh giá được ghi vào 05_Report_Docs/evaluation_summary.json.

## Giới hạn

Mẫu được sinh theo template và có thể có dấu hiệu ngữ cảnh rõ hơn văn bản tự nhiên. Kết quả test mô tả các template giữ lại. Cần rà soát độc lập và đánh giá thêm trên câu tự nhiên trước khi kết luận khả năng tổng quát hóa. Nút nghe thử dùng giọng của trình duyệt nếu có. Project xuất văn bản cho TTS và chưa huấn luyện mô hình tổng hợp âm thanh.

## Tài liệu tham khảo chính

Y. Yasuda, X. Wang và J. Yamagishi, Investigation of learning abilities on linguistic features in sequence-to-sequence text-to-speech synthesis, 2021. https://doi.org/10.1016/j.csl.2020.101183
