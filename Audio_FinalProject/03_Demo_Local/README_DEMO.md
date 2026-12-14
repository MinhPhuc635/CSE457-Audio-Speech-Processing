# Demo local: Vietnamese text normalization trước TTS

Ứng dụng chạy tại `http://127.0.0.1:8765`, chỉ lắng nghe trên máy cục bộ. Engine và giao diện dùng Python/HTML/CSS/JavaScript tiêu chuẩn; không cần cài thêm thư viện hoặc tải tài nguyên từ Internet.

## Chạy

Mở PowerShell tại `F:\Audio` và chạy:

```powershell
.\03_Demo_Local\run_demo.ps1
```

Mở `http://127.0.0.1:8765` trên trình duyệt. Dừng server bằng `Ctrl+C` trong cửa sổ PowerShell.

## Dùng giao diện

- Nhập câu bất kỳ hoặc bấm tên lớp để chọn mẫu từ dataset.
- Chọn tự nhận diện theo ngữ cảnh để chuẩn hóa nhiều token trong cả câu.
- Chọn ép lớp để thử một token mơ hồ như `1/2`.
- Xem chuỗi đọc và dấu vết token, sao chép kết quả hoặc nghe thử bằng giọng trình duyệt nếu máy có giọng tiếng Việt.

## Phạm vi hiện tại

Engine áp dụng luật và mẫu hữu hạn cho CARDINAL, IDENTIFIER, DATE, TIME, DECIMAL, PERCENT, MEASURE, FREQUENCY, ABBREVIATION và MATH. MATH ưu tiên tập hợp xác định theo điều kiện, ký hiệu tập hợp, lũy thừa, quan hệ và phép toán. Chưa huấn luyện classifier vì nhãn trong dataset vẫn cần rà soát thủ công.

Một số quy tắc ngữ cảnh đã xử lý riêng: timestamp ISO và ngày-giờ trong câu mẫu được đọc thành một cụm; `d.m` hợp lệ được xem là ngày nếu không ở ngữ cảnh toán; `tháng m.yyyy` được đọc là tháng-năm; `5G` được phân biệt với đơn vị gam; chỉ số dưới `ₙ`/`_n` được đọc là “en nờ”; chuỗi liệt kê nhiều bước nối bằng `>` được đổi thành dấu phẩy để tạo nhịp nghỉ. Phần thập phân đọc theo số nguyên sau dấu phẩy (`11.12` → “mười một phẩy mười hai”); số 0 đứng đầu phần lẻ được giữ để tránh mất độ chính xác (`3.05` → “ba phẩy không năm”). MATH xử lý thêm tập hợp hợp/giao, phân số và quan hệ thuộc/không thuộc, số mũ số học, phép nhân ẩn như `2S`, và đơn vị ASCII như `m2` trong biểu thức.

Các luật `d.m` và dấu `>` là heuristic theo ngữ cảnh. Nếu văn bản toán thiếu từ/cấu trúc gợi ý toán học hoặc dấu `>` chỉ xuất hiện một lần trong đường dẫn, nên rà soát kết quả và bổ sung luật phù hợp.

Dataset được đọc tại chỗ bằng CSV; giao diện không gửi văn bản ra dịch vụ ngoài. Nút nghe thử phụ thuộc Web Speech API và giọng đọc đã cài trong trình duyệt/hệ điều hành.

Classifier chưa được huấn luyện: phần lớn nhãn vẫn cần rà soát, nên dùng trực tiếp chúng làm nhãn huấn luyện sẽ có nguy cơ học lỗi. Engine hiện dùng luật và đặc trưng ngữ cảnh minh bạch; có thể bổ sung classifier khi có tập nhãn được xác nhận.
