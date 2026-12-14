# Nguồn ví dụ MATH mở rộng

Đã thêm 43 biểu thức vào `Vietnamese_TN_WebScraped_3000.csv`. Đây là công thức/ký hiệu được trích từ tài liệu giảng dạy chính thức, không phải bài làm hay đồ án do học sinh, sinh viên đăng tải. Mỗi dòng ghi nguồn trong `source_name` và `source_url`; `normalized_text` là cách đọc tiếng Việt do mình biên soạn và trạng thái vẫn yêu cầu rà soát.

| Nguồn | Nội dung ký hiệu lấy làm ví dụ |
|---|---|
| Trường Đại học Trà Vinh, slide Toán rời rạc | Tập hợp xác định theo điều kiện; `∈`, `∉`, `∀`, `⇒`, `∧`, `∨`, `≤`; tập con, tập rỗng, hợp/giao/hiệu, phần bù; đa thức, lũy thừa, ngoặc. |
| Học viện Nông nghiệp Việt Nam, bài giảng Cơ sở mã hóa thông tin | `N`, `Z`, `R`; `∈`, `∉`, `∅`, `⊆`, `∪`, `∩`; tập hợp theo mô tả; phân số; lực lượng tập hợp; tích Đề-các và lũy thừa tập hợp. |

Các công thức được lưu dưới dạng token MATH. Cách đọc như “sao cho”, “thuộc”, “không thuộc”, “giao”, “hợp”, “phần bù”, “lực lượng” và “tích Đề-các” được chọn theo ngữ cảnh toán học; nên nhờ giảng viên/người học chuyên môn rà soát trước khi gọi là nhãn gold.
