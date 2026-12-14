# Vietnamese Text Normalization trước TTS

Project được chia theo mục đích sử dụng để dễ chạy demo và trích dẫn khi viết báo cáo.

## Thư mục

| Thư mục | Nội dung |
|---|---|
| `01_Dataset` | Dataset chính duy nhất, hàng chờ rà soát và CSV mẫu review. Dùng `Vietnamese_TN_WebScraped_3000.csv` cho demo/đánh giá. |
| `02_Engine` | Bộ luật chuẩn hóa tiếng Việt và nhận diện 10 lớp token. |
| `03_Demo_Local` | Giao diện web và server local để nhập câu, xem kết quả chuẩn hóa và thử ví dụ từ dataset. |
| `04_Data_Collection` | Hướng dẫn scraper Colab hiện hành, mã nguồn thu thập/xử lý, manifest URL và ghi chú lịch sử. |
| `05_Report_Docs` | Kiểm toán dataset, rà soát thủ công, ghi chú nguồn MATH và mức độ sẵn sàng viết báo cáo. |

## Chạy demo

Mở PowerShell tại `F:\Audio` và chạy:

```powershell
.\03_Demo_Local\run_demo.ps1
```

Sau đó mở `http://127.0.0.1:8765`. Xem thêm [hướng dẫn demo](03_Demo_Local/README_DEMO.md).

## File nên dùng khi làm báo cáo

- Dataset chính: [Vietnamese_TN_WebScraped_3000.csv](01_Dataset/Vietnamese_TN_WebScraped_3000.csv)
- Kết quả kiểm toán: [DATASET_AUDIT_LATEST.md](05_Report_Docs/DATASET_AUDIT_LATEST.md)
- Rà soát mẫu: [MANUAL_SAMPLE_REVIEW.md](05_Report_Docs/MANUAL_SAMPLE_REVIEW.md) và [MANUAL_SAMPLE_REVIEW.csv](01_Dataset/MANUAL_SAMPLE_REVIEW.csv)
- Mức độ sẵn sàng báo cáo: [PROJECT_REPORT_READINESS.md](05_Report_Docs/PROJECT_REPORT_READINESS.md)
- Thu thập dữ liệu: [README_colab_scraper_v2.md](04_Data_Collection/README_colab_scraper_v2.md)

Các script xử lý trong `04_Data_Collection` được giữ để truy xuất quy trình. Chúng có thể ghi lại dataset chính khi chạy; hãy xem hướng dẫn tương ứng trước khi chạy. Các file ghi rõ “lịch sử” là tư liệu nguồn, không phải pipeline đang dùng.
