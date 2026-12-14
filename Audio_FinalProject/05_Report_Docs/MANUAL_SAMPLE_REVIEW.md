# Rà soát và hiệu chỉnh mẫu dataset

Ngày rà soát: 15/12/2026. Chi tiết 30 dòng nằm trong `../01_Dataset/MANUAL_SAMPLE_REVIEW.csv`.

## Cách lấy mẫu

- Lấy ngẫu nhiên có thể tái lập (seed `20261215`), 3 dòng cho mỗi lớp ban đầu trong 10 lớp, tổng cộng 30 dòng.
- Chỉ lấy dòng có URL nguồn và không mang nhãn tổng hợp/template; câu gốc trong mẫu không trùng nhau.
- Đối chiếu lớp token, token, câu gốc/ngữ cảnh và cách đọc. `sampled_class_before_review` ghi nhãn ban đầu; `token_class` ghi nhãn cuối sau hiệu chỉnh.
- Đây là rà soát sơ bộ theo ngữ cảnh tiếng Việt, không phải kiểm định độc lập bởi chuyên gia.

## Kết quả sau hiệu chỉnh

| Kết quả | Số dòng |
|---|---:|
| Đạt ngay lần rà soát | 23 |
| Đạt, kèm quy ước đọc cần nêu | 4 |
| Đạt sau khi sửa nhãn/cách đọc | 3 |
| **Tổng** | **30** |

Các quy ước cần nêu là cách đọc mã model theo từng ký tự và viết tắt AI theo tên chữ.

## Hiệu chỉnh trong dataset chính

1. `689.589 chiếc`: đổi `token_class` từ `DECIMAL` sang `CARDINAL`; cách đọc số nguyên phù hợp.
2. `14²) = 1176`: cập nhật normalized_text thành “mười bốn mũ hai bằng một nghìn một trăm bảy mươi sáu”.
3. `a = 2S`: cập nhật normalized_text thành “a bằng hai ét”; ngữ cảnh phương trình được ưu tiên để không hiểu `S` là giây.

Cả 30 dòng mẫu đã được đánh dấu `MANUALLY_REVIEWED_PASS`; ba dòng được hiệu chỉnh có `normalization_status=MANUALLY_REVIEWED_CORRECTED`. Các dòng ngoài mẫu vẫn giữ trạng thái cần rà soát. Không suy rộng kết quả mẫu này thành độ chính xác tổng thể.
